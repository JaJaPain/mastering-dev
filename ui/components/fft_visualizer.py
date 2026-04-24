import tkinter as tk
import numpy as np


class FFTVisualizer(tk.Canvas):
    def __init__(self, parent, width=600, height=180, num_bands=64, **kwargs):
        super().__init__(parent, width=width, height=height, **kwargs)

        self.num_bands = num_bands
        self.width = width
        self.height = height

        self.fft_data = np.zeros(num_bands)
        self.fft_avg = np.zeros(num_bands)
        self.decay_rate = 0.85
        self.smoothing = 0.3

        self.configure(bg="#1A1A2E", highlightthickness=0)

        self.bind("<Configure>", self._on_resize)

    def _on_resize(self, event):
        self.width = event.width
        self.height = event.height

    def update_fft(self, audio_chunk, sample_rate=44100):
        if audio_chunk is None or len(audio_chunk) < 256:
            self.after(16, lambda: self.update())
            return

        if audio_chunk.ndim > 1:
            audio_chunk = np.mean(audio_chunk, axis=1)
        audio_chunk = audio_chunk.flatten().astype(np.float32)

        chunk_size = len(audio_chunk)
        window = np.hanning(chunk_size)
        spectrum = np.abs(np.fft.rfft(audio_chunk * window))
        spectrum = spectrum[: chunk_size // 2]

        freq_bins = np.fft.rfftfreq(chunk_size, 1.0 / sample_rate)

        band_data = np.zeros(self.num_bands)
        min_freq, max_freq = 20, 20000
        log_min, log_max = np.log10(min_freq), np.log10(max_freq)
        log_freqs = np.log10(np.maximum(freq_bins, 1))

        for i in range(self.num_bands):
            log_target = log_min + (log_max - log_min) * i / self.num_bands
            idx = np.searchsorted(log_freqs, log_target)
            idx = min(idx, len(spectrum) - 1)
            band_data[i] = spectrum[idx] if idx >= 0 else 0

        max_val = np.max(band_data) + 1e-10
        band_data = band_data / max_val

        self.fft_data = self.fft_data * self.smoothing + band_data * (
            1 - self.smoothing
        )

        for i in range(self.num_bands):
            if self.fft_data[i] < self.fft_avg[i]:
                self.fft_avg[i] = self.fft_data[i] * self.decay_rate + self.fft_avg[
                    i
                ] * (1 - self.decay_rate)
            else:
                self.fft_avg[i] = self.fft_data[i]

        self.draw()

    def draw(self):
        self.delete("all")

        bar_width = self.width / self.num_bands
        padding = 2

        for i in range(self.num_bands):
            x = i * bar_width
            level = max(0, min(1, self.fft_data[i]))
            avg_level = max(0, min(1, self.fft_avg[i]))

            bar_height = level * (self.height - padding * 2)
            avg_height = avg_level * (self.height - padding * 2)

            if level > 0.01:
                color = self._get_gradient_color(level)
                self.create_rectangle(
                    x + padding,
                    self.height - padding - bar_height,
                    x + bar_width - padding,
                    self.height - padding,
                    fill=color,
                    outline="",
                )

            if avg_level > 0.01:
                avg_color = self._get_gradient_color(avg_level)
                y_pos = self.height - padding - avg_height
                self.create_rectangle(
                    x + padding,
                    y_pos,
                    x + bar_width - padding,
                    y_pos + 2,
                    fill=avg_color,
                    outline="",
                )

        self.create_line(
            0, self.height - 2, self.width, self.height - 2, fill="#333355"
        )
        self.create_line(0, 0, 0, self.height, fill="#333355")

    def _get_gradient_color(self, level):
        if level < 0.3:
            r = int(0 + (100 - 0) * (level / 0.3))
            g = int(150 + (200 - 150) * (level / 0.3))
            b = int(255 + (100 - 255) * (level / 0.3))
        elif level < 0.6:
            t = (level - 0.3) / 0.3
            r = int(100 + (255 - 100) * t)
            g = int(200 + (150 - 200) * t)
            b = int(100 + (50 - 100) * t)
        elif level < 0.85:
            t = (level - 0.6) / 0.25
            r = int(255)
            g = int(150 + (255 - 150) * (1 - t))
            b = int(50 + (200 - 50) * (1 - t))
        else:
            t = (level - 0.85) / 0.15
            r = int(255)
            g = int(int(255 * t))
            b = int(200)

        return f"#{r:02x}{g:02x}{b:02x}"
