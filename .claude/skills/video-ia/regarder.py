"""Regarde et écoute une vidéo : regarder.py video.mp4 [planche.jpg]"""
import re, subprocess, sys

import numpy as np
import sherpa_onnx as so

from modeles import modele, transcripteur

SR = 16000


def coupes(audio, maxi=25):
    """Découpe en morceaux de 25 s au plus (Whisper s'arrête à 30), à l'instant le plus calme."""
    debut, pas = 0, SR // 5
    while len(audio) - debut > maxi * SR:
        zone = audio[debut + (maxi - 8) * SR:debut + maxi * SR]
        calme = int(np.argmin((zone.reshape(-1, pas) ** 2).mean(1)))
        fin = debut + (maxi - 8) * SR + calme * pas + pas // 2
        yield debut, fin
        debut = fin
    yield debut, len(audio)


def main(video, planche="planche.jpg"):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video, "-vf", "fps=2,scale=160:-1,tile=12x10",
                    "-frames:v", "1", planche], check=True)  # shortcut: planche limitée à 60 s, baisser fps au-delà
    audio = np.frombuffer(subprocess.run(
        ["ffmpeg", "-v", "error", "-i", video, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
        capture_output=True, check=True).stdout, np.float32)

    transcrire = transcripteur()
    d = modele("audio-tagging-models", "sherpa-onnx-ced-base-audio-tagging-2024-04-19")
    sons = so.AudioTagging(so.AudioTaggingConfig(
        model=so.AudioTaggingModelConfig(ced=d + "model.int8.onnx", num_threads=4),
        labels=d + "class_labels_indices.csv", top_k=4))

    print("PAROLES")
    for a, b in coupes(audio):
        print(f"  {a / SR:.1f}-{b / SR:.1f}s  {transcrire(audio[a:b], SR)}")
    print("SONS")
    for i in range(0, len(audio) - SR // 2, 2 * SR):
        x = audio[i:i + 2 * SR]
        s = sons.create_stream()
        s.accept_waveform(SR, x)
        db = 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
        print(f"  {i // SR:4d}s {db:6.1f} dB  " + ", ".join(f"{e.name} {e.prob:.2f}" for e in sons.compute(s)))
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", video, "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    print("VOLUME ", *re.findall(r"(?:I|LRA|Peak): +\S+ \S+", log[log.rfind("Summary"):]), sep="  ")
    print("PLANCHE", planche)


if __name__ == "__main__":
    # auto-test : le découpage couvre tout l'audio, sans trou, en morceaux de 25 s au plus
    c = list(coupes(np.random.rand(70 * SR)))
    assert c[0][0] == 0 and c[-1][1] == 70 * SR and all(x[1] == y[0] for x, y in zip(c, c[1:]))
    assert all(b - a <= 25 * SR for a, b in c)
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(*sys.argv[1:3])
