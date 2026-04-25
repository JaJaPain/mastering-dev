# TODO: Mastering App Enhancements

## Completed ✅

- [x] **Low-shelf boost (~100 Hz)** — `low_bass_db` slider in Tone tab
- [x] **Air Shelf shifted to 8–10 kHz** — `air_freq_slider` in Tone tab (8–16 kHz range)
- [x] **Stereo widening knob** — `width_slider` in Stereo tab
- [x] **"Tape"-style saturation mode** — `sat_mode_combo` selector
- [x] **"Studio-Fire" preset** — BandLab-inspired defaults bundled in `presets.json`
- [x] **Parallel NY-style compression** — `parallel_slider` in Dynamics tab
- [x] **Limiter ceiling control** — `ceiling_slider` in Dynamics tab
- [x] **LUFS target control** — `lufs_slider` in Dynamics tab
- [x] **Mud-cleanup depth knob** — `mud_slider` in Tone tab
- [x] **UI sliders for all new parameters** — compact layout preserved
- [x] **All presets inherit new knobs** — fallback defaults in controller
- [x] **Loudness Match toggle** — Comparison Console header (Preset Battle & Track Match)
- [x] **Fixed `linear_phase_eq` deletion** — restored function signature (Gemini Flash bug)
- [x] **Project isolation audit** — no cross-project paths remain

## Planned / In Progress

- [ ] **Tune default slider values** to match TODO spec (air=5dB, ceiling=-0.2, mud=3, low-bass=2)
- [ ] **Update README** to document new Loudness Match feature
- [ ] **Add tooltips** for Loudness Match toggle explaining what it does

---

## Mastering App Upgrade Roadmap

This document summarizes the technical suggestions and DSP modules discussed to bridge the gap between your custom mastering app and commercial "hyped" masters.

### 1. Core Frequency Enhancements (Bridging the Gap)

#### A. Low-End Weight & "Thump"
* **Done:** Low-Shelf Boost at 100Hz via `low_bass_db` parameter.
* **Done:** Punch Module targeting 60Hz–110Hz transients.

#### B. High-End Clarity & "Air"
* **Done:** Air Shelf frequency now configurable (8–16 kHz) via `air_freq_hz`.
* **Done:** Multi-band exciter applies saturation to High-Mids and Highs.

#### C. Mid-Range "Carve" (Removing Mud)
* **Done:** Parametric dip at 350–500Hz via `mud_cleanup_db`.

### 2. Comparison Features

#### Loudness Matching (NEW)
* **Done:** Toggle in Comparison Console header normalizes all tracks to the quietest LUFS.
* Eliminates volume bias during A/B preset battles and track matching.
* Shows loudness spread (dB) and "MATCHED ✓" status indicator.