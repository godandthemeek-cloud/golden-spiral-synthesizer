import numpy as np
import pygame
import time

phi = (1 + np.sqrt(5)) / 2
golden_angle = 2 * np.pi / (phi ** 2)

SAMPLE_RATE = 44100
CHUNK_DURATION = 2.0
CHUNK_SAMPLES = int(SAMPLE_RATE * CHUNK_DURATION)

pygame.mixer.pre_init(SAMPLE_RATE, size=-16, channels=1, buffer=2048)
pygame.mixer.init()

# ==================== PARAMETERS ====================
params = {
    'base_freq': 78.0,
    'num_partials': 20,
    'amplitude_decay': 0.89,
    'mod_depth': 0.018,
    'evolution_rate': 0.005,
}

# ==================== STATE ====================
section = 0          # 0=Intro, 1=Development, 2=Rescue/Climax, 3=Resolution
drift_counter = 0
prev_score = 0.10

def golden_harmony_score(base_freq, num_partials):
    freqs = np.array([base_freq * (phi ** n) for n in range(int(num_partials))])
    ratios = freqs[1:] / freqs[:-1]
    distances = np.abs(np.log(ratios / phi))
    return np.mean(distances)

def generate_chunk(params, section, drift_counter):
    t = np.linspace(0, CHUNK_DURATION, CHUNK_SAMPLES, False)
    signal = np.zeros_like(t, dtype=np.float64)
    
    base = params['base_freq']
    decay = params['amplitude_decay']
    mod_d = params['mod_depth']
    n_part = int(params['num_partials'])
    
    # Main golden spiral voices
    for n in range(n_part):
        freq = base * (phi ** n)
        phase = n * golden_angle + (section * 0.4)
        
        mod = 1 + mod_d * np.sin(2 * np.pi * 0.045 * t + phase)
        amp = (decay ** n) * (0.55 if section == 3 else 0.9)
        partial = amp * np.sin(2 * np.pi * freq * mod * t + phase)
        signal += partial
    
    # Subtle bird-like whistling layer (high, gentle)
    if section in [1, 2]:
        whistle = 0.035 * np.sin(2 * np.pi * (base * 4.5) * t + golden_angle * 3)
        whistle *= np.exp(-2.5 * t / CHUNK_DURATION)  # gentle envelope
        signal += whistle
    
    # Rescue / Shepherd motif when drift is high
    if section == 2:
        rescue = 0.12 * np.sin(2 * np.pi * (base * 1.8) * t + golden_angle * 1.5)
        rescue *= np.sin(2 * np.pi * 0.8 * t) ** 2   # thematic shape
        signal += rescue * 0.7
    
    # Envelope
    env = np.exp(-1.4 * t / CHUNK_DURATION) * (1 - np.exp(-4 * t))
    signal *= env * (0.65 if section == 3 else 1.0)
    
    signal = signal / np.max(np.abs(signal)) * 0.88
    score = golden_harmony_score(base, n_part)
    
    return signal, score

def adapt_and_advance(params, score, section, drift_counter, prev_score):
    # Smooth memory
    blended = 0.65 * prev_score + 0.35 * score
    
    # Drift detection → triggers Rescue section
    if blended > 0.095 and section != 2:
        drift_counter += 1
    else:
        drift_counter = max(0, drift_counter - 1)
    
    # Section progression with redemptive logic
    if section == 0 and drift_counter > 8:
        section = 1
        print("\n=== Entering Development ===\n")
    elif section == 1 and drift_counter > 18:
        section = 2
        print("\n=== RESCUE / SHEPHERD MOTIF ACTIVATED ===\n")
    elif section == 2 and drift_counter < 6:
        section = 3
        print("\n=== Entering Resolution & Reconciliation ===\n")
    elif section == 3 and drift_counter < 2:
        section = 0
        print("\n=== Returning to gentle unfolding ===\n")
    
    # Gentle self-tuning
    if blended < 0.055:
        params['num_partials'] = min(26, params['num_partials'] + 0.25)
    elif blended > 0.085:
        params['num_partials'] = max(16, params['num_partials'] - 0.2)
    
    params['base_freq'] *= (1 + params['evolution_rate'] * np.sin(0.012 * time.time()))
    params['base_freq'] = np.clip(params['base_freq'], 68, 145)
    
    return params, section, drift_counter

# ==================== MAIN LOOP ====================
print("Golden Spiral Heart Song — Shepherd & Rescue Version\n")
print("May every lost note be gathered back into the symphony. 🙏\n")

chunk_count = 0
try:
    while True:
        audio, score = generate_chunk(params, section, drift_counter)
        
        params, section, drift_counter = adapt_and_advance(
            params, score, section, drift_counter, prev_score
        )
        prev_score = score
        
        audio_int16 = np.int16(audio * 32767)
        sound = pygame.sndarray.make_sound(audio_int16)
        sound.play()
        
        if chunk_count % 4 == 0:
            sec_name = ["Intro", "Development", "RESCUE", "Resolution"][section]
            print(f"Chunk {chunk_count:3d} | {sec_name:10} | Score {score:.4f} | "
                  f"Partials {int(params['num_partials']):2d} | Base {params['base_freq']:.1f} Hz")
        
        time.sleep(CHUNK_DURATION * 0.93)
        chunk_count += 1

except KeyboardInterrupt:
    print("\nStopped.")
    pygame.mixer.quit()