"""Streaming attenuation of steady background noise."""

import numpy as np


class NoiseSuppressor:
    """Overlapping 20 ms spectra with a rolling estimate of the background."""

    def __init__(self, rate):
        self.hop = max(1, round(rate / 100))
        self.delay = 2 * self.hop
        self.window = np.sin(np.pi * np.arange(self.delay) / self.delay).astype(np.float32)
        self.previous = np.zeros(self.hop, np.float32)
        self.overlap = np.zeros(self.hop, np.float32)
        self.pending = np.zeros(0, np.float32)
        self.ready = np.zeros(self.hop, np.float32)
        self.power = None
        self.minimum = np.full(self.hop + 1, np.inf)
        self.history = np.full((5, self.hop + 1), np.inf)
        self.bucket = self.count = 0
        self.gain = np.ones(self.hop + 1)

    def push(self, samples):
        data = np.concatenate((self.pending, samples))
        complete = len(data) // self.hop * self.hop
        blocks = [self.ready]
        for current in data[:complete].reshape(-1, self.hop):
            frame = np.concatenate((self.previous, current))
            spectrum = np.fft.rfft(frame * self.window)
            if np.max(np.abs(frame)) > 1e-5:
                power = np.abs(spectrum) ** 2
                # Attenuate brief broadband impulses (e.g. keyboard/mouse clicks) without touching tonal speech.
                hf = power[4:] + 1e-12
                flatness = float(np.exp(np.mean(np.log(hf))) / np.mean(hf)) if len(hf) else 0.0
                is_click = (
                    self.power is not None
                    and flatness > 0.35
                    and float(np.mean(power[4:] > 4.0 * self.power[4:])) > 0.65
                )
                if not is_click:
                    self.power = power if self.power is None else 0.8 * self.power + 0.2 * power
                    np.minimum(self.minimum, self.power, out=self.minimum)
                    self.count += 1
                    if self.count == 20:
                        self.history[self.bucket] = self.minimum
                        self.bucket = (self.bucket + 1) % len(self.history)
                        self.minimum.fill(np.inf)
                        self.count = 0
                if np.isfinite(self.history[0, 0]):
                    noise = np.min(self.history, axis=0)
                    gain = np.sqrt(np.maximum(0.1, 1 - 1.5 * noise / np.maximum(self.power, 1e-12)))
                    if is_click:
                        gain = gain * 0.25
                    self.gain = 0.65 * self.gain + 0.35 * gain
            reconstructed = (np.fft.irfft(spectrum * self.gain) * self.window).astype(np.float32)
            blocks.append(self.overlap + reconstructed[:self.hop])
            self.overlap = reconstructed[self.hop:]
            self.previous = current
        output = np.concatenate(blocks)
        self.pending = data[complete:].copy()
        self.ready = output[len(samples):].copy()
        return output[:len(samples)]
