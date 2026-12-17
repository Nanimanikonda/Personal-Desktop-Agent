from array import array
from collections import deque
from operator import mul
from statistics import median
import math
import re
import winsound
import sounddevice as sd
import speech_recognition as sr
import win32com.client

RATE = 16000
BLOCK = 1600
PRE_ROLL = 7
END_SILENCE = 10
LONG_END_SILENCE = 16
MAX_BLOCKS = 150                              
_clean = str.maketrans("", "", "*#`")
_recognizer = sr.Recognizer()
_recognizer.operation_timeout = 10
_noise = None             
_mic = None                                 
_beep_due = False                              
def _create_voice():
    voice = win32com.client.Dispatch("SAPI.SpVoice")
    voice.Rate = 1
    for token in voice.GetVoices():
        if "zira" in token.GetDescription().lower():
            voice.Voice = token
            break
    return voice
_voice = _create_voice()
def speak(text):
    global _beep_due
    text = re.sub(r"https?://\S+", "a link", text)
    text = re.sub(r"[\u2600-\u27BF\U00010000-\U0010FFFF]", "", text)
    text = text.translate(_clean).strip()
    if text:
        _voice.Speak(text, 16)
        _beep_due = True
def loudness(data):
    samples = array("h", data)
    if not samples:
        return 0
    return math.sqrt(sum(map(mul, samples, samples)) / len(samples))
def _record():
    global _noise, _mic, _beep_due
    if _mic is None:
        _mic = sd.RawInputStream(samplerate=RATE, blocksize=BLOCK,channels=1, dtype="int16")
    if _beep_due:
        winsound.Beep(1000, 120)
        _beep_due = False
    _mic.start()
    try:
        def read():
            return bytes(_mic.read(BLOCK)[0])
        frames = deque(maxlen=PRE_ROLL)
        if _noise is None:
            first = [read() for _ in range(5)]
            _noise = min(median(map(loudness, first)), 500)
            frames.extend(first)
        print("🎤 Listening...")
        started = False
        loud_count = quiet = spoken = 0
        for _ in range(MAX_BLOCKS):
            data = read()
            volume = loudness(data)
            loud = volume > max(_noise * 2, 150)
            frames.append(data)
            if not started:
                loud_count = loud_count + 1 if loud else 0
                if not loud:
                    _noise = 0.9 * _noise + 0.1 * volume
                if loud_count >= 2:
                    started = True
                    frames = list(frames)
            else:
                spoken += loud
                quiet = 0 if loud else quiet + 1
                limit = LONG_END_SILENCE if spoken > 30 else END_SILENCE
                if quiet >= limit:
                    break
        else:
            _noise = None
    finally:
        _mic.stop()
    if not started:
        return b""
    if quiet > 3:
        del frames[-(quiet - 3):]
    return b"".join(frames)
def listen():
    global _mic
    try:
        audio = _record()
    except Exception as e:
        print("Microphone error:", e)
        if _mic is not None:
            _mic.close()
            _mic = None
        return ""
    if not audio:
        print("No speech detected.")
        return ""
    try:
        result = _recognizer.recognize_google(
            sr.AudioData(audio, RATE, 2), language="en-IN",
            show_all=True)
        if not result:
            print("Could not understand the speech.")
            return ""
        guesses = [a["transcript"] for a in result["alternative"]]
        text = next((g for g in guesses if "jarvis" in g.lower()),
                    guesses[0])                
        print("Recognized:", text)
        return text
    except sr.RequestError as e:
        print("Google speech recognition error:", e)
    except Exception as e:                     
        print("Recognition error:", e)
    return ""