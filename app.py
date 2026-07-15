import numpy as np
import pygame
import time

# ==================== GOLDEN CONSTANTS ====================
phi = (1 + np.sqrt(5)) / 2
golden_angle = 2 * np.pi / (phi ** 2)

# ==================== AUDIO SETUP ====================
SAMPLE_RATE = 44100
CHUNK_DURATION = 0.6          # seconds per chunk (balance latency vs smoothness)
CHUNK_SAMPLES = int(SAMPLE_RATE * CHUNK_DURATION)

pygame.mixer.pre_init(SAMPLE_RATE, size=-16, channels=1, buffer=512)
pygame.mixer.init()
print("Pygame mixer ready")

# ==================== SYNTHESIS PARAMETERS (self-modifying state) ====================
params = {
    'base_freq': 110.0,        # Hz
    'num_partials': 18,        # starts modest, can grow
    'amplitude_decay': 0.82,   # higher = more partials audible
    'mod_depth': 0.035,        # golden frequency/phase modulation strength
    'evolution_rate': 0.015,   # how fast parameters drift
}

MAX_PARTIALS = 35
MIN_PARTIALS = 8

def generate_chunk(params):
    """Generate one audio chunk based on current parameters."""
    t = np.linspace(0, CHUNK_DURATION, CHUNK_SAMPLES, endpoint=False)
    signal = np.zeros_like(t, dtype=np.float64)
    
    base = params['base_freq']
    decay = params['amplitude_decay']
    mod_depth = params['mod_depth']
    n_part = int(params['num_partials'])
    
    for n in range(n_part):
        freq = base * (phi ** n)
        
        # Golden-angle phase
        phase = n * golden_angle
        
        # Slow golden modulation (frequency wobble)
        mod = 1 + mod_depth * np.sin(2 * np.pi * 0.08 * t + phase * 0.7)
        freq_mod = freq * mod
        
        amp = (decay ** n) * 0.8
        
        partial = amp * np.sin(2 * np.pi * freq_mod * t + phase)
        signal += partial
    
    # Gentle overall envelope
    env = np.exp(-1.5 * t / CHUNK_DURATION)
    signal *= env
    
    # Normalize
    max_val = np.max(np.abs(signal))
    if max_val > 0:
        signal /= max_val
    
    return signal * 0.85

def compute_golden_alignment(signal):
    """Measure how 'golden' the current sound is via FFT peak ratios."""
    fft = np.fft.rfft(signal)
    freqs = np.fft.rfftfreq(len(signal), 1/SAMPLE_RATE)
    magnitude = np.abs(fft)
    
    # Find top peaks (ignore DC and very low freqs)
    peaks_idx = np.argsort(magnitude[10:])[-8:] + 10   # top 8 significant peaks
    peak_freqs = freqs[peaks_idx]
    peak_freqs = np.sort(peak_freqs[peak_freqs > 50])  # filter noise
    
    if len(peak_freqs) < 2:
        return 1.0  # neutral/bad score
    
    ratios = peak_freqs[1:] / peak_freqs[:-1]
    # How close are the ratios to powers of phi?
    target_ratios = [phi, phi**2, 1/phi, phi**0.5]  # common golden musical ratios
    scores = []
    for r in ratios:
        closest = min(abs(np.log(r / tr)) for tr in target_ratios)
        scores.append(closest)
    
    alignment = np.mean(scores)   # lower = better golden alignment
    return alignment

def adapt_parameters(params, alignment_score, chunk_count):
    """Self-modify parameters toward better golden harmony."""
    # Good alignment → reward: grow complexity
    if alignment_score < 0.08:   # threshold for "very golden"
        params['num_partials'] = min(MAX_PARTIALS, params['num_partials'] + 0.8)
        params['mod_depth'] = min(0.12, params['mod_depth'] + 0.002)
        params['amplitude_decay'] = max(0.75, params['amplitude_decay'] - 0.001)
    else:
        # Drift back toward harmony
        params['num_partials'] = max(MIN_PARTIALS, params['num_partials'] - 0.3)
        params['mod_depth'] *= 0.995
    
    # Slow continuous evolution (the spiral "unfolds")
    params['base_freq'] *= (1 + params['evolution_rate'] * np.sin(chunk_count * 0.03))
    params['base_freq'] = np.clip(params['base_freq'], 80, 220)
    
    # Gentle random mutation every ~20 chunks (self-modification flavor)
    if chunk_count % 20 == 0:
        params['amplitude_decay'] += np.random.uniform(-0.005, 0.005)
        params['amplitude_decay'] = np.clip(params['amplitude_decay'], 0.70, 0.92)
    
    return params

# ==================== MAIN REAL-TIME LOOP ====================
print("Starting golden spiral self-tuning tone... (Ctrl+C to stop)")
print("Watch the alignment score and parameter changes in real time.\n")

chunk_count = 0
try:
    while True:
        # 1. Generate audio with current parameters
        audio = generate_chunk(params)
        
        # 2. Measure golden alignment
        alignment = compute_golden_alignment(audio)
        
        # 3. Adapt / self-modify
        params = adapt_parameters(params, alignment, chunk_count)
        
        # 4. Convert to 16-bit and play
        audio_int16 = np.int16(audio * 32767)
        sound = pygame.sndarray.make_sound(audio_int16)
        sound.play()
        
        # 5. Status output (every few chunks)
        if chunk_count % 5 == 0:
            print(f"Chunk {chunk_count:4d} | "
                  f"Alignment: {alignment:.4f} (lower=better) | "
                  f"Partials: {int(params['num_partials']):2d} | "
                  f"Base: {params['base_freq']:.1f} Hz | "
                  f"Decay: {params['amplitude_decay']:.3f} | "
                  f"Mod: {params['mod_depth']:.4f}")
        
        # Wait roughly for the chunk to finish (simple timing)
        time.sleep(CHUNK_DURATION * 0.92)
        chunk_count += 1

except KeyboardInterrupt:
    print("\nStopped by user. Final parameters:")
    print(params)
    pygame.mixer.quit()