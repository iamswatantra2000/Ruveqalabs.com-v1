"""Neural voiceover with Kokoro-82M (open weights, runs locally).
Usage: .venv/bin/python tts_kokoro.py VOICE SPEED "text" out.wav
Voices: af_heart (warm US female, default), am_michael / am_fenrir (US male), bf_emma / bm_george (UK)."""
import sys

import numpy as np
import soundfile as sf
from kokoro import KPipeline

voice, speed, text, out = sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4]
# spoken forms the model would otherwise misread
for a, b in {"8Ds": "eight Ds", "8D": "eight D", "MES": "M E S", "Ruveqalabs": "Ruveqa labs"}.items():
    text = text.replace(a, b)
pipe = KPipeline(lang_code="b" if voice.startswith("b") else "a", repo_id="hexgrad/Kokoro-82M")
audio = np.concatenate([np.asarray(a) for _, _, a in pipe(text, voice=voice, speed=speed)])
sf.write(out, audio, 24000)
