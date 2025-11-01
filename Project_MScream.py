import psutil
import numpy as np
import sounddevice as sd
import threading
import time

SAMPLE_RATE = 44100

AVERAGING_WINDOW = int(input("Averaging window (in seconds, e.g., 10): "))
CPU_USAGE_THRESHOLD = int(input("CPU usage threshold (%): "))

usage_history = []
running = False
intensity = 0.0

def scream_wave(t, intensity):
    # Base scream pitch (male) with overtones/harmonics
    base_freq = 220 + intensity * 500  # base pitch rises with load
    harmonics = sum([
        np.sin(2 * np.pi * base_freq * t),               # Fundamental
        0.7 * np.sin(2 * np.pi * 2 * base_freq * t),     # 2nd harmonic
        0.5 * np.sin(2 * np.pi * 3 * base_freq * t),     # 3rd harmonic
        0.2 * np.sin(2 * np.pi * 4 * base_freq * t),     # 4th harmonic
    ])
    # White noise for "breathiness" and harshness
    noise_gain = 0.15 + intensity * 0.35
    noise = np.random.normal(0, 1, size=t.shape) * noise_gain
    # Tremolo / amplitude modulation
    trem_speed = 5 + intensity * 7
    tremolo = 0.7 + 0.3 * np.sin(2 * np.pi * trem_speed * t)
    # Envelope for human-like effect (attack, sustain)
    envelope = np.clip(t / 0.2, 0, 1) * np.clip((1.5 - t) / 1.2, 0, 1)
    # Final mix, normalized
    scream = (harmonics * tremolo + noise) * envelope
    scream = scream * (0.5 + 0.5 * intensity)
    return scream

def audio_callback(outdata, frames, time_info, status):
    global intensity
    t = (np.arange(frames) + audio_callback.offset) / SAMPLE_RATE
    # Loop t for seamless continuity
    loop_t = (t % 0.01)  # Seamless looping every 1.5s
    scream = scream_wave(loop_t, intensity)
    outdata[:] = scream.reshape(-1, 1)
    audio_callback.offset += frames

audio_callback.offset = 0

def scream_loop():
    with sd.OutputStream(channels=1, callback=audio_callback, samplerate=SAMPLE_RATE):
        while running:
            time.sleep(0.1)  # Thread alive

def monitor_loop():
    global running, intensity
    scream_thread = None
    try:
        while True:
            usage = psutil.cpu_percent(interval=1)
            usage_history.append(usage)
            if len(usage_history) > AVERAGING_WINDOW:
                usage_history.pop(0)
            avg_usage = sum(usage_history)/len(usage_history)
            print(f"\rCPU Usage (avg over {len(usage_history)}s): {avg_usage:.2f}%", end="")
            trigger = avg_usage > CPU_USAGE_THRESHOLD
            mod_intensity = min(1.0, max(0.0, (avg_usage - CPU_USAGE_THRESHOLD) / 50.0))
            if trigger and not running:
                intensity = mod_intensity
                running = True
                scream_thread = threading.Thread(target=scream_loop, daemon=True)
                scream_thread.start()
            elif trigger and running:
                intensity = mod_intensity
            elif not trigger and running:
                running = False
                intensity = 0.0
            # No extra sleep needed; interval=1 already
    except KeyboardInterrupt:
        print("\nStopped.")
        if running:
            running = False
            intensity = 0.0
        time.sleep(1)

if __name__ == "__main__":
    monitor_loop()
