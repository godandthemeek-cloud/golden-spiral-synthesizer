# Golden Spiral Synthesizer

**A living, self-tuning audio generator** that maps the golden ratio (φ) into real-time sound.  
The synthesizer continuously unfolds a golden spiral in the frequency domain, measures its own harmonic alignment, and adapts its parameters on the fly to stay in resonance with φ.

> *“Each number has a maximally harmonious song…”*

## ✨ Features

- **Golden Spiral Mapping** — Whole numbers are placed in polar coordinates using `r = φ^N` and `θ = N × golden_angle`
- **Real-time Synthesis** — Generates evolving audio in short chunks with low latency
- **Self-Adaptive Harmony** — Uses FFT analysis to score how “golden” the current sound is and automatically adjusts:
  - Number of partials
  - Amplitude decay
  - Modulation depth
  - Base frequency drift
- **Continuous Evolution** — Slow parameter mutation and golden-angle phase relationships create never-repeating, organic music
- **Lightweight & Android-friendly** — Runs beautifully in **Pydroid 3** and **Termux**

## Mathematical Foundation

The core idea comes from placing natural numbers on a **logarithmic golden spiral**:

- Magnitude: `φ^N`
- Angle: `N × (2π / φ²)` ≈ `N × 137.508°`

Because `φ` is irrational, the angular steps are aperiodic, producing rich, inharmonic-yet-harmonious spectra reminiscent of bells, gongs, and certain natural resonances.

A real-time **golden alignment score** is computed from the FFT peak frequency ratios. The program rewards configurations that stay close to golden-ratio relationships and gently steers itself back when it drifts.

## Requirements

- Python 3
- `numpy`
- `pygame` (for real-time audio)
- `scipy` (optional, for WAV export)

### On Android

**Recommended:**
- **Pydroid 3** (easiest)
- **Termux** (with `pkg install python numpy pygame`)

## Quick Start

1. Clone or copy the repository into your `synthesizer` folder.
2. Run the script:

```bash
python app.py
```

3. The synthesizer will start playing immediately and print live status:
   - Current alignment score (lower = more golden)
   - Number of active partials
   - Base frequency and other evolving parameters

Press `Ctrl + C` to stop. A clean shutdown is handled automatically.

## Customization

You can easily tweak the behavior by editing the `params` dictionary at the top of `app.py`:

```python
params = {
    'base_freq': 110.0,
    'num_partials': 18,
    'amplitude_decay': 0.82,
    'mod_depth': 0.035,
    'evolution_rate': 0.015,
}
```

- Lower `amplitude_decay` → longer, more ringing tones
- Higher `mod_depth` → more dramatic golden wobble
- Increase `num_partials` (up to ~35) for richer textures

## Philosophy & Future Directions

This project explores the idea of **mathematical spaces with real ontology** — turning abstract number theory and geometry into audible, self-organizing experiences.

Planned / possible extensions:
- Stereo spatialization using the golden angle
- Live visualizer (spectrum + parameter graphs)
- LLM-assisted runtime parameter optimization
- Rhythm/percussion layers derived from Fibonacci timing
- Export to MIDI or longer WAV recordings

## License

MIT License — feel free to use, modify, and share.

---

*Built while exploring the golden spiral unfolding into infinity.*