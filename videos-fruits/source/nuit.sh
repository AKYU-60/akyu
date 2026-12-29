#!/bin/bash
# Enchaine les 3 films ; s'arrete proprement avant la limite de 2 h, a relancer pour continuer
cd "$(dirname "$0")"; B=../bl/bin/python
for n in 1 2 3; do
  [ -f partie-$n.mp4 ] && continue
  MAXI=$((6300-SECONDS)) $B film.py -- p$n 576 1024 14 0-99999:2 >/dev/null 2>nuit$n.log
  if tail -1 journal.txt | grep -q "FILM FINI"; then $B monter.py -- p$n 576 partie-$n.mp4 >/dev/null 2>>nuit$n.log; else break; fi
done
tail -2 journal.txt; ls p?/img576 | wc -l; ls partie-*.mp4
