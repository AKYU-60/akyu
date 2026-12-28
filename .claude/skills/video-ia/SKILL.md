---
name: video-ia
description: Regarder et écouter une vidéo (images, paroles, sons, volume) et créer des voix off françaises naturelles, gratuitement et sans clé API. À utiliser dès qu'il faut vérifier une vidéo ou générer une voix.
---

# Vidéo IA : regarder, écouter, faire parler

Installation (une fois par session ; les modèles, environ 1,5 Go, se téléchargent seuls dans `~/.cache/video-ia`) :

    python3 -m venv /tmp/video-ia && /tmp/video-ia/bin/pip install -r requirements.txt

`ffmpeg` doit être installé.

## Regarder et écouter

    /tmp/video-ia/bin/python regarder.py video.mp4 planche.jpg

Affiche les paroles, les sons reconnus et le volume, puis crée une planche de 2 images par seconde : l'ouvrir avec Read.
Limite : ne juge ni l'émotion d'une voix ni la beauté d'une musique ; demander à l'utilisateur.

## Créer une voix

    /tmp/video-ia/bin/python voix.py "C'était un kiwi !" sortie.wav --voix 0 --vitesse 1.05

Voix 0 à 4 : aiguës (féminines) ; 5 à 9 : graves (masculines).
Le script fait jusqu'à 4 prises et garde celle que la transcription comprend le mieux.

Licences : voix Supertonic 3 (modèle OpenRAIL-M), transcription Whisper (MIT). Signaler les voix comme générées par IA à la publication.
