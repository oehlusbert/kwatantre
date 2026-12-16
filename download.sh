#!/bin/sh
# Fetches every source from its owner. About 400 MB. Nothing here is redistributed in this repository.
set -e
mkdir -p data/paper data/leipzig data/cmu data/tatoeba data/phoible data/nel data/wold data/ud data/ring data/clip data/key out
get(){ [ -s "$1" ] || curl -sSfL -o "$1" "$2"; }
G=https://raw.githubusercontent.com
get data/paper/InfoRateData.csv $G/keruiduo/SupplMatInfoRate/master/InfoRateData.csv
get data/cmu/cmudict.dict $G/cmusphinx/cmudict/master/cmudict.dict
get data/leipzig/n.tgz https://downloads.wortschatz-leipzig.de/corpora/eng_news_2020_300K.tar.gz
tar -xzf data/leipzig/n.tgz -C data/leipzig
[ -s data/tatoeba/e.tsv ] || { get data/tatoeba/e.tsv.bz2 https://downloads.tatoeba.org/exports/per_language/eng/eng_sentences.tsv.bz2; bunzip2 -kf data/tatoeba/e.tsv.bz2; }
get data/phoible/p.csv $G/phoible/dev/v2.0/data/phoible.csv
for f in forms languages parameters; do get data/nel/$f.csv $G/lexibank/northeuralex/master/cldf/$f.csv; get data/wold/$f.csv $G/lexibank/wold/master/cldf/$f.csv; done
U=$G/UniversalDependencies
for x in en:English-GUM:en_gum es:Spanish-AnCora:es_ancora fr:French-GSD:fr_gsd it:Italian-ISDT:it_isdt pt:Portuguese-GSD:pt_gsd de:German-GSD:de_gsd ru:Russian-GSD:ru_gsd hi:Hindi-HDTB:hi_hdtb ar:Arabic-PADT:ar_padt tr:Turkish-BOUN:tr_boun fi:Finnish-TDT:fi_tdt eu:Basque-BDT:eu_bdt zh:Chinese-GSD:zh_gsd ja:Japanese-GSD:ja_gsd id:Indonesian-GSD:id_gsd; do
  IFS=: read c n f <<X
$x
X
  get data/ud/$c.conllu $U/UD_$n/master/$f-ud-train.conllu; done
echo "done. Compare with: shasum -a 256 -c data.sha256 (Tatoeba changes daily, so a different file there is normal)"
