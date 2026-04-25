# 🎙️ High-Fidelity Mastering Console v2.1

A professional-grade, locally-hosted audio mastering environment designed to deliver loud, clear, and competitively balanced tracks. Optimized for modern music production with specific tools for 3D depth, harmonic richness, and reference-grade accuracy.

---

## 📸 Screenshots

> See the app in action — [View the full screenshots folder here](./screenshots/)

| Landing Page | Workspace Tab | Tone Tab |
|---|---|---|
| [![Landing Page](./screenshots/LandingPage.png)](./screenshots/LandingPage.png) | [![Workspace](./screenshots/MainTab1.png)](./screenshots/MainTab1.png) | [![Tone](./screenshots/MainTab2.png)](./screenshots/MainTab2.png) |

| Dynamics Tab | Stereo Tab | Preset Battle Selection |
|---|---|---|
| [![Dynamics](./screenshots/MainTab3.png)](./screenshots/MainTab3.png) | [![Stereo](./screenshots/MainTab4.png)](./screenshots/MainTab4.png) | [![Battle Select](./screenshots/PresetBattleSelect.png)](./screenshots/PresetBattleSelect.png) |

| Preset Battle Console | Track Match Selection | Track Match Console |
|---|---|---|
| [![Battle Console](./screenshots/PresetBattleMain.png)](./screenshots/PresetBattleMain.png) | [![Track Match Select](./screenshots/TrackMatchSelect.png)](./screenshots/TrackMatchSelect.png) | [![Track Match](./screenshots/TrackMatchMain.png)](./screenshots/TrackMatchMain.png) |

**What's shown:**
- **Landing Dashboard** — Split-view portal to Preset Battles, Manual Mastering, or Track Match mode.
- **Main Mastering Console** — Four tabbed sections (Workspace, Tone, Dynamics, Stereo) with real-time L/R and LUFS metering.
- **Preset Battle** — Batch-master up to 4 genre presets and compare in a synced console with loudness matching.
- **Track Match** — Load custom master files from any source for side-by-side comparison.

---

## 🚀 Key Pro Features

### 0. **Two-Tier Performance Rendering ⚡**
We've optimized the manual mastering engine for **near-real-time feedback**.
- **Tier 1 (Instant):** Move a slider and hear the change in milliseconds. The app renders a short "audition window" (~8s) around your playhead instantly, bypassing expensive true-peak limiting for immediate tonal evaluation.
- **Tier 2 (Precise):** Once you stop sliding, a full-fidelity background render completes the entire track and replaces the audition buffer seamlessly.
- **Vectorized DSP:** All core compression and envelope followers have been rewritten using NumPy/SciPy `lfilter` vectorization, running up to 200x faster than standard Python loops.

### 1. **Intelligent Multi-Band Clipping**
Instead of a "one-size-fits-all" saturation, the **Intelligent Mode** uses three localized algorithms:
- **Hard Clipping (Low):** Instantaneous low-end peak truncation for drum punch without pumping.
- **Harmonic Shimmer (High):** Power-law excitation for high-frequency brilliance and detail.
- **Soft-Clip Warmth (Mid):** Smooth tanh saturation for vocal clarity and "analog" presence.

### 2. **Preset Battle ⚔️**
Stop guessing which "vibe" is best. Select up to 4 different mastering presets and run a **Batch Battle**. In just a few clicks, you get 4 different fully mastered versions that you can A/B test against each other in real-time.

**Battle Features:**
- **Instant Synced Soloing:** Flip between presets with zero latency. Hear the difference between "Radio Pop" and "Vinyl Warmth" instantly.
- **🔊 Loudness Match Toggle:** Normalize all tracks to the same perceived volume so you judge *tone*, not *loudness*. Eliminates the "louder = better" bias.
- **Real-Time Meter Bridge:** High-resolution L/R Peak and Integrated LUFS meters that swap instantly as you switch tracks.
- **Turbo-Bake Waveforms:** Powered by NumPy vectorization, generating high-res audio silhouettes in milliseconds.
- **Visual Loop Markers:** Precisely target the chorus or drop with visual highlighting and synced looping.
- **Efficiency Mode:** High-performance "Shadow Metering" runs off a downsampled buffer, keeping the UI silky smooth.

### 3. **Track Match Mode 🎧**
Sourced from different DAWs or outboard gear? Load up to 4 of your own custom master files (even at different sample rates) to compare them side-by-side in the Synced Comparison Console.

**Track Match Features:**
- **🔊 Loudness Match Toggle:** Same gain-matching as Preset Battle — ensures fair comparison across files mastered at different levels.
- **Universal Resampling:** High-fidelity `librosa` auto-resampling allows you to compare a 48kHz BandLab export against a 44.1kHz DAW export with zero friction.
- **Winner Designation:** Pick your favorite mix and the app handles the renaming and folder management for you.
- **Length Normalization:** Automatically pads shorter tracks with silence to ensure perfect sync during comparison.

### 4. **A/B Loudness Match (LM) 🔊**
The main mastering console now has an **LM button** right next to the A/B toggle:
- Instantly normalizes the processed (B) buffer to match the dry (A) signal's perceived loudness.
- Lets you judge your processing decisions purely on *tonal quality* — not volume bias.
- Automatically recalculates when a new render completes.
- Zero impact on export — it's a monitoring-only feature.

### 5. **Asymmetric M/S Glue**
Built for 3D depth. This system splits the audio into Mid (center) and Side (edges):
- **Mid Channel:** High-ratio VCA compression to lock the kick and snare into a solid "spine."
- **Side Channel:** Low-ratio, slow-release compression to let the guitars and spatial effects breathe and expand.

### 6. **AI-Ready Matching EQ (YouTube Support!) 🎼**
Match your tonal balance to your favorite professional song. Import any reference track, and the engine will:
- **YouTube URL Support** — Paste any YouTube link directly. The app auto-downloads the high-quality audio stream (via `yt-dlp`) and converts it to a reference-grade WAV instantly.
- **Tonal Breakdown** — Mathematically analyzes the target spectral signature using Welch's method.
- **Curve Generation** — Generates a custom Linear Phase FIR filter.
- **Blend Control** — Apply the professional "curve" to your own track with a variable blend (0-100%).

### 7. **AI-Powered Stem Splitter 🔬**
Isolate the core elements of any mix with industry-leading AI separation.
- **Deep Separation:** Extract Vocals, Drums, Bass, and Other (instruments) with clinical precision using the `htdemucs` hybrid transformer model.
- **Zero-Coupling Engine:** Runs as a self-contained background process, keeping the UI responsive while the AI "crunches" the audio.
- **One-Click Export:** Directly saves stems to your chosen folder and opens it automatically upon completion.

### 8. **Interactive Full-Song Navigator**
The bottom of the UI features a "Full Song Visualizer." Click anywhere on the waveform silhouette to instantly seek to that point in the track. Perfect for fast navigation between the verse and the chorus.

---

## 🛠️ Core DSP Chain

- **64-bit Internal Precision:** Operates in `float64` for virtually infinite headroom.
- **True Peak Limiter:** 4x oversampling catches Inter-Sample Peaks to ensure compliance across all streaming platforms.
- **Standard-Compliant LUFS:** Built-in ITU-R BS.1770-4 metering targets exact export levels (e.g., -14 LUFS).
- **Zero-Latency A/B Switching:** Pre-cached float32 buffers allow instant flipping between Dry and Wet signals — pointer-swap only, no copies.
- **Low-Bass Shelf:** Configurable sub-bass boost at 100Hz for foundation weight.
- **Configurable Air Shelf:** Variable frequency (8–16 kHz) high-shelf for presence or shimmer.
- **Parallel NY Compression:** Blend in parallel compressed signal for density without destroying transients.
- **Adjustable Limiter Ceiling:** From -3.0 to 0.0 dBFS — push the loudness or play it safe.

---

## 🎛️ Presets (20+ Genre-Tuned)

Every factory preset is fully tuned across **all** DSP parameters including low-bass boost, air frequency, and limiter ceiling:

| Preset | Style | Low Bass | Air Freq | Ceiling |
|---|---|---|---|---|
| Studio-Fire | Commercial Max | 2.0 dB | 8 kHz | -0.2 |
| Modern Rock | Punchy Aggressive | 1.5 dB | 9 kHz | -0.3 |
| Heavy Metal / Djent | Wall of Sound | 2.5 dB | 9 kHz | -0.1 |
| Hip-Hop / Trap | 808 Sub Focus | 3.0 dB | 10 kHz | -0.2 |
| Pop / Radio | Bright & Wide | 1.0 dB | 8 kHz | -0.3 |
| EDM / Club | Club System | 2.5 dB | 8 kHz | -0.1 |
| Cinematic / Trailer | Epic Impact | 3.0 dB | 8 kHz | -0.1 |
| Acoustic | Transparent | 0.5 dB | 12 kHz | -1.0 |
| Jazz / Fusion | Natural & Airy | 0.5 dB | 12 kHz | -1.0 |
| Classical | Zero Coloration | 0.0 dB | 14 kHz | -1.5 |

*...plus 10 more genre presets and support for user-saved custom presets.*

---

## 🚦 Getting Started

### Prerequisites
- **Python 3.10+** (Recommend 12.x)
- FFmpeg (Required for MP3/FLAC support via `pydub`/`ffmpeg`)

### Installation
1. Clone the repository:
   ```bash
   git clone https://github.com/JaJaPain/mastering-dev.git
   cd mastering-dev
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Execution
Simply run the diagnostic boot script:
```powershell
.\run.bat
```

---

## 📦 Built With
- **scipy / numpy:** High-performance signal processing.
- **pyloudnorm:** ITU-standard loudness measurements.
- **sounddevice:** Low-latency 32-bit float audio playback.
- **Pillow:** Dynamic UI icons and asset rendering.
- **librosa:** High-fidelity waveform analysis.
- **yt-dlp:** Automated YouTube audio stream fetching.

---

## 📜 License
Distributable under the **MIT License**. Use it for your home studio or your professional label.
