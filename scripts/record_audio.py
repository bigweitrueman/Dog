import os
import sounddevice as sd
from scipy.io.wavfile import write
from pydub import AudioSegment

def record_audio_to_mp3(mp3_filename="output.mp3", duration=5, fs=16000):
    wav_filename = "temp.wav"
    print(f"🎤 录音 {duration} 秒...")
    audio = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype='int16')
    sd.wait()
    write(wav_filename, fs, audio)
    print(f"✅ 录音完成，保存为临时 WAV 文件: {wav_filename}")

    # 转换 wav -> mp3
    print(f"🔄 开始转换 WAV 到 MP3: {mp3_filename}")
    sound = AudioSegment.from_wav(wav_filename)
    # 确保采样率16k，单声道，16位
    sound = sound.set_frame_rate(fs).set_channels(1).set_sample_width(2)
    sound.export(mp3_filename, format="mp3", bitrate="64k")
    print(f"✅ 转换完成，MP3 文件保存为: {mp3_filename}")
    # 删除临时 wav
    os.remove(wav_filename)

