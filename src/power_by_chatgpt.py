"""Run with python3 power.py > power.txt. Standard library only."""
import csv
import math
import random
from collections import defaultdict
from pathlib import Path
from statistics import mean

BLOCKS, PASSAGES = 4, 15
SEED, REPS = 20191216, 100000
ALPHA, TARGET = .05, .90


def read():
    groups = defaultdict(lambda: defaultdict(list))
    seen = set()
    with Path(__file__).with_name('InfoRateData.csv').open(encoding='utf-8-sig') as f:
        for row in csv.DictReader(f, delimiter='\t'):
            lang, speaker, passage = (row[k] for k in ('Language', 'Speaker', 'Text'))
            key = lang, speaker, passage
            if key in seen:
                raise ValueError(key)
            seen.add(key)
            rate = float(row['NS']) / float(row['Duration'])
            if not (0 < rate < math.inf):
                raise ValueError(row)
            groups[lang][speaker].append(rate)
    counts = [len(v) for g in groups.values() for v in g.values()]
    print(f'{len(groups)} languages, {len(counts)} speakers, {sum(counts)} readings, '
          f'{min(counts)} to {max(counts)} per speaker.')
    return groups


def components(groups, transform):
    # Fixed language intercepts. For m readings per speaker (unequal m),
    # E[between SS] = (S-L)*within variance + weight*speaker variance.
    within = between = weight = 0.
    dw = db = 0
    for group in groups.values():
        samples = [[transform(x) for x in v] for v in group.values()]
        total = sum(map(len, samples))
        center = sum(map(sum, samples)) / total
        db += len(samples) - 1
        dw += total - len(samples)
        weight += total - sum(len(v)**2 for v in samples) / total
        for v in samples:
            avg = mean(v)
            within += sum((x-avg)**2 for x in v)
            between += len(v)*(avg-center)**2
    w = within/dw
    return (between-db*w)/weight, w


def critical(df):
    # With t = sqrt(df)*tan(theta), t density becomes proportional
    # to cos(theta)^(df-1). Integrate by reduction for odd df.
    assert df % 2 == 1
    def integral(theta):
        s, c = math.sin(theta), math.cos(theta)
        value, term = theta, s*c
        for k in range(2, df, 2):
            value = (term + (k-1)*value)/k
            term *= c*c
        return value
    lo, hi = 0., math.pi/2
    goal = (1-ALPHA)*integral(hi)
    for _ in range(50):
        mid = (lo+hi)/2
        if integral(mid) < goal:
            lo = mid
        else:
            hi = mid
    return math.sqrt(df)*math.tan(hi)


def simulate(n, b, w, cases):
    # Balanced regression on speaker means. Simulate its sufficient
    # statistics. Residual SS / variance is independent chi-square.
    # Integrate over the normal coefficient conditional on each SS.
    df = 2*n-BLOCKS-1
    rng = random.Random(SEED+n)
    t = critical(df)
    widths = [t*math.sqrt(rng.gammavariate(df/2, 2)/df) for _ in range(REPS)]
    for scale, ratio, joint in cases:
        se = math.sqrt(2*(scale**2*b+w/PASSAGES)/n)
        left = math.log(ratio)/se
        right = math.log(1.5/ratio)/se
        # Desired CI above 1. For 1.2 also require CI below 1.5.
        # For 1.5 vs 1, reversing truth and null is symmetric.
        total = squares = 0.
        for h in widths:
            p = .5*math.erfc((h-left)/math.sqrt(2))
            if joint:
                p = max(0., p-.5*math.erfc((right-h)/math.sqrt(2)))
            total += p
            squares += p*p
        power = total/REPS
        yield (scale, ratio, joint), (power, math.sqrt(max(0., squares/REPS-power**2)/(REPS-1)))


def main():
    groups = read()
    print('NS/Duration. Pooled unbalanced ANOVA within languages. Within includes passage variation.')
    for label, func in [('syllables/s', float), ('natural log rate', math.log)]:
        b, w = components(groups, func)
        print(f'{label}: between variance {b:.8f} (SD {math.sqrt(b):.6f}), '
              f'within variance {w:.8f} (SD {math.sqrt(w):.6f})')
    print(f'Independent Gaussian log speaker and reading errors, {PASSAGES} readings per speaker.')
    print(f'{BLOCKS} equal L1 blocks, common effect, two-sided alpha {ALPHA}, target {TARGET}.')
    print(f'Conditional Monte Carlo, {REPS} draws per n, seed {SEED}+n. Only between SD scaled.')
    print('1.5: CI above 1 (same power for 1 vs 1.5). 1.2: above 1 alone or inside (1, 1.5).')
    print('First balanced n per arm. Previous column gives power at n minus four.')
    print('SD multiplier   true ratio    criterion    n     power      MCSE     previous')
    pending = {(s,r,j): None for s in (1,1.5,2) for r,j in ((1.5,False),(1.2,False),(1.2,True))}
    results = {}
    n = BLOCKS
    while pending:
        for key, (p, err) in simulate(n, b, w, list(pending)):
            if p >= TARGET:
                results[key] = (n,p,err,pending.pop(key))
            else:
                pending[key] = p
        n += BLOCKS
    for s,r,j in sorted(results, key=lambda x:(x[0],-x[1],x[2])):
        criterion = "inside" if j else "above"
        n,p,err,prev = results[s,r,j]
        previous = 'NA' if prev is None else f'{prev:.5f}'
        print(f'{s:8.1f} {r:15.1f} {criterion:12} {n:5d} {p:10.5f} {err:9.6f} {previous:>11}')
    print('Complete speakers only. No allowance for dropout, systematic item effects or SD uncertainty.')


if __name__ == '__main__':
    main()
