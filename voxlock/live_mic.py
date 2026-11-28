"""Route a Windows microphone through VoxLock to a playback endpoint."""

from __future__ import annotations

import argparse
from contextlib import closing
from dataclasses import dataclass
import math
from pathlib import Path
import sys
from threading import Event
import time

import numpy as np
import soxr

from .core import SR, fit_sample, load_audio
from .noise import NoiseSuppressor
from .realtime import Caller, preload


@dataclass(frozen=True)
class LiveStatus:
    mode: str
    input_db: float = -60
    output_db: float = -60
    rate: int = 0
    delay_ms: float = 0
    missed_ms: float = 0
    device_warnings: int = 0
    remaining: float = 5.0
    progress: int = 0
    timing_observed: bool = False


def local_model_dir(precision="int8"):
    folder = Path("models")
    chunk = "chunk_int8.onnx" if precision == "int8" else "chunk.onnx"
    return folder if all((folder / name).is_file() for name in ("enroll.onnx", chunk)) else None


def level_db(samples):
    peak = float(np.max(np.abs(samples)))
    return 20 * math.log10(min(1.0, max(0.001, peak)))


def list_devices(audio):
    host_apis = audio.query_hostapis()
    print("Available audio devices (choose Windows WASAPI endpoints):")
    for index, device in enumerate(audio.query_devices()):
        directions = []
        if device["max_input_channels"]:
            directions.append("input")
        if device["max_output_channels"]:
            directions.append("output")
        host = host_apis[device["hostapi"]]["name"]
        print(f"  {index:>2}  {', '.join(directions):<13} {device['name']} [{host}]")


def open_stream(audio, input_id, output_id, callback):
    mic = audio.query_devices(input_id, "input")
    output = audio.query_devices(output_id, "output")
    host = audio.query_hostapis(mic["hostapi"])["name"]
    if host != "Windows WASAPI" or mic["hostapi"] != output["hostapi"]:
        raise ValueError("Choose both devices from Windows WASAPI in --list-devices.")
    if input_id == output_id:
        raise ValueError("Choose separate capture and playback endpoints.")

    # Shared-mode WASAPI can convert the stream format to each endpoint's mix format.
    settings = audio.WasapiSettings(auto_convert=True)
    rates = dict.fromkeys((48000, int(output["default_samplerate"]), int(mic["default_samplerate"])))
    channels = dict.fromkeys((min(2, output["max_output_channels"]), output["max_output_channels"]))
    for rate in rates:
        for output_channels in channels:
            try:
                return audio.Stream(
                    device=(input_id, output_id),
                    samplerate=rate,
                    blocksize=0,
                    channels=(mic["max_input_channels"], output_channels),
                    dtype="float32",
                    latency="low",
                    extra_settings=(settings, settings),
                    callback=callback,
                )
            except audio.PortAudioError as error:
                last_error = str(error)
    raise ValueError(f"Could not open the microphone and output together: {last_error}")


def capture_audio(audio, input_id, *, seconds, stop, report):
    mic = audio.query_devices(input_id, "input")
    rate = round(mic["default_samplerate"])
    samples = np.empty(round(seconds * rate), np.float32)
    total = 0
    overflow = False
    peak = -60.0
    activity = time.monotonic()

    def callback(data, frames, timing, status):
        nonlocal total, overflow, peak, activity
        activity = time.monotonic()
        overflow |= bool(status.input_overflow)
        count = min(frames, len(samples) - total)
        if count:
            mono = data[:count].mean(axis=1, dtype=np.float32)
            samples[total:total + count] = mono
            total += count
            peak = level_db(mono)
        if total == len(samples):
            raise audio.CallbackStop

    with closing(audio.InputStream(device=input_id, channels=mic["max_input_channels"], samplerate=rate,
                                   blocksize=0, dtype="float32", callback=callback,
                                   extra_settings=audio.WasapiSettings(auto_convert=True))) as stream:
        activity = time.monotonic()
        stream.start()
        while total < len(samples) and not stop.is_set():
            if overflow:
                raise RuntimeError("The microphone dropped audio. Try recording again.")
            if not stream.active or time.monotonic() - activity > 2:
                if total == len(samples):
                    break
                raise RuntimeError("The microphone stopped responding. Reconnect it and refresh the devices.")
            report(LiveStatus("recording", input_db=peak, remaining=(len(samples) - total) / rate))
            stop.wait(0.05)
    if stop.is_set():
        return None
    if overflow:
        raise RuntimeError("The microphone dropped audio. Try recording again.")
    return soxr.resample(samples, rate, SR)


def record_reference(audio, input_id, *, stop, report):
    return capture_audio(audio, input_id, seconds=5, stop=stop, report=report)


def verify_route(audio, input_id, output_id, *, stop, report):
    """Send a short probe to the virtual cable and look for it on its recording endpoint."""
    probe = None
    captured = None
    position = 0
    rate = SR

    def callback(indata, outdata, frames, timing, flags):
        nonlocal position
        outdata.fill(0)
        start = rate // 4
        lo, hi = max(position, start), min(position + frames, start + len(probe))
        if hi > lo:
            outdata[lo - position:hi - position] = probe[lo - start:hi - start, None]
        count = min(frames, len(captured) - position)
        captured[position:position + count] = indata[:count].mean(axis=1, dtype=np.float32)
        position += count
        if position == len(captured):
            raise audio.CallbackStop

    with closing(open_stream(audio, input_id, output_id, callback)) as stream:
        rate = round(stream.samplerate)
        t = np.arange(rate // 7) / rate
        probe = (0.05 * np.sin(2 * np.pi * (440 * t + 2700 * t**2)) * np.hanning(len(t))).astype(np.float32)
        captured = np.zeros(2 * rate, np.float32)
        stream.start()
        limit = time.monotonic() + 4
        while position < len(captured) and stream.active and time.monotonic() < limit:
            if stop.wait(0.05):
                return None
    if stop.is_set():
        return None
    expected = probe[::8]
    actual = captured[:position:8]
    if len(actual) < len(expected):
        raise RuntimeError("No signal came back from the virtual microphone.")
    # Normalize each possible match to handle attenuation in the audio driver.
    correlation = np.correlate(actual, expected, mode="valid")
    energy = np.convolve(actual**2, np.ones(len(expected)), mode="valid")
    similarity = correlation / np.maximum(1e-9, np.sqrt(energy) * np.linalg.norm(expected))
    if not np.any((similarity > 0.60) & (energy > float(np.dot(expected, expected)) * 0.0025)):
        raise RuntimeError("Shush sent a test tone but could not hear it back. Check the paired virtual devices.")
    return True


def compare_recording(raw, sample_path, *, model_dir, stop, report, pass_until_lock=False, precision="int8"):
    report(LiveStatus("processing"))
    model = preload(model_dir=model_dir, threads=2, precision=precision)
    if stop.is_set():
        return None
    sample = None if sample_path is None else fit_sample(load_audio(sample_path, max_seconds=30))
    if sample is None:
        stream = model.live(passthrough=pass_until_lock, warm_seconds=1.0)
        blocks = []
        for pos in range(0, len(raw), SR // 25):
            if stop.is_set():
                return None
            blocks.append(stream.push(raw[pos:pos + SR // 25]))
        blocks.append(stream.flush())
        processed = np.concatenate(blocks)[:len(raw)]
    else:
        processed = model.isolate(raw, sample)
    if stop.is_set():
        return None
    return raw, processed, suppress_steady_noise(raw), suppress_steady_noise(processed)


def suppress_steady_noise(samples):
    suppressor = NoiseSuppressor(SR)
    padded = np.pad(samples, (0, suppressor.delay))
    return suppressor.push(padded)[suppressor.delay:]


def test_mic(audio, input_id, sample_path, *, model_dir, stop, report, suppress_noise=False,
             pass_until_lock=False):
    raw = capture_audio(audio, input_id, seconds=7, stop=stop, report=report)
    if raw is not None:
        tracks = compare_recording(raw, sample_path, model_dir=model_dir, stop=stop, report=report,
                                   pass_until_lock=pass_until_lock)
        if tracks is not None:
            return tracks[0], tracks[3 if suppress_noise else 1]


def play_comparison(audio, output_id, samples, *, stop, report):
    play_tracks(audio, output_id, (samples,), PlaybackCursor(), stop=stop, report=report)


@dataclass
class PlaybackCursor:
    track: int = 0
    position: int = 0  # Samples on the original 16 kHz timeline
    seek: tuple = (0, 0)

    def jump(self, position):
        self.seek = self.seek[0] + 1, position
        self.position = position


def play_tracks(audio, output_id, tracks, cursor, *, stop, report):
    info = audio.query_devices(output_id, "output")
    rate = round(info["default_samplerate"])
    channels = min(2, info["max_output_channels"])
    tracks = tuple(np.clip(soxr.resample(track, SR, rate), -1, 1) for track in tracks)
    revision, target = cursor.seek
    position = round(target * rate / SR)
    activity = time.monotonic()

    def callback(out, frames, timing, status):
        nonlocal position, activity, revision
        activity = time.monotonic()
        out.fill(0)
        next_revision, target = cursor.seek
        if next_revision != revision:
            revision = next_revision
            position = round(target * rate / SR)
        samples = tracks[cursor.track]
        count = min(frames, len(samples) - position)
        if count:
            out[:count] = samples[position:position + count, None]
            position += count
        if cursor.seek[0] == revision:
            cursor.position = round(position * SR / rate)
        if position == len(samples):
            raise audio.CallbackStop

    with audio.OutputStream(device=output_id, samplerate=rate, channels=channels, dtype="float32",
                            callback=callback, extra_settings=audio.WasapiSettings(auto_convert=True)) as stream:
        while stream.active and not stop.wait(0.05):
            if time.monotonic() - activity > 2:
                raise RuntimeError("The playback device stopped responding.")
        if not stop.is_set() and position < len(tracks[0]):
            raise RuntimeError("The playback device stopped. Reconnect it and refresh the devices.")


def run_live(audio, input_id, output_id, sample_path, *, model_dir, threads, stop, report, seconds=None,
             chunk_ms=40, pass_until_lock=False, suppress_noise=False, isolate_voice=True, precision="int8"):
    automatic = isolate_voice and sample_path is None
    caller = None
    if isolate_voice:
        report(LiveStatus("loading"))
        sample = None if automatic else fit_sample(load_audio(sample_path, max_seconds=30))
        preload(model_dir=model_dir, threads=threads, precision=precision)
    if stop.is_set():
        return
    report(LiveStatus("opening"))
    if isolate_voice:
        caller = Caller(voice_sample=sample, model_dir=model_dir, threads=threads, chunk_ms=chunk_ms, precision=precision,
                        passthrough=False, passthrough_before_lock=automatic and pass_until_lock, warm_seconds=1.0)
    audio_warnings = 0
    callback_error = None
    levels = (-60.0, -60.0)
    suppressor = None
    activity = time.monotonic()
    callback_timing = None

    def callback(indata, outdata, frames, timing, status):
        nonlocal audio_warnings, callback_error, levels, activity, callback_timing
        try:
            activity = time.monotonic()
            if timing is not None and 0 < timing.inputBufferAdcTime < timing.outputBufferDacTime:
                measurement = timing.outputBufferDacTime - timing.inputBufferAdcTime
                if measurement < 2:
                    callback_timing = measurement if callback_timing is None else 0.85 * callback_timing + 0.15 * measurement
            if status:
                audio_warnings += 1
            mono = indata.mean(axis=1, dtype=np.float32)
            # Soft-limit hot microphone peaks before inference to avoid harsh digital clipping.
            if float(np.max(np.abs(mono))) > 0.95:
                mono = (np.tanh(mono) * (0.95 / math.tanh(1.0))).astype(np.float32)
            isolated = caller.process(mono) if caller is not None else mono
            if suppressor is not None:
                isolated = suppressor.push(isolated)
            isolated = np.clip(isolated, -1, 1)
            outdata[:] = isolated[:, None]
            levels = level_db(mono), level_db(isolated)
        except Exception as error:
            outdata.fill(0)
            callback_error = error
            raise audio.CallbackAbort from error

    try:
        max_attempts = 4 if seconds is None else 1
        for attempt in range(max_attempts):
            try:
                with closing(open_stream(audio, input_id, output_id, callback)) as stream:
                    if stop.is_set():
                        return
                    rate = round(stream.samplerate)
                    if caller is not None:
                        caller.start_segment(rate, stream.blocksize)
                    suppressor = NoiseSuppressor(rate) if suppress_noise else None
                    noise_delay = suppressor.delay if suppressor is not None else 0
                    isolation_delay = caller.delay if caller is not None else 0
                    filter_delay = (isolation_delay + noise_delay) / rate
                    delay_ms = 1000 * (filter_delay + sum(stream.latency))
                    report(LiveStatus("starting", rate=rate, delay_ms=delay_ms))
                    activity = time.monotonic()
                    stream.start()
                    started = last_ready = last_check = last_report = time.monotonic()
                    previous_missed = 0
                    interrupted = False
                    timed_out = False
                    while stream.active and (caller is None or caller.thread.is_alive()):
                        if stop.wait(0.05):
                            return
                        if not stream.active or (caller is not None and not caller.thread.is_alive()):
                            break
                        now = time.monotonic()
                        if now - activity > 2:
                            timed_out = True
                            break
                        missed = caller.missed if caller is not None else 0
                        locked = caller is None or caller.locked
                        missed_ms = 1000 * missed / rate
                        if now - last_check >= 0.5:
                            interrupted = missed > previous_missed
                            if (automatic and not locked
                                    or locked and missed - previous_missed < rate * (now - last_check) / 2):
                                last_ready = now
                            last_check = now
                            previous_missed = missed
                        if now - last_ready > 5:
                            raise RuntimeError("Isolation could not keep up with the microphone.")
                        if now - last_report >= 0.09:
                            mode = "starting"
                            if caller is None:
                                mode = "live"
                            elif automatic and not locked:
                                mode = "listening"
                            elif caller.locked and (caller.gain or interrupted):
                                mode = "gaps" if interrupted else "isolating"
                            timing_delay = callback_timing
                            observed_ms = delay_ms if timing_delay is None else 1000 * (filter_delay + timing_delay)
                            report(LiveStatus(mode, *levels, rate, observed_ms, missed_ms, audio_warnings,
                                              timing_observed=timing_delay is not None))
                            last_report = now
                        if seconds is not None and now - started >= seconds:
                            if not locked:
                                raise RuntimeError("The test ended before isolation started.")
                            return
                    if stop.is_set():
                        return
                    if callback_error is not None:
                        raise RuntimeError(f"The audio callback failed: {callback_error}") from callback_error
                    if caller is not None and not caller.thread.is_alive():
                        raise RuntimeError("The VoxLock worker stopped.")
                    if attempt < max_attempts - 1:
                        report(LiveStatus("reconnecting"))
                        if stop.wait(1.0):
                            return
                        continue
                    if timed_out:
                        raise RuntimeError("The audio devices stopped responding. Reconnect them and refresh the devices.")
                    raise RuntimeError("The audio device stopped. Reconnect it and refresh the devices.")
            except ValueError:
                if attempt < max_attempts - 1 and not stop.is_set():
                    report(LiveStatus("reconnecting"))
                    if stop.wait(1.0):
                        return
                    continue
                raise
    finally:
        if caller is not None:
            caller.close()
            caller.thread.join()


def route(audio, args):
    next_update = 0.0
    streaming = False

    def report(status):
        nonlocal next_update, streaming
        if status.mode == "loading":
            print("Loading VoxLock INT8 model...", flush=True)
        if status.rate and not streaming:
            print(f"{audio.query_devices(args.input)['name']} -> {audio.query_devices(args.output)['name']}",
                  flush=True)
            print(f"{status.rate} Hz | estimated local buffering: {status.delay_ms:.0f} ms | Ctrl+C to stop",
                  flush=True)
            streaming = True
        now = time.monotonic()
        if streaming and now >= next_update:
            label = {"starting": "Starting isolation", "isolating": "Isolating", "gaps": "Isolation with gaps"}
            print(f"\r{label[status.mode]} | missed audio: {status.missed_ms:.0f} ms | "
                  f"device warnings: {status.device_warnings}", end="", flush=True)
            next_update = now + 0.5

    run_live(audio, args.input, args.output, args.sample, model_dir=args.model_dir, threads=args.threads,
             stop=Event(), report=report, seconds=args.seconds)
    print()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list-devices", action="store_true", help="show device IDs and exit")
    parser.add_argument("--input", type=int, help="physical microphone device ID")
    parser.add_argument("--output", type=int, help="virtual cable playback device ID")
    parser.add_argument("--sample", type=Path, default=Path("voice_sample.wav"), help="voice reference WAV")
    parser.add_argument("--model-dir", type=Path, help="local INT8 ONNX model directory")
    parser.add_argument("--threads", type=int, default=2, help="ONNX inference threads (default: 2)")
    parser.add_argument("--seconds", type=float, help="stop after this many seconds for a routing test")
    args = parser.parse_args(argv)
    if not args.list_devices and (args.input is None or args.output is None or min(args.input, args.output) < 0):
        parser.error("provide non-negative --input and --output IDs from --list-devices")
    if args.threads < 1:
        parser.error("--threads must be at least 1")
    if args.seconds is not None and (not math.isfinite(args.seconds) or args.seconds <= 0):
        parser.error("--seconds must be a finite positive number")
    if args.model_dir is None:
        args.model_dir = local_model_dir()
    try:
        import sounddevice as audio
    except ImportError:
        parser.exit(1, "Sounddevice is required. Install with: python -m pip install -e '.[live-mic]'\n")
    try:
        if args.list_devices:
            list_devices(audio)
        else:
            route(audio, args)
    except KeyboardInterrupt:
        print("\nLive microphone stopped.")
    except Exception as error:
        print(f"\nLive microphone error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
