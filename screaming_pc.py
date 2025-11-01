import random
from TTS.api import TTS
import sounddevice as sd
import soundfile as sf

# List of fun/funny screaming phrases
messages = [
    "Aaah! My circuits are melting!",
    "Warning! System overload detected!",
    "I can't breathe—too many processes!",
    "Help! Free up some RAM, please!",
    "The CPU is sizzling, I'm burning up!",
    "Fan at full power! This isn't a jet engine!",
    "Too much data! Abort mission!",
    "Save me! System temperature rising!",
    "Stop! You're stressing me out!",
    "Caution: Screaming about disk space now.",
    "Why do you do this to me?",
]

def speak(text):
    tts = TTS(model_name="tts_models/en/ljspeech/glow-tts")
    tts.tts_to_file(text=text, file_path="output.wav")
    data, samplerate = sf.read("output.wav")
    sd.play(data, samplerate)
    sd.wait()

if __name__ == "__main__":
    message = random.choice(messages)
    print(f"Speaking: {message}")
    speak(message)
# it speaks out random phrases from the list