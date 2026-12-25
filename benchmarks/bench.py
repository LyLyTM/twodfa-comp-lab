"""Benchmark tables for twodfa-comp-lab (deterministic, stdlib only).

Run: python3 -m benchmarks.bench
The n=3, k=2 census (1,679,616 machines) dominates the runtime.
"""

import itertools
import random
import time
from collections import Counter

from twodfacomp.core import (
    census, complement_costs, complement_signature, signature2, signature3,
    is_halting_signature, profile_monoid, machine_permutation_group,
    subgroups_of_s5, is_transitive, conjugate, all_permutations,
    synthesise_complement, crossing_counts, simulate, LOOP,
)


def random_machine(rng, n, k):
    opts = [(q2, mv) for q2 in range(n) for mv in (-1, 1)]
    return [tuple(rng.choice(opts) for _ in range(k + 2))
            for _ in range(n - 1)] + [tuple([(n - 1, 1)] * (k + 2))]


def fmt_hist(hist):
    return ", ".join(f"{c}: {hist[c]}" for c in sorted(hist, key=lambda x: (x is None, x)))


def main():
    t0 = time.time()
    print("== Table 1: census, small parameters ==")
    cens = {}
    for n, k in [(2, 1), (2, 2), (2, 3), (2, 4), (3, 1)]:
        c = census(n, k)
        cens[(n, k)] = c
        print(f"n={n} k={k}: machines={c['machines']} sig3={len(c['sig3'])} "
              f"languages={len(c['sig2'])} halting_sigs={len(c['halting'])} "
              f"loop_some={c['loop_some_machines']} "
              f"({c['loop_some_machines'] / c['machines']:.1%}) "
              f"profmax={max(c['prof_hist'])}")

    print("\n== Table 2: census n=3, k=2 (1,679,616 machines) ==")
    c32 = census(3, 2)
    cens[(3, 2)] = c32
    print(f"sig3={len(c32['sig3'])} languages={len(c32['sig2'])} "
          f"halting_sigs={len(c32['halting'])} "
          f"loop_some={c32['loop_some_machines']} "
          f"({c32['loop_some_machines'] / c32['machines']:.1%}) "
          f"profmax={max(c32['prof_hist'])}")

    print("\n== Table 3: exact complement costs (looping allowed) ==")
    for (n, k), ms in [((2, 1), [2]), ((2, 2), [2, 3]), ((2, 3), [2]),
                       ((2, 4), [2]), ((3, 1), [2, 3]), ((3, 2), [3])]:
        by_m = {m: cens[(m, k)] for m in ms}
        looping, _ = complement_costs(cens[(n, k)], by_m)
        print(f"n={n} k={k}: cost hist {{{fmt_hist(looping)}}} "
              f"(None = not realisable within searched m; bound 4n-3={4*n-3})")

    print("\n== Table 4: exact halting-complement costs ==")
    for (n, k), ms in [((2, 1), [2]), ((2, 2), [2, 3]), ((2, 3), [2]),
                       ((2, 4), [2]), ((3, 1), [2, 3]), ((3, 2), [3])]:
        by_m = {m: cens[(m, k)] for m in ms}
        _, halting = complement_costs(cens[(n, k)], by_m)
        print(f"n={n} k={k}: halting cost hist {{{fmt_hist(halting)}}}")

    print("\n== Table 5: alphabet growth at n=2 ==")
    for k in (1, 2, 3, 4):
        c = cens[(2, k)]
        looping, halting = complement_costs(c, {2: c})
        print(f"k={k}: languages={len(c['sig2'])} looping-comp@2="
              f"{looping.get(2, 0)}/{len(c['sig2'])} halting-comp@2="
              f"{halting.get(2, 0)}/{len(c['sig2'])} "
              f"halting_sigs={len(c['halting'])}/{len(c['sig3'])}")

    print("\n== Table 6: profile monoid sizes ==")
    for (n, k) in [(2, 2), (2, 4), (3, 1), (3, 2)]:
        hist = cens[(n, k)]["prof_hist"]
        total = sum(hist.values())
        mean = sum(s * v for s, v in hist.items()) / total
        print(f"census n={n} k={k}: mean={mean:.2f} max={max(hist)} "
              f"hist={dict(sorted(hist.items()))}")
    rng = random.Random(20261225)
    for n in (4, 5, 6, 8):
        sizes = []
        for _ in range(300):
            trans = random_machine(rng, n, 2)
            profiles, _rows, _bits = profile_monoid(trans, n, 2)
            sizes.append(len(profiles))
        print(f"random n={n} k=2 (300 machines): mean={sum(sizes)/len(sizes):.1f} "
              f"max={max(sizes)}")

    print("\n== Table 7: permutation profiles and groups generated ==")
    from twodfacomp.core import machines
    orders = Counter()
    max_perms = 0
    for trans in machines(3, 1):
        perms, group = machine_permutation_group(trans, 3, 1)
        orders[len(group)] += 1
        max_perms = max(max_perms, len(perms))
    print(f"census n=3 k=1: group-order hist={dict(sorted(orders.items()))} "
          f"max distinct word permutations={max_perms}")
    for n in (4, 5, 6):
        best = 0
        hist = Counter()
        for _ in range(400):
            trans = random_machine(rng, n, 2)
            _perms, group = machine_permutation_group(trans, n, 2)
            hist[len(group)] += 1
            best = max(best, len(group))
        import math
        print(f"random n={n} k=2 (400 machines): max group order={best} "
              f"(S_{n-1} order={math.factorial(n-1)}), "
              f"full-symmetric count={hist[math.factorial(n-1)]}")

    print("\n== Table 8: subgroups of S5 (exhaustive) ==")
    subs = subgroups_of_s5()
    order_hist = Counter(len(H) for H in subs)
    transitive = sum(1 for H in subs if is_transitive(H))
    perms5 = all_permutations(5)
    normal = sorted(len(H) for H in subs
                    if all(conjugate(H, g) == H for g in perms5))
    classes = set()
    for H in subs:
        classes.add(min(tuple(sorted(conjugate(H, g))) for g in perms5))
    maximal = sum(1 for H in subs if len(H) < 120 and not any(
        H < G and len(G) < 120 for G in subs))
    print(f"subgroups={len(subs)} order_hist={dict(sorted(order_hist.items()))}")
    print(f"transitive={transitive} normal_orders={normal} "
          f"conjugacy_classes={len(classes)} maximal_proper={maximal}")

    print("\n== Table 9: heuristic synthesis beyond census range ==")
    # The one n=3,k=1 language whose complement needs m>3.
    hard31 = [s for s in cens[(3, 1)]["sig2"]
              if complement_signature(s) not in cens[(3, 1)]["sig2"]]
    print(f"n=3 k=1 hard languages: {len(hard31)}")
    for sig2 in hard31:
        for m in (4, 5, 6):
            found = synthesise_complement(sig2, m, 1, seed=17,
                                          restarts=25, steps=250)
            print(f"  complement synthesis m={m}: "
                  f"{'found+verified' if found else 'not found'}")
            if found:
                break
    # Deterministic sample of n=3,k=2 languages whose complement is not
    # 3-state realisable: evenly spaced in the sorted hard set.  (Random
    # machines almost never produce them: 1 in 400 draws in an earlier run,
    # although 440/924 languages are hard.)
    hard32 = sorted((s for s in c32["sig2"]
                     if complement_signature(s) not in c32["sig2"]), key=repr)
    sampled = [hard32[i * len(hard32) // 6] for i in range(6)]
    print(f"n=3 k=2 hard languages: {len(hard32)}/{len(c32['sig2'])}; "
          f"synthesising 6 evenly spaced")
    for i, sig2 in enumerate(sampled):
        result = "not found up to m=7"
        for m in (4, 5, 6, 7):
            found = synthesise_complement(sig2, m, 2, seed=100 + i,
                                          restarts=20, steps=250)
            if found:
                result = f"found+verified at m={m}"
                break
        print(f"  hard[{i}]: {result}")
    # Halting complements at n=2,k=3 via synthesis with m=3, checking halting.
    c23 = cens[(2, 3)]
    hard_halt = [s for s in c23["sig2"]
                 if complement_signature(s) not in c23["halting"]]
    found_halt = 0
    for i, sig2 in enumerate(hard_halt[:8]):
        found = synthesise_complement(sig2, 3, 3, seed=200 + i,
                                      restarts=20, steps=250, halting=True)
        if found and is_halting_signature(signature3(found, 3, 3)):
            found_halt += 1
    print(f"n=2 k=3 halting-hard languages={len(hard_halt)}/{len(c23['sig2'])}; "
          f"synthesis m=3 halting-verified {found_halt}/8 sampled")

    print("\n== Table 10: crossing sequences and looping (random) ==")
    for n in (2, 3, 4, 5, 6):
        max_cross = 0
        loops = runs = 0
        for _ in range(100):
            trans = random_machine(rng, n, 2)
            for length in range(0, 8):
                for word in itertools.product((1, 2), repeat=length):
                    runs += 1
                    counts = crossing_counts(trans, n, 2, word)
                    if counts is None:
                        loops += 1
                    else:
                        max_cross = max(max_cross, max(counts))
        print(f"n={n}: runs={runs} loop_rate={loops/runs:.3f} "
              f"max_boundary_crossings={max_cross} (2n={2*n})")

    print(f"\ntotal benchmark time: {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
