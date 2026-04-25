import tkinter as tk
from tkinter import ttk
import queue
import numpy as np
from ui.theme import apply_dark_theme, Colors
from ui.components.meter import LevelMeter, LufsMeter, DbScale
from ui.components.tooltip import ToolTip
from ui.components.waveform import WaveformSeeker
from ui.components.range_slider import RangeSlider
from ui.components.fft_visualizer import FFTVisualizer
from ui.views.landing_view import LandingView


class MainView(tk.Tk):
    """
    Main application view containing the layout scaffolding.
    """

    def __init__(self, controller):
        super().__init__()
        self.controller = controller

        self.title("High-Fidelity Mastering Program")
        self.geometry("900x600")

        # Apply dark theme
        apply_dark_theme(self)

        self.vis_queue = queue.Queue()
        self.visual_mode = "FFT"  # "WAVE" or "FFT"

        # Layout Frames
        self.create_header()
        self.create_main_content()
        self.create_footer()

        # Overlay Landing Page
        self.landing_frame = LandingView(self, self.controller)
        self.landing_frame.place(relx=0, rely=0, relwidth=1, relheight=1)

        # === SPACEBAR PLAY/STOP SYSTEM ===
        # Override the default TButton class binding that invokes buttons on <space>.
        # In a DAW-style app, spacebar should ALWAYS control playback, never click buttons.
        self.bind_class("TButton", "<KeyPress-space>", lambda e: None)
        self.bind_class("TButton", "<KeyRelease-space>", lambda e: None)

        # Single global handler — routes to whichever window has focus
        self.bind_all("<KeyPress-space>", self._on_spacebar)

        # Start UI queue polling
        self.update_visualizer()

    def create_header(self):
        header_frame = ttk.Frame(self, style="Header.TFrame", height=60)
        header_frame.pack(side=tk.TOP, fill=tk.X)
        header_frame.pack_propagate(False)

        # FFT Visualizer in header
        self.fft_visualizer = FFTVisualizer(
            header_frame, width=400, height=50, num_bands=48
        )
        self.fft_visualizer.pack(side=tk.LEFT, padx=10, pady=5)

        # Center: Title
        center_frame = ttk.Frame(header_frame, style="Header.TFrame")
        center_frame.pack(side=tk.LEFT, expand=True, fill=tk.BOTH, pady=10)

        self.title_label = ttk.Label(
            center_frame,
            text="Mastering Console",
            style="Header.TLabel",
            font=("Segoe UI", 14, "bold"),
        )
        self.title_label.pack()

        # Right: Master Controls
        controls_frame = ttk.Frame(header_frame, style="Header.TFrame")
        controls_frame.pack(side=tk.RIGHT, padx=20, pady=10)

        self.play_btn = ttk.Button(controls_frame, text="Play", width=6)
        self.play_btn.pack(side=tk.LEFT, padx=2)

        self.btn_a = ttk.Button(
            controls_frame, text="A", width=4, style="ActiveToggle.TButton"
        )
        self.btn_a.pack(side=tk.LEFT, padx=2)

        self.btn_b = ttk.Button(controls_frame, text="B", width=4)
        self.btn_b.pack(side=tk.LEFT, padx=2)

        # Loudness Match toggle for A/B comparison
        self.ab_loudness_match_var = tk.BooleanVar(value=False)
        self.btn_lm = ttk.Button(controls_frame, text="LM", width=3)
        self.btn_lm.pack(side=tk.LEFT, padx=2)
        ToolTip(self.btn_lm, "Loudness Match\nNormalizes A/B volume so\nyou judge tone, not loudness.")

        self.export_btn = ttk.Button(controls_frame, text="Export", width=6)
        self.export_btn.pack(side=tk.LEFT, padx=5)

        # Export settings
        self.format_combo = ttk.Combobox(
            controls_frame,
            values=["wav", "mp3", "flac"],
            state="readonly",
            width=5,
            font=("Segoe UI", 8),
        )
        self.format_combo.set("wav")
        self.format_combo.pack(side=tk.LEFT, padx=2)

        self.bit_depth_combo = ttk.Combobox(
            controls_frame,
            values=["16-bit", "24-bit", "32-bit float"],
            state="readonly",
            width=8,
            font=("Segoe UI", 8),
        )
        self.bit_depth_combo.set("24-bit")
        self.bit_depth_combo.pack(side=tk.LEFT, padx=2)

        self.status_header_label = ttk.Label(
            controls_frame, text="Ready", style="Header.TLabel"
        )
        self.status_header_label.pack(side=tk.LEFT, padx=10)

    def create_main_content(self):
        # Container for the tabs
        self.tab_container = ttk.Frame(self, style="Main.TFrame")
        self.tab_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # --- TOP SECTION: Tabs + Meters ---
        content_top = ttk.Frame(self.tab_container, style="Main.TFrame")
        content_top.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # --- MODULAR NOTEBOOK (TABS) - 70% width ---
        self.notebook = ttk.Notebook(content_top)
        self.notebook.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Tab 1: Workspace (File controls)
        self.workspace_tab = ttk.Frame(self.notebook, style="Panel.TFrame")
        self.notebook.add(self.workspace_tab, text="Workspace")
        self._create_workspace_tab()

        # Tab 2: Tone (EQ + Saturation)
        self.tone_tab = ttk.Frame(self.notebook, style="Panel.TFrame")
        self.notebook.add(self.tone_tab, text="Tone")
        self._create_tone_tab()

        # Tab 3: Dynamics (Compression + Limiter)
        self.dynamics_tab = ttk.Frame(self.notebook, style="Panel.TFrame")
        self.notebook.add(self.dynamics_tab, text="Dynamics")
        self._create_dynamics_tab()

        # Tab 4: Stereo (Width + Mono)
        self.stereo_tab = ttk.Frame(self.notebook, style="Panel.TFrame")
        self.notebook.add(self.stereo_tab, text="Stereo")
        self._create_stereo_tab()

        # --- ALWAYS VISIBLE METER PANEL - 30% width ---
        meter_panel = ttk.Frame(content_top, style="Panel.TFrame", width=250)
        meter_panel.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))
        meter_panel.pack_propagate(False)

        ttk.Label(
            meter_panel,
            text="Output Meters",
            font=("Segoe UI", 11, "bold"),
            style="Panel.TLabel",
        ).pack(pady=10)

        meters_frame = ttk.Frame(meter_panel, style="Panel.TFrame")
        meters_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Left Channel Meter
        left_meter_frame = ttk.Frame(meters_frame, style="Panel.TFrame")
        left_meter_frame.pack(side=tk.LEFT, expand=True)
        self.meter_l = LevelMeter(left_meter_frame, height=200)
        self.meter_l.pack()
        ttk.Label(left_meter_frame, text="L", style="Panel.TLabel").pack(pady=5)

        # LUFS Meter (Center)
        self.meter_lufs = LufsMeter(meters_frame, label="LUFS")
        self.meter_lufs.pack(side=tk.LEFT, expand=True, padx=10)

        # Right Channel Meter
        right_meter_frame = ttk.Frame(meters_frame, style="Panel.TFrame")
        right_meter_frame.pack(side=tk.LEFT, expand=True)
        self.meter_r = LevelMeter(right_meter_frame, height=200)
        self.meter_r.pack()
        ttk.Label(right_meter_frame, text="R", style="Panel.TLabel").pack(pady=5)

        self.status_label = ttk.Label(meter_panel, text="Ready", style="Panel.TLabel")
        self.status_label.pack(side=tk.BOTTOM, pady=10)

        # --- BOTTOM: Waveform Seeker (Always Visible) ---
        waveform_container = ttk.Frame(
            self.tab_container, style="Panel.TFrame", height=100
        )
        waveform_container.pack(side=tk.BOTTOM, fill=tk.X, pady=(5, 0))
        waveform_container.pack_propagate(False)

        self.waveform_seeker = WaveformSeeker(waveform_container, height=80)
        self.waveform_seeker.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

    def _create_workspace_tab(self):
        ttk.Label(
            self.workspace_tab,
            text="File Controls",
            font=("Segoe UI", 12, "bold"),
            style="Panel.TLabel",
        ).pack(pady=10)

        file_frame = ttk.Frame(self.workspace_tab, style="Panel.TFrame")
        file_frame.pack(fill=tk.X, padx=20, pady=10)

        self.load_btn = ttk.Button(file_frame, text="Load WAV File")
        self.load_btn.pack(side=tk.LEFT, padx=5)
        ToolTip(self.load_btn, "Load a WAV/MP3/FLAC audio file to master")

        self.home_btn = ttk.Button(file_frame, text="Home")
        self.home_btn.pack(side=tk.LEFT)
        ToolTip(self.home_btn, "Return to the main landing page")

        self.file_label = ttk.Label(
            file_frame, text="No file loaded", style="Panel.TLabel"
        )
        self.file_label.pack(side=tk.LEFT, padx=20)

        # Presets
        preset_frame = ttk.Frame(self.workspace_tab, style="Panel.TFrame")
        preset_frame.pack(fill=tk.X, padx=20, pady=10)

        lbl_preset = ttk.Label(
            preset_frame, text="Genre Preset:", width=15, style="Panel.TLabel"
        )
        lbl_preset.pack(side=tk.LEFT)
        ToolTip(lbl_preset, "Select a genre to apply preset mastering settings")
        self.preset_combo = ttk.Combobox(
            preset_frame, state="readonly", font=("Segoe UI", 10)
        )
        self.preset_combo.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)

        self.save_preset_btn = ttk.Button(preset_frame, text="Save")
        self.save_preset_btn.pack(side=tk.RIGHT)
        ToolTip(self.save_preset_btn, "Save current settings as a preset")

        # Reference Track
        ttk.Label(
            self.workspace_tab,
            text="Reference Track",
            font=("Segoe UI", 11, "bold"),
            style="Panel.TLabel",
        ).pack(pady=(20, 5))

        ref_frame = ttk.Frame(self.workspace_tab, style="Panel.TFrame")
        ref_frame.pack(fill=tk.X, padx=20, pady=5)

        self.load_ref_btn = ttk.Button(ref_frame, text="Select Reference Track")
        self.load_ref_btn.pack(side=tk.LEFT)
        ToolTip(
            self.load_ref_btn,
            "Choose a reference track to match tonal balance\nSupports WAV files or YouTube URLs",
        )

        self.match_status_label = ttk.Label(
            ref_frame, text="None Loaded", style="Panel.TLabel"
        )
        self.match_status_label.pack(side=tk.LEFT, padx=10)

        self.clear_ref_btn = ttk.Button(ref_frame, text="Clear")
        self.clear_ref_btn.pack(side=tk.RIGHT)
        ToolTip(self.clear_ref_btn, "Clear the reference track")

        match_frame = ttk.Frame(self.workspace_tab, style="Panel.TFrame")
        match_frame.pack(fill=tk.X, padx=20, pady=10)

        lbl_match = ttk.Label(
            match_frame, text="Apply Match (%)", width=15, style="Panel.TLabel"
        )
        lbl_match.pack(side=tk.LEFT)
        ToolTip(
            lbl_match,
            "Blends reference EQ curve into track\n0% = Original | 100% = Full Match",
        )
        self.match_amount_slider = ttk.Scale(
            match_frame,
            from_=0.0,
            to=100.0,
            orient=tk.HORIZONTAL,
            style="Horizontal.TScale",
        )
        self.match_amount_slider.set(0.0)
        self.match_amount_slider.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=10)
        self.match_amount_slider.state(["disabled"])

        self.match_btn = ttk.Button(self.workspace_tab, text="Auto-Match LUFS")
        self.match_btn.pack(pady=10)
        ToolTip(self.match_btn, "Analyze track and adjust gain to hit target LUFS")

    def _create_tone_tab(self):
        ttk.Label(
            self.tone_tab,
            text="EQ & Tone Controls",
            font=("Segoe UI", 12, "bold"),
            style="Panel.TLabel",
        ).pack(pady=10)

        # Input Gain
        gain_frame = ttk.Frame(self.tone_tab, style="Panel.TFrame")
        gain_frame.pack(fill=tk.X, padx=20, pady=5)
        lbl_gain = tk.Label(
            gain_frame,
            text="Input Gain (dB)",
            bg=Colors.BG_PANEL,
            fg="#4CAF50",
            font=("Segoe UI", 10, "bold"),
            width=15,
        )
        lbl_gain.pack(side=tk.LEFT)
        ToolTip(
            lbl_gain,
            "Pre-processing volume level.\nBalance quiet mixes before DSP chain.",
        )
        self.gain_slider = ttk.Scale(
            gain_frame,
            from_=-24.0,
            to=12.0,
            orient=tk.HORIZONTAL,
            style="Horizontal.TScale",
        )
        self.gain_slider.set(0.0)
        self.gain_slider.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=10)

        # Air Shelf
        air_frame = ttk.Frame(self.tone_tab, style="Panel.TFrame")
        air_frame.pack(fill=tk.X, padx=20, pady=5)
        lbl_air = ttk.Label(
            air_frame, text="Air Shelf (dB)", width=15, style="Panel.TLabel"
        )
        lbl_air.pack(side=tk.LEFT)
        ToolTip(
            lbl_air,
            "High-frequency brightness shelf at 10kHz.\nAdds 'air' and sparkle to the mix.",
        )
        self.air_slider = ttk.Scale(
            air_frame,
            from_=0.0,
            to=12.0,
            orient=tk.HORIZONTAL,
            style="Horizontal.TScale",
        )
        self.air_slider.set(2.0)
        self.air_slider.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=10)

        # Air Frequency
        air_freq_frame = ttk.Frame(self.tone_tab, style="Panel.TFrame")
        air_freq_frame.pack(fill=tk.X, padx=20, pady=5)
        lbl_air_freq = ttk.Label(
            air_freq_frame, text="Air Freq (kHz)", width=15, style="Panel.TLabel"
        )
        lbl_air_freq.pack(side=tk.LEFT)
        ToolTip(lbl_air_freq, "Crossover for the Air Shelf.\n8kHz for presence, 12kHz for shimmer.")
        self.air_freq_slider = ttk.Scale(
            air_freq_frame,
            from_=8.0,
            to=16.0,
            orient=tk.HORIZONTAL,
            style="Horizontal.TScale",
        )
        self.air_freq_slider.set(10.0)
        self.air_freq_slider.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)
        self.air_freq_val = ttk.Label(
            air_freq_frame, text="10.0 kHz", width=8, style="Panel.TLabel"
        )
        self.air_freq_val.pack(side=tk.RIGHT)

        # Low-Bass Boost
        low_bass_frame = ttk.Frame(self.tone_tab, style="Panel.TFrame")
        low_bass_frame.pack(fill=tk.X, padx=20, pady=5)
        lbl_low_bass = ttk.Label(
            low_bass_frame, text="Low-Bass (dB)", width=15, style="Panel.TLabel"
        )
        lbl_low_bass.pack(side=tk.LEFT)
        ToolTip(lbl_low_bass, "Sub-bass weight boost at 100Hz.\nAdds 'thump' and foundation.")
        self.low_bass_slider = ttk.Scale(
            low_bass_frame,
            from_=0.0,
            to=6.0,
            orient=tk.HORIZONTAL,
            style="Horizontal.TScale",
        )
        self.low_bass_slider.set(0.0)
        self.low_bass_slider.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=10)

        # Presence
        presence_frame = ttk.Frame(self.tone_tab, style="Panel.TFrame")
        presence_frame.pack(fill=tk.X, padx=20, pady=5)
        lbl_presence = ttk.Label(
            presence_frame, text="Presence (dB)", width=15, style="Panel.TLabel"
        )
        lbl_presence.pack(side=tk.LEFT)
        ToolTip(lbl_presence, "3kHz presence boost.\nBrings vocals and snare forward.")
        self.presence_slider = ttk.Scale(
            presence_frame,
            from_=0.0,
            to=6.0,
            orient=tk.HORIZONTAL,
            style="Horizontal.TScale",
        )
        self.presence_slider.set(3.0)
        self.presence_slider.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=10)

        # Mud Cleanup
        mud_frame = ttk.Frame(self.tone_tab, style="Panel.TFrame")
        mud_frame.pack(fill=tk.X, padx=20, pady=5)
        self.mud_bypass_var = tk.BooleanVar(value=True)
        self.mud_bypass_chk = ttk.Checkbutton(
            mud_frame,
            text="Mud Cleanup",
            variable=self.mud_bypass_var,
            style="Panel.TCheckbutton",
        )
        self.mud_bypass_chk.pack(side=tk.LEFT)
        ToolTip(
            self.mud_bypass_chk,
            "Cuts 300-500Hz boxiness.\nCleans up muddy center channel.",
        )
        self.mud_slider = ttk.Scale(
            mud_frame,
            from_=0.0,
            to=6.0,
            orient=tk.HORIZONTAL,
            style="Horizontal.TScale",
        )
        self.mud_slider.set(2.0)
        self.mud_slider.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=10)

        # Saturation Header
        lbl_exciter = ttk.Label(
            self.tone_tab,
            text="Multi-Band Harmonic Exciter",
            font=("Segoe UI", 10, "bold"),
            style="Panel.TLabel",
        )
        lbl_exciter.pack(pady=(15, 5))
        ToolTip(
            lbl_exciter,
            "Adds harmonic saturation to audio.\nEnhances warmth and perceived loudness.",
        )

        exciter_frame = ttk.Frame(self.tone_tab, style="Panel.TFrame")
        exciter_frame.pack(fill=tk.X, padx=20, pady=5)

        self.exciter_bypass_var = tk.BooleanVar(value=False)
        self.exciter_bypass_chk = ttk.Checkbutton(
            exciter_frame, text="Bypass", variable=self.exciter_bypass_var
        )
        self.exciter_bypass_chk.pack(side=tk.RIGHT)
        ToolTip(self.exciter_bypass_chk, "Bypass the harmonic exciter")

        self.sat_mode_combo = ttk.Combobox(
            exciter_frame,
            values=["Soft Clip", "Tape", "Intelligent"],
            state="readonly",
            width=10,
            font=("Segoe UI", 9),
        )
        self.sat_mode_combo.set("Soft Clip")
        self.sat_mode_combo.pack(side=tk.RIGHT, padx=10)
        ttk.Label(exciter_frame, text="Mode:", style="Panel.TLabel").pack(side=tk.RIGHT)

        # Low Drive
        low_frame = ttk.Frame(self.tone_tab, style="Panel.TFrame")
        low_frame.pack(fill=tk.X, padx=20, pady=5)
        lbl_low = ttk.Label(low_frame, text="Low Drive", width=15, style="Panel.TLabel")
        lbl_low.pack(side=tk.LEFT)
        ToolTip(lbl_low, "Saturation for bass/kick (<250Hz).\nAdds weight and 'growl'")
        self.drive_low_slider = ttk.Scale(
            low_frame,
            from_=0.0,
            to=12.0,
            orient=tk.HORIZONTAL,
            style="Horizontal.TScale",
        )
        self.drive_low_slider.set(0.0)
        self.drive_low_slider.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=10)

        # Mid Drive
        mid_frame = ttk.Frame(self.tone_tab, style="Panel.TFrame")
        mid_frame.pack(fill=tk.X, padx=20, pady=5)
        lbl_mid = ttk.Label(mid_frame, text="Mid Drive", width=15, style="Panel.TLabel")
        lbl_mid.pack(side=tk.LEFT)
        ToolTip(
            lbl_mid,
            "Saturation for vocals/snare (250Hz-3kHz).\nAdds presence and punch",
        )
        self.drive_mid_slider = ttk.Scale(
            mid_frame,
            from_=0.0,
            to=12.0,
            orient=tk.HORIZONTAL,
            style="Horizontal.TScale",
        )
        self.drive_mid_slider.set(0.0)
        self.drive_mid_slider.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=10)

        # High Drive
        high_frame = ttk.Frame(self.tone_tab, style="Panel.TFrame")
        high_frame.pack(fill=tk.X, padx=20, pady=5)
        lbl_high = ttk.Label(
            high_frame, text="High Drive", width=15, style="Panel.TLabel"
        )
        lbl_high.pack(side=tk.LEFT)
        ToolTip(lbl_high, "Saturation for highs (>3kHz).\nAdds crunch and air detail")
        self.drive_high_slider = ttk.Scale(
            high_frame,
            from_=0.0,
            to=12.0,
            orient=tk.HORIZONTAL,
            style="Horizontal.TScale",
        )
        self.drive_high_slider.set(0.0)
        self.drive_high_slider.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=10)

    def _create_dynamics_tab(self):
        ttk.Label(
            self.dynamics_tab,
            text="Dynamics Controls",
            font=("Segoe UI", 12, "bold"),
            style="Panel.TLabel",
        ).pack(pady=10)

        # Master Glue
        glue_frame = ttk.Frame(self.dynamics_tab, style="Panel.TFrame")
        glue_frame.pack(fill=tk.X, padx=20, pady=5)
        lbl_glue = ttk.Label(
            glue_frame, text="Master Glue (dB)", width=15, style="Panel.TLabel"
        )
        lbl_glue.pack(side=tk.LEFT)
        ToolTip(
            lbl_glue, "Asymmetric M/S compression.\nGlues center while sides breathe."
        )
        self.glue_slider = ttk.Scale(
            glue_frame,
            from_=0.0,
            to=12.0,
            orient=tk.HORIZONTAL,
            style="Horizontal.TScale",
        )
        self.glue_slider.set(0.0)
        self.glue_slider.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=10)

        # Parallel Compression
        parallel_frame = ttk.Frame(self.dynamics_tab, style="Panel.TFrame")
        parallel_frame.pack(fill=tk.X, padx=20, pady=5)
        lbl_parallel = ttk.Label(
            parallel_frame, text="Parallel Comp (%)", width=15, style="Panel.TLabel"
        )
        lbl_parallel.pack(side=tk.LEFT)
        ToolTip(
            lbl_parallel,
            "New York style compression.\nFills quiet 'valleys', thickens body.",
        )
        self.parallel_slider = ttk.Scale(
            parallel_frame,
            from_=0.0,
            to=100.0,
            orient=tk.HORIZONTAL,
            style="Horizontal.TScale",
        )
        self.parallel_slider.set(0.0)
        self.parallel_slider.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=10)

        # Punch Boost
        punch_frame = ttk.Frame(self.dynamics_tab, style="Panel.TFrame")
        punch_frame.pack(fill=tk.X, padx=20, pady=5)
        self.punch_bypass_var = tk.BooleanVar(value=False)
        self.punch_bypass_chk = ttk.Checkbutton(
            punch_frame,
            text="Punch Boost",
            variable=self.punch_bypass_var,
            style="Panel.TCheckbutton",
        )
        self.punch_bypass_chk.pack(side=tk.LEFT)
        ToolTip(
            self.punch_bypass_chk,
            "60-100Hz boost on transient hits.\nAdds kick/bass impact.",
        )
        self.punch_slider = ttk.Scale(
            punch_frame,
            from_=0.0,
            to=12.0,
            orient=tk.HORIZONTAL,
            style="Horizontal.TScale",
        )
        self.punch_slider.set(0.0)
        self.punch_slider.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=10)

        # Limiter Section
        lbl_limiter = ttk.Label(
            self.dynamics_tab,
            text="Output Limiter",
            font=("Segoe UI", 10, "bold"),
            style="Panel.TLabel",
        )
        lbl_limiter.pack(pady=(20, 5))
        ToolTip(lbl_limiter, "True-peak limiter for loudness normalization")

        # Target LUFS
        lufs_frame = ttk.Frame(self.dynamics_tab, style="Panel.TFrame")
        lufs_frame.pack(fill=tk.X, padx=20, pady=5)
        lbl_lufs = ttk.Label(
            lufs_frame, text="Target LUFS", width=15, style="Panel.TLabel"
        )
        lbl_lufs.pack(side=tk.LEFT)
        ToolTip(lbl_lufs, "Final loudness target.\n-14 LUFS for Spotify/YouTube.")
        self.lufs_slider = ttk.Scale(
            lufs_frame,
            from_=-24.0,
            to=-5.0,
            orient=tk.HORIZONTAL,
            style="Horizontal.TScale",
        )
        self.lufs_slider.set(-14.0)
        self.lufs_slider.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=10)

        # Limiter Ceiling
        ceiling_frame = ttk.Frame(self.dynamics_tab, style="Panel.TFrame")
        ceiling_frame.pack(fill=tk.X, padx=20, pady=5)
        lbl_ceiling = ttk.Label(
            ceiling_frame, text="Ceiling (dBFS)", width=15, style="Panel.TLabel"
        )
        lbl_ceiling.pack(side=tk.LEFT)
        ToolTip(lbl_ceiling, "Maximum peak level.\n-0.2 for loudness, -1.0 for safety.")
        self.ceiling_slider = ttk.Scale(
            ceiling_frame,
            from_=-3.0,
            to=0.0,
            orient=tk.HORIZONTAL,
            style="Horizontal.TScale",
        )
        self.ceiling_slider.set(-1.0)
        self.ceiling_slider.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=10)

        self.match_btn = ttk.Button(self.dynamics_tab, text="Auto-Match LUFS", width=15)
        self.match_btn.pack(pady=20)

    def _create_stereo_tab(self):
        ttk.Label(
            self.stereo_tab,
            text="Stereo Imaging",
            font=("Segoe UI", 12, "bold"),
            style="Panel.TLabel",
        ).pack(pady=10)

        # Stereo Width
        width_frame = ttk.Frame(self.stereo_tab, style="Panel.TFrame")
        width_frame.pack(fill=tk.X, padx=20, pady=5)
        lbl_width = tk.Label(
            width_frame,
            text="Stereo Width (dB)",
            bg=Colors.BG_PANEL,
            fg="#4CAF50",
            font=("Segoe UI", 10, "bold"),
            width=15,
        )
        lbl_width.pack(side=tk.LEFT)
        ToolTip(
            lbl_width,
            "Enhances stereo image by boosting side-channel.\nAdds dimension and 'bigness'.",
        )
        self.width_slider = ttk.Scale(
            width_frame,
            from_=-6.0,
            to=6.0,
            orient=tk.HORIZONTAL,
            style="Horizontal.TScale",
        )
        self.width_slider.set(0.0)
        self.width_slider.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=10)

        # Mono Maker
        lbl_mono_header = ttk.Label(
            self.stereo_tab,
            text="Mono Maker (Bass Tightening)",
            font=("Segoe UI", 10, "bold"),
            style="Panel.TLabel",
        )
        lbl_mono_header.pack(pady=(20, 5))
        ToolTip(
            lbl_mono_header,
            "Forces bass to mono for tighter low-end.\nEssential for club/festival masters.",
        )

        mono_header = ttk.Frame(self.stereo_tab, style="Panel.TFrame")
        mono_header.pack(fill=tk.X, padx=20, pady=5)
        self.mono_bypass_var = tk.BooleanVar(value=False)
        self.mono_bypass_chk = ttk.Checkbutton(
            mono_header, text="Bypass", variable=self.mono_bypass_var
        )
        self.mono_bypass_chk.pack(side=tk.RIGHT)
        ToolTip(self.mono_bypass_chk, "Bypass the mono maker")

        mono_frame = ttk.Frame(self.stereo_tab, style="Panel.TFrame")
        mono_frame.pack(fill=tk.X, padx=20, pady=5)
        lbl_mono = ttk.Label(
            mono_frame, text="Mono Crossover (Hz)", width=17, style="Panel.TLabel"
        )
        lbl_mono.pack(side=tk.LEFT)
        ToolTip(
            lbl_mono,
            "Frequencies below this point forced to mono.\n120-180Hz is typical.",
        )
        self.mono_freq_slider = ttk.Scale(
            mono_frame,
            from_=20.0,
            to=500.0,
            orient=tk.HORIZONTAL,
            style="Horizontal.TScale",
        )
        self.mono_freq_slider.set(150.0)
        self.mono_freq_slider.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)
        self.mono_freq_val = ttk.Label(
            mono_frame, text="150 Hz", width=8, style="Panel.TLabel"
        )
        self.mono_freq_val.pack(side=tk.RIGHT)

    def create_footer(self):
        pass  # Export moved to header

    def show_hands_on(self):
        """Hides the landing frame to reveal the mastering console."""
        if hasattr(self, "landing_frame"):
            self.landing_frame.place_forget()

    def show_landing_page(self):
        """Re-displays the landing frame."""
        if hasattr(self, "landing_frame"):
            self.landing_frame.place(relx=0, rely=0, relwidth=1, relheight=1)
            self.landing_frame.lift()

    def _on_spacebar(self, event):
        """Global spacebar handler — routes to whichever window has focus."""
        focused = self.focus_get()
        if (
            focused
            and isinstance(focused, (tk.Entry, ttk.Entry))
            and not isinstance(focused, ttk.Combobox)
        ):
            return

        if hasattr(self, "landing_frame") and self.landing_frame.winfo_viewable():
            return

        toplevel = event.widget.winfo_toplevel()
        if toplevel == self:
            self.controller.toggle_play()
        elif hasattr(toplevel, "toggle_play"):
            toplevel.toggle_play()
        return "break"

    def update_visualizer(self):
        try:
            while not self.vis_queue.empty():
                msg = self.vis_queue.get_nowait()
                if msg["type"] == "meters":
                    rms_l, peak_l, rms_r, peak_r = msg["data"]
                    self.meter_l.set_level(rms_l, peak_l)
                    self.meter_r.set_level(rms_r, peak_r)
                elif msg["type"] == "lufs":
                    self.meter_lufs.update_lufs(msg["data"])
                elif msg["type"] == "progress":
                    self.waveform_seeker.set_progress(msg["data"])
                elif msg["type"] == "render_complete":
                    self.controller._on_render_complete(msg["data"])
                elif msg["type"] == "preview_complete":
                    self.controller._on_preview_complete(msg["data"])
                elif msg["type"] == "render_error":
                    self.controller._on_render_error(msg["data"])
                elif msg["type"] == "fft_data":
                    self.fft_visualizer.update_fft(
                        msg["data"], msg.get("sample_rate", 44100)
                    )
        except Exception as e:
            pass

        self.after(30, self.update_visualizer)
