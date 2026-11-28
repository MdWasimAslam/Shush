"""Noise attenuation and chunking checks for the desktop audio path."""

import numpy as np

from voxlock.noise import NoiseSuppressor


def test_steady_noise_is_reduced_without_attenuating_foreground():
    rate = 16_000
    time = np.arange(5 * rate) / rate
    rng = np.random.default_rng(42)
    noise = 0.02 * np.sin(2 * np.pi * 60 * time) + 0.007 * rng.normal(size=len(time))
    foreground = np.zeros_like(noise)
    phrase = slice(3 * rate, 4 * rate)
    foreground[phrase] = 0.14 * np.sin(2 * np.pi * 440 * time[phrase]) * np.sin(np.pi * (time[phrase] - 3))
    mixed = (noise + foreground).astype(np.float32)

    suppressor = NoiseSuppressor(rate)
    padded = np.pad(mixed, (0, suppressor.delay))
    delayed = np.concatenate([suppressor.push(padded[i:i + 317]) for i in range(0, len(padded), 317)])
    assert np.array_equal(delayed, NoiseSuppressor(rate).push(padded))
    clean = delayed[suppressor.delay:]
    quiet = slice(rate, 3 * rate)
    noise_ratio = np.linalg.norm(clean[quiet]) / np.linalg.norm(mixed[quiet])
    retained = np.dot(clean[phrase], foreground[phrase]) / np.dot(mixed[phrase], foreground[phrase])
    assert noise_ratio < 0.56
    assert retained > 0.95


def test_broadband_click_is_attenuated():
    rate = 16_000
    rng = np.random.default_rng(7)
    signal = (0.005 * rng.normal(size=2 * rate)).astype(np.float32)
    click_start = int(1.5 * rate)
    signal[click_start:click_start + 160] += (0.25 * rng.normal(size=160)).astype(np.float32)

    suppressor = NoiseSuppressor(rate)
    padded = np.pad(signal, (0, suppressor.delay))
    clean = suppressor.push(padded)[suppressor.delay:]
    raw_peak = float(np.max(np.abs(signal[click_start:click_start + 160])))
    clean_peak = float(np.max(np.abs(clean[click_start:click_start + 160])))
    assert clean_peak < 0.7 * raw_peak


if __name__ == "__main__":
    test_steady_noise_is_reduced_without_attenuating_foreground()
