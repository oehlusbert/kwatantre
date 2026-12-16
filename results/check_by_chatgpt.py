"""Token-weighted syllable bigram entropy with a fresh context per word."""
from collections import Counter
from math import fsum, log2
from pathlib import Path

HERE = Path(__file__).resolve().parent


def measure(language, separator):
    pairs = Counter()
    contexts = Counter()
    inventory = set()
    seen = set()
    duplicates = violations = 0
    with (HERE / f"{language}-coded-counts.tsv").open(encoding="utf-8") as source:
        for line in source:
            word, count = line.rstrip("\r\n").split("\t")
            weight = int(count)
            syllables = word.split(separator)
            if weight <= 0 or not all(syllables):
                raise ValueError(line)
            if language == "kwatantre":
                duplicates += word in seen
                seen.add(word)
                violations += any(
                    s.startswith(("sh", "ch", "j")) != (i < len(syllables) - 1)
                    for i, s in enumerate(syllables)
                )
            previous = None
            for s in syllables:
                inventory.add(s)
                pairs[previous, s] += weight
                contexts[previous] += weight
                previous = s
    total = sum(contexts.values())
    entropy = fsum(n * log2(contexts[p] / n) for (p, s), n in pairs.items()) / total
    return total, entropy, len(inventory), duplicates, violations


def main():
    kwatantre, hs, size, duplicates, violations = measure("kwatantre", ".")
    english, he, *_ = measure("english", "|")
    # The first non-hush syllable forces a boundary. Repeat on the suffix.
    verdict = "yes" if duplicates == violations == 0 else "failed boundary or uniqueness check"
    report = f"""ML H(syllable | previous syllable), bits per syllable
Null context at word start, no end marker, weighted by token count
Kwatantre: {hs:.10f} bits, {kwatantre:,} syllables
English: {he:.10f} bits, {english:,} syllables
Kwatantre / English syllable ratio: {kwatantre / english:.10f}
Distinct Kwatantre syllables: {size}
Kwatantre words violating the hush rule: {violations}
Duplicate Kwatantre lines by word: {duplicates}
Uniquely decodable from syllables: {verdict}
"""
    (HERE / "check.txt").write_text(report, encoding="utf-8")


if __name__ == "__main__":
    main()
