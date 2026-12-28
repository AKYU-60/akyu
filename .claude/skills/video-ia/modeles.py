import os, shutil, subprocess, tempfile
from pathlib import Path

import sherpa_onnx as so

CACHE = Path.home() / ".cache/video-ia"
URL = "https://github.com/k2-fsa/sherpa-onnx/releases/download/"


def modele(groupe, nom):
    dossier = CACHE / nom
    if not dossier.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        # extraction à part puis renommage : un téléchargement coupé ne laisse pas de modèle incomplet
        tmp = Path(tempfile.mkdtemp(dir=CACHE))
        try:
            subprocess.run(["curl", "-sfL", "-o", tmp / "m.tar.bz2", f"{URL}{groupe}/{nom}.tar.bz2"], check=True)
            shutil.unpack_archive(tmp / "m.tar.bz2", tmp, filter="data")
            os.rename(tmp / nom, dossier)
        finally:
            shutil.rmtree(tmp)
    return f"{dossier}/"


def transcripteur():
    d = modele("asr-models", "sherpa-onnx-whisper-turbo") + "turbo-"
    r = so.OfflineRecognizer.from_whisper(
        d + "encoder.int8.onnx", d + "decoder.int8.onnx", d + "tokens.txt", language="fr", num_threads=4)

    def transcrire(audio, sr):
        s = r.create_stream()
        s.accept_waveform(sr, audio)
        r.decode_stream(s)
        return s.result.text.strip()
    return transcrire
