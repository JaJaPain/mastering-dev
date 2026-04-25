import tkinter as tk
import numpy as np
from ui.theme import Colors

class DetailedWaveform(tk.Canvas):
    """
    A high-resolution waveform display for static comparisons.
    Supports silhouette rendering and themed gradients.
    
    Performance: The waveform bars are drawn ONCE and cached. Only the
    playhead line is updated on each progress tick, avoiding the creation
    of thousands of Tcl/Tk objects every 30ms which bogs down the event loop.
    """
    def __init__(self, parent, height=120, color="#00D2FF"):
        super().__init__(parent, bg=Colors.BG_PANEL, height=height, highlightthickness=0)
        self.height = height
        self.base_color = color
        self.waveform_data = None
        self.progress = 0.0
        self.highlight_start = 0.0 # Range start
        self.highlight_end = 1.0   # Range end
        
        self._bar_ids = []       # Cached canvas item IDs for waveform bars
        self._playhead_id = None # Single playhead line ID
        self._needs_full_redraw = True  # Flag to control when bars need rebuilding
        self._last_width = 0     # Track resize
        
        self.bind("<Configure>", self._on_configure)

    def _on_configure(self, event):
        """Only redraw if the widget actually changed size."""
        if event.width != self._last_width:
            self._last_width = event.width
            self._needs_full_redraw = True
            self._draw_full()

    def update_data(self, audio_array):
        """Generates 800 detailed points using high-speed vectorization."""
        if audio_array is None: return
        
        # Mix to mono efficiently
        if audio_array.ndim > 1:
            data = np.mean(audio_array, axis=1)
        else:
            data = audio_array.flatten()
            
        n_points = 800
        total_samples = len(data)
        chunk_size = total_samples // n_points
        
        if chunk_size < 1:
            self.waveform_data = [0.0] * n_points
            self._needs_full_redraw = True
            self._draw_full()
            return

        # Vectorized peak detection: MUCH faster than a Python for-loop
        # Trim data to fit exactly into chunks for reshaping
        trimmed_data = np.abs(data[:n_points * chunk_size])
        reshaped_data = trimmed_data.reshape(n_points, chunk_size)
        waveform = np.max(reshaped_data, axis=1)
                
        # We DO NOT normalize to local max_val.
        # The true peak limiter catches peaks at -1.0 dBFS (~0.89 linear).
        # We want to represent actual digital amplitude 0 to 1.0.
        # This way, heavily limited presets look dense, but don't look like they are clipping the UI.
        waveform = np.clip(waveform, 0.0, 1.0)
        self.waveform_data = waveform.tolist()
        
        self._needs_full_redraw = True
        self._draw_full()

    def set_progress(self, progress):
        """Fast path: only moves the playhead line without touching the waveform bars."""
        self.progress = progress
        self._update_playhead()

    def set_highlight_range(self, start, end):
        """Updates the loop highlight region — requires recoloring bars."""
        self.highlight_start = start
        self.highlight_end = end
        self._recolor_bars()

    def _draw_full(self):
        """
        Full redraw: destroys all canvas items and recreates the waveform bars.
        Only called when data changes or the widget resizes — NOT on every frame.
        """
        self.delete("all")
        self._bar_ids = []
        self._playhead_id = None
        
        if self.waveform_data is None:
            return
        
        w = self.winfo_width()
        h = self.winfo_height()
        if w < 40:
            return
        
        # Match RangeSlider's internal margins so visuals align vertically
        margin = 20
        track_w = w - 2 * margin
        
        n_points = len(self.waveform_data)
        bar_width = track_w / n_points
        
        # Draw silhouette — each bar is a persistent canvas item
        for i, val in enumerate(self.waveform_data):
            x = margin + (i * bar_width)
            bar_h = max(2, val * h * 0.8)
            y1 = (h - bar_h) / 2
            y2 = (h + bar_h) / 2
            
            # Determine color based on highlight range
            current_pos = i / n_points
            if self.highlight_start <= current_pos <= self.highlight_end:
                color = self.base_color
            else:
                color = "#333333" # Dimmed outside loop
                
            line_id = self.create_line(x, y1, x, y2, fill=color, width=1)
            self._bar_ids.append(line_id)

        # Create the playhead line (will be moved, not recreated)
        px = margin + (self.progress * track_w)
        self._playhead_id = self.create_line(px, 0, px, h, fill="#FFFFFF", width=1.5)
        
        self._needs_full_redraw = False

    def _update_playhead(self):
        """Moves the existing playhead line — O(1) operation, no canvas churn."""
        if self._playhead_id is None:
            return
        
        w = self.winfo_width()
        h = self.winfo_height()
        if w < 40:
            return
            
        margin = 20
        track_w = w - 2 * margin
        px = margin + (self.progress * track_w)
        
        self.coords(self._playhead_id, px, 0, px, h)

    def _recolor_bars(self):
        """
        Updates the fill color of existing bar items based on the current 
        highlight range. No items are created or destroyed.
        """
        if not self._bar_ids or self.waveform_data is None:
            return
        
        n_points = len(self.waveform_data)
        for i, bar_id in enumerate(self._bar_ids):
            current_pos = i / n_points
            if self.highlight_start <= current_pos <= self.highlight_end:
                color = self.base_color
            else:
                color = "#333333"
            self.itemconfig(bar_id, fill=color)
