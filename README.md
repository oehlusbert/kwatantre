# Kwatantre

**A language that asks how you know.**

![Three rings for the same sentence: seen, told twice, worked out by a machine](images/kwatantre-rings.png)

Kwatantre is a constructed language for people who live with capable machines. A statement can open with one vowel that says how the speaker knows it, whether a person or a machine found it out, and how sure they are. Every retelling adds a vowel. A question ends on an unfinished word that only the person asked may finish. In writing, a sentence is a ring.

The name is the question itself: *kwá tán tre*, how do you know. Say it kwa-tan-tre.

- **Paper:** [paper/kwatantre-paper.pdf](paper/kwatantre-paper.pdf) (preprint, not peer reviewed)
- **Try it:** <https://oehlusbert.github.io/kwatantre/>
- **Hear it:** [a short story](audio/kwatantre-clip.mp4), [a first lesson](audio/kwatantre-learn.mp4) (synthetic voice)
- **Dictionary:** [results/kwatantre-lexicon.tsv](results/kwatantre-lexicon.tsv), 46,593 roots

| English | Kwatantre |
|---|---|
| The bridge is closed, I saw it. | a chaka gun |
| The bridge is closed, I was told by someone who saw it. | e a chaka gun |
| How do you know? | kwá tán tre shë? |
| What is your name? | má yó ze shë? |
| I love you. | nwa bra tán |

## What is known, and what is not

| Measured | Not known |
|---|---|
| 8.02 bits per syllable on unseen text, next to Vietnamese (8.02), the densest of 17 languages in Coupé et al. 2019 | Whether anyone can speak or follow it at speed. Nobody has tried. The speed in the paper is a prediction |
| The same text in 21% fewer syllables than English | Whether people would keep the habit of naming their source |
| Software read 400 of 400 complete rings back from small, noisy pictures | Whether people can read or write the rings |
| In gossip simulated with AI models, the full source survived in 21 of 72 cases in casual English, 71 of 72 with Kwatantre's marks, and 72 of 72 in English when told to keep it. The habit does the work | Whether the same holds for people |

A signature in `proof/` shows which key signed some exact words. It does not show that a human said them. That code has not been independently audited.

## Check it yourself

```sh
python3 results/check_by_chatgpt.py && cat results/check.txt   # density over all text: 8.05 (the headline 8.02 is for unseen text)
cd proof && npm ci && npm test               # 40 checks of the signature format, 35 of them attacks or damage
node openssl_check.mjs                       # OpenSSL 3.5+ verifies a signature made in a Secure Enclave
```

Rebuild the whole language from raw text (about 400 MB of downloads, a few minutes, Python 3.12 and Node 20.19 or later):

```sh
python3.12 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
./download.sh && ./rebuild.sh
```

The dictionary is made automatically from news and everyday sentences. It contains mistakes, odd entries and some offensive words, because the texts do.

With the corpora listed in `data.sha256` this gives the published dictionary byte for byte. Tatoeba changes daily, so a newer download gives slightly different words.

## What is where

| Folder | |
|---|---|
| `src/` | the language: grammar, word lengths, roots from 21 languages, safe distances, ring reader, voice, figures |
| `results/` | dictionary, coded counts, every number in the paper |
| `gossip/` | the retelling test with every chain, including a first version that was unfair and is explained in the paper |
| `proof/` | signed sentences (ML-DSA-65) and a Mac tool that uses Touch ID |
| `site/` | the web page |

## Who made it

Maximilian Oehlinger set the goal and the direction. Claude (Anthropic) and ChatGPT (OpenAI) did the design, code, measurements and writing, and checked each other. The paper says who did what.

## Licence

Anyone may speak, teach, change and build on Kwatantre. The language, dictionary, paper, images and audio are under [CC BY 4.0](LICENSE-CC-BY-4.0.md). The code is under the [MIT licence](LICENSE). Sources and their licences are in [SOURCES.md](SOURCES.md).
