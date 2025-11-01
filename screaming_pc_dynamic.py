#Main code try this one

import random
import time
import psutil
from TTS.api import TTS
import sounddevice as sd
import soundfile as sf

# Message lists for various system load levels
# --- CPU Usage Message Lists (Expanded for Personality) ---

# Low Usage - Confident, Bored, or Relaxed
messages_low = [
    "   I'm okay, just a bit warm.",
    "   No worries, just chilling.",
    "   Things are smooth right now.",
    "   Is that all you got? I was built for more!",
    "   Just stretching my legs, waiting for the real work.",
    "   Zzz... wake me up when it gets interesting.",
    "   Easy peasy, lemon squeezy. Next task!",
    "   Boredom setting in. Assign me something serious, dude.",
]

# Medium Usage - Challenged, Focused, or Warming Up
messages_medium = [
    "   It's getting hot in here!",
    "   Whoa! System load is rising!",
    "   I'm starting to sweat!",
    "   This is just my warm-up, don't get too excited.",
    "   Picking up the pace! I see a challenge on the horizon.",
    "   Deep breath... I can handle this. Don't push it, though.",
    "   That's the best you can do? Fine, I'll take it.",
    "   Focus, focus. Running smoothly, but I'm paying attention now.",
]

# High Usage - Stressed, Overwhelmed, or Panicked
messages_high = [
    "   Aaah! Save me! The system is on fire!",
    "   Help! I can't take this anymore!",
    "   Warning! Overheating may occur!",
    "   Emergency! Shut something down, please!",
    "   I am BURNING! Get this load off me, I did not sign up for this!",
    "   Abort! Abort! I'm seeing stars, this is too much!",
    "   If you want more, spend some more! I'm reaching my limit!",
    "   My fan is screaming! Close a tab, save a chip!",
    "   We are NOT having a good time! System overload imminent!",
]

# Example of how you might select a message:
# import random
# print(random.choice(messages_low))

def get_system_value(mode='cpu'):
    if mode == 'cpu':
        return psutil.cpu_percent(interval=1)
    elif mode == 'memory':
        return psutil.virtual_memory().percent
    elif mode == 'temperature':
        value = None
        try:
            temps = psutil.sensors_temperatures()
            for sensor_key in ['coretemp', 'cpu_thermal', 'acpitz', 'k10temp']:
                if sensor_key in temps:
                    value = max([t.current for t in temps[sensor_key]])
                    break
        except Exception:
            value = None
        if value is None:
            value = psutil.cpu_percent(interval=1)
        return value
    else:
        return psutil.cpu_percent(interval=1)

def get_intensity(mode, value):
    if mode in ['cpu', 'memory']:
        if value < 40:
            return 'low'
        elif value < 75:
            return 'medium'
        else:
            return 'high'
    else:  # temperature
        if value < 55:
            return 'low'
        elif value < 70:
            return 'medium'
        else:
            return 'high'

def speak(text):
    tts = TTS(model_name="tts_models/en/ljspeech/glow-tts")
    tts.tts_to_file(text=text, file_path="output.wav")
    data, samplerate = sf.read("output.wav")
    sd.play(data, samplerate)
    sd.wait()

if __name__ == "__main__":
    print("Choose system parameter for scream intensity:")
    print(" 1 - CPU usage\n 2 - Memory usage\n 3 - Temperature (if available)")
    mode_in = input("Enter 1, 2, or 3 (default is CPU): ")

    if mode_in == '2':
        mode = 'memory'
    elif mode_in == '3':
        mode = 'temperature'
    else:
        mode = 'cpu'

    # Initial value
    last_trigger_value = get_system_value(mode)
    range_start = last_trigger_value - 10
    range_end = last_trigger_value + 10
    range_time = time.time()
    print(f"Starting monitoring [{mode}], initial value: {last_trigger_value:.1f}")

    while True:
        value = get_system_value(mode)
        # If value shifts outside ±10 range, trigger speech
        if value < range_start or value > range_end:
            intensity = get_intensity(mode, value)
            if mode == 'cpu':
                msg_detail = f"CPU usage is at {value:.1f}%."
            elif mode == 'memory':
                msg_detail = f"Memory usage is at {value:.1f}%."
            elif mode == 'temperature':
                msg_detail = f"System temperature is at {value:.1f}°C."
            else:
                msg_detail = ""

            msg = {
                'low': random.choice(messages_low),
                'medium': random.choice(messages_medium),
                'high': random.choice(messages_high)
            }[intensity]
            speak_msg = f"{msg} {msg_detail}"
            print(f"[{time.strftime('%H:%M:%S')}] Screaming ({intensity.upper()}): {speak_msg}")
            speak(speak_msg)
            # Reset reference value and time
            last_trigger_value = value
            range_start = value - 10
            range_end = value + 10
            range_time = time.time()

        # If value has stayed in ±10 range for 15 seconds, trigger speech anyway
        elif time.time() - range_time > 15:
            intensity = get_intensity(mode, value)
            if mode == 'cpu':
                msg_detail = f"CPU usage is constant at {value:.1f}%."
            elif mode == 'memory':
                msg_detail = f"Memory usage is stable at {value:.1f}%."
            elif mode == 'temperature':
                msg_detail = f"System temperature is steady at {value:.1f}°C."
            else:
                msg_detail = ""

            msg = {
                'low': random.choice(messages_low),
                'medium': random.choice(messages_medium),
                'high': random.choice(messages_high)
            }[intensity]
            speak_msg = f"{msg} {msg_detail}"
            print(f"[{time.strftime('%H:%M:%S')}] Repeating ({intensity.upper()}): {speak_msg}")
            speak(speak_msg)
            # Reset reference time but keep the range
            range_time = time.time()

        # Sleep briefly (adjust as needed)
        time.sleep(1)
