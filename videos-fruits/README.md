# Vidéos fruits (Blender)

Trois histoires verticales 1080×1920, 24 images/s : `p1` (le bébé), `p2` (le mariage), `p3` (l'avocat pauvre).

    blender --background --factory-startup --python film.py -- p1 1080 1920 48 0-1304:2     # images (reprend où il s'est arrêté)
    blender --background --factory-startup --python monter.py -- p1 1080 partie-1.mp4       # montage, titres et son

Sous Windows, `RENDU-NUIT.bat` fait les trois vidéos à la suite. Avant le montage, décompresser `pN/ov.zip` dans `pN/ov/`. `source/` contient la mise en scène (three.js), les voix et les bruitages.

Voix et bruitages générés par IA avec ElevenLabs : le signaler à la publication et vérifier la licence du compte avant de monétiser.
