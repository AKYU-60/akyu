"""Crée une voix off en français : voix.py "texte" sortie.wav [--voix 0-9] [--vitesse 1.05]"""
import argparse, difflib, re

import numpy as np
import sherpa_onnx as so
import soundfile as sf

from modeles import modele, transcripteur

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("texte")
p.add_argument("sortie")
p.add_argument("--voix", type=int, default=0, choices=range(10))
p.add_argument("--vitesse", type=float, default=1.05)
o = p.parse_args()

d = modele("tts-models", "sherpa-onnx-supertonic-3-tts-int8-2026-05-11")
tts = so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(
    supertonic=so.OfflineTtsSupertonicModelConfig(
        duration_predictor=d + "duration_predictor.int8.onnx", text_encoder=d + "text_encoder.int8.onnx",
        vector_estimator=d + "vector_estimator.int8.onnx", vocoder=d + "vocoder.int8.onnx",
        tts_json=d + "tts.json", unicode_indexer=d + "unicode_indexer.bin", voice_style=d + "voice.bin"),
    num_threads=4)))
g = so.GenerationConfig()
g.sid, g.speed, g.num_steps = o.voix, o.vitesse, 16
g.extra["lang"] = "fr"

transcrire = transcripteur()
lettres = lambda t: re.sub(r"\W", "", t.lower())
prises = []
for _ in range(4):
    a = tts.generate(o.texte, g)
    x = np.array(a.samples, dtype=np.float32)
    entendu = transcrire(np.pad(x, a.sample_rate // 3), a.sample_rate)
    prises.append((difflib.SequenceMatcher(None, lettres(o.texte), lettres(entendu)).ratio(), entendu, x))
    if prises[-1][0] > .96:
        break
note, entendu, x = max(prises, key=lambda q: q[0])
sf.write(o.sortie, x, a.sample_rate)
print(f"{o.sortie} : {len(x) / a.sample_rate:.1f}s, compris à {note:.0%} : {entendu}")
