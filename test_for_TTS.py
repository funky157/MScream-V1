from TTS.api import TTS
import sounddevice as sd
import soundfile as sf

tts = TTS(model_name="tts_models/en/ljspeech/glow-tts")
tts.tts_to_file(text="This is the fast TTS model speaking!", file_path="output.wav")
data, samplerate = sf.read("output.wav")
sd.play(data, samplerate)
sd.wait()
