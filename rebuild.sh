#!/bin/sh
# Rebuilds the language and its measurements from raw text. Run ./download.sh first. Needs Python 3.12, Node 20 or later.
set -e
PY=${PY:-python3}
$PY src/parse.py; $PY src/parse_tat.py          # tag the two corpora (minutes)
$PY src/build.py                                # word lengths, grammar, held-out score
$PY src/world.py                                # core roots from 21 languages
cp data/lex_world.pkl data/lex_final.pkl; $PY src/trans.py >/dev/null    # lists the example words to leave alone if possible
$PY src/safe.py; cp data/lex_safe.pkl data/lex_final.pkl; cp world_safe.json world.json   # keep dangerous pairs apart
$PY src/finalize.py
$PY src/trans.py; $PY src/ablate.py; $PY src/exps.py; $PY src/webdata.py
$PY src/ringtest.py; node src/webtest.js
