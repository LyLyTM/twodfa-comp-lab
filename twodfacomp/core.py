"""Exact small-scale census of two-way deterministic finite automata (2DFA)
and the state complexity of complementing them.

Model used by this lab (defined here, inspired only by the abstract of
arXiv:2612.39593 -- the paper's proof and constructions are NOT reproduced):

- Tape is ``|> w <|``: a left endmarker, the input word over an alphabet of
  ``k`` symbols, and a right endmarker.  Symbols are coded ``0`` (left
  marker), ``1..k`` (alphabet), ``k+1`` (right marker).
- The machine has ``n`` states ``0..n-1``; state ``n-1`` is the unique final
  state (several final states can always be merged, because entering any of
  them accepts immediately, so one final state is without loss of generality
  except for the empty language, handled separately).  The start state is 0,
  head on the left endmarker.
- A transition maps ``(state, symbol)`` to ``(next_state, move)`` with
  ``move`` in ``{-1, +1}``.  Entering the final state anywhere on the tape
  accepts.  Moving off either endmarker halts and rejects.  Otherwise the
  machine may loop forever; a non-accepting input is therefore either
  rejected (halting) or looped on.

Exact language identity is decided through *segment profiles* (crossing
behaviour): the profile of a tape segment records, for every entry
(side, state), the outcome -- accept / reject / loop / exit on a side in a
state.  Profiles compose, the profiles of all words form a finite monoid
reached by BFS, and minimising the resulting DFA (whose output is the
three-valued outcome accept/reject/loop, or its two-valued projection
accept/non-accept) gives a canonical signature of the language.  Complement
realisability with ``m`` states is then exact set membership of the flipped
signature in the census of ``m``-state signatures; a *halting* complement
additionally needs the flipped three-valued signature (accept where the
original does not, reject where it does, loop nowhere) to occur among
halting machines.
"""

from functools import lru_cache
from itertools import product
import random

ACCEPT, REJECT, LOOP = 0, 1, 2


# --------------------------------------------------------------------------
# Direct simulation (ground truth for tests)
# --------------------------------------------------------------------------

def simulate(trans, n, k, word):
    """Run machine ``trans`` on ``word`` (tuple of symbols in 1..k).

    Returns ACCEPT, REJECT or LOOP (loop detected by a repeated
    configuration, which is exact for a deterministic machine).
    """
    tape = (0,) + tuple(word) + (k + 1,)
    pos, q = 0, 0
    seen = set()
    while True:
        if q == n - 1:
            return ACCEPT
        if (pos, q) in seen:
            return LOOP
        seen.add((pos, q))
        q, mv = trans[q][tape[pos]]
        if q == n - 1:
            return ACCEPT
        pos += mv
        if pos < 0 or pos >= len(tape):
            return REJECT


# --------------------------------------------------------------------------
# Segment profiles
# --------------------------------------------------------------------------

def cell_profile(trans, n, s, left_marker=False, right_marker=False):
    """Profile of a single cell holding symbol ``s``.

    Entry index ``q`` (from the left) or ``n + q`` (from the right);
    outcome codes: 0 accept, 1 reject, 2 loop, ``3 + q`` exit left in
    state ``q``, ``3 + n + q`` exit right in state ``q``.
    """
    out = []
    for _side in (0, 1):
        for q in range(n):
            if q == n - 1:
                out.append(ACCEPT)
                continue
            q2, mv = trans[q][s]
            if q2 == n - 1:
                out.append(ACCEPT)
            elif mv == -1:
                out.append(REJECT if left_marker else 3 + q2)
            else:
                out.append(REJECT if right_marker else 3 + n + q2)
    return tuple(out)


@lru_cache(maxsize=None)
def compose(P, Q, n):
    """Profile of segment ``P`` immediately left of segment ``Q``."""
    res = []
    for e in range(2 * n):
        cur = ("P", e) if e < n else ("Q", e)
        seen = set()
        while True:
            if cur in seen:
                res.append(LOOP)
                break
            seen.add(cur)
            seg, entry = cur
            o = (P if seg == "P" else Q)[entry]
            if o < 3:
                res.append(o)
                break
            x = o - 3
            if seg == "P":
                if x < n:  # exits left of the whole segment
                    res.append(o)
                    break
                cur = ("Q", x - n)  # enters Q from the left
            else:
                if x >= n:  # exits right of the whole segment
                    res.append(o)
                    break
                cur = ("P", n + x)  # enters P from the right
    return tuple(res)


def identity_profile(n):
    return tuple([3 + n + q for q in range(n)] + [3 + q for q in range(n)])


def word_profile(trans, n, k, word):
    P = identity_profile(n)
    for s in word:
        P = compose(P, cell_profile(trans, n, s), n)
    return P


def outcome_of_profile(trans, n, k, P):
    """Three-valued outcome on a word whose segment profile is ``P``."""
    left = cell_profile(trans, n, 0, left_marker=True)
    right = cell_profile(trans, n, k + 1, right_marker=True)
    return compose(compose(left, P, n), right, n)[0]


def profile_monoid(trans, n, k):
    """All word profiles reachable by BFS, with transitions by symbol.

    Returns ``(profiles, rows, bits)``: profile list in BFS order, DFA rows
    over the ``k`` alphabet symbols, and the three-valued outcome bit of
    each profile.
    """
    cells = [cell_profile(trans, n, s) for s in range(1, k + 1)]
    start = identity_profile(n)
    ids = {start: 0}
    order = [start]
    rows, bits = [], []
    i = 0
    while i < len(order):
        P = order[i]
        bits.append(outcome_of_profile(trans, n, k, P))
        row = []
        for c in cells:
            R = compose(P, c, n)
            if R not in ids:
                ids[R] = len(order)
                order.append(R)
            row.append(ids[R])
        rows.append(tuple(row))
        i += 1
    return order, rows, bits


# --------------------------------------------------------------------------
# Canonical signatures
# --------------------------------------------------------------------------

def _minimise_canonical(bits, rows, k):
    """Minimise a complete DFA with output ``bits`` and rename states by BFS
    from the start state (state 0), giving a canonical signature tuple of
    ``(bit, row)`` pairs."""
    m = len(bits)
    part = list(bits)
    while True:
        mp, new = {}, []
        for i in range(m):
            key = (bits[i], tuple(part[rows[i][j]] for j in range(k)))
            if key not in mp:
                mp[key] = len(mp)
            new.append(mp[key])
        if len(set(new)) == len(set(part)):
            part = new
            break
        part = new
    blocks = {}
    for i in range(m):
        blocks.setdefault(part[i], []).append(i)
    rename = {part[0]: 0}
    queue = [part[0]]
    canon = []
    while queue:
        b = queue.pop(0)
        rep = blocks[b][0]
        row = []
        for j in range(k):
            tb = part[rows[rep][j]]
            if tb not in rename:
                rename[tb] = len(rename)
                queue.append(tb)
            row.append(rename[tb])
        canon.append((bits[rep], tuple(row)))
    return tuple(canon)


def signature3(trans, n, k):
    """Canonical three-valued signature (accept/reject/loop per word)."""
    _profiles, rows, bits = profile_monoid(trans, n, k)
    return _minimise_canonical(bits, rows, k)


def project2(sig):
    """Project a three-valued signature to accept/non-accept (the language)."""
    k = len(sig[0][1])
    bits = [0 if sig[i][0] == ACCEPT else 1 for i in range(len(sig))]
    rows = [sig[i][1] for i in range(len(sig))]
    return _minimise_canonical(bits, rows, k)


def signature2(trans, n, k):
    return project2(signature3(trans, n, k))


def complement_signature(sig2):
    """Signature of the complement language: accept exactly where ``sig2``
    does not.  The same flipped signature is the target both for a looping
    complement (two-valued) and for a halting complement, where it must
    occur as a three-valued signature with bits in {accept, reject} only
    (bit 0 = accept, bit 1 = reject, never loop)."""
    k = len(sig2[0][1])
    bits = [1 - sig2[i][0] for i in range(len(sig2))]
    rows = [sig2[i][1] for i in range(len(sig2))]
    return _minimise_canonical(bits, rows, k)


def is_halting_signature(sig3):
    return all(b != LOOP for b, _row in sig3)


# --------------------------------------------------------------------------
# Census of machines
# --------------------------------------------------------------------------

def machines(n, k):
    """All machines with ``n`` states (final state ``n-1``) over ``k``
    alphabet symbols.  Transitions out of the final state are irrelevant
    and fixed.  Count: ``((2n)^(k+2))^(n-1)``."""
    opts = [(q2, mv) for q2 in range(n) for mv in (-1, 1)]
    rows = list(product(opts, repeat=k + 2))
    final_row = tuple([(n - 1, 1)] * (k + 2))
    for combo in product(rows, repeat=n - 1):
        yield list(combo) + [final_row]


def machine_count(n, k):
    return ((2 * n) ** (k + 2)) ** (n - 1)


def census(n, k):
    """Full census: signature sets and looping/profile statistics."""
    sig3_set, sig2_set, halting_set = set(), set(), set()
    loop_some = 0
    prof_hist = {}
    lang_of_sig3 = {}
    for trans in machines(n, k):
        profiles, rows, bits = profile_monoid(trans, n, k)
        s3 = _minimise_canonical(bits, rows, k)
        if s3 not in lang_of_sig3:
            lang_of_sig3[s3] = project2(s3)
        sig3_set.add(s3)
        sig2_set.add(lang_of_sig3[s3])
        if is_halting_signature(s3):
            halting_set.add(s3)
        else:
            loop_some += 1
        prof_hist[len(profiles)] = prof_hist.get(len(profiles), 0) + 1
    return {
        "n": n, "k": k,
        "machines": machine_count(n, k),
        "sig3": sig3_set, "sig2": sig2_set, "halting": halting_set,
        "loop_some_machines": loop_some,
        "prof_hist": prof_hist,
    }


def complement_costs(cens, cens_by_m):
    """For every language in census ``cens``, the smallest ``m`` in
    ``cens_by_m`` realising its complement (looping allowed / halting).
    Returns ``(looping_hist, halting_hist)`` mapping cost (or None) to the
    number of languages."""
    looping, halting = {}, {}
    ms = sorted(cens_by_m)
    for sig2 in cens["sig2"]:
        target = complement_signature(sig2)
        cost_l = next((m for m in ms if target in cens_by_m[m]["sig2"]), None)
        cost_h = next((m for m in ms if target in cens_by_m[m]["halting"]), None)
        looping[cost_l] = looping.get(cost_l, 0) + 1
        halting[cost_h] = halting.get(cost_h, 0) + 1
    return looping, halting


# --------------------------------------------------------------------------
# Permutation profiles and groups
# --------------------------------------------------------------------------

def left_to_right_permutation(P, n):
    """If profile ``P`` sends every non-final left entry out on the right
    in a non-final state bijectively, return that permutation of the
    ``n - 1`` non-final states; else None.  (Entry in the final state
    accepts immediately, so permutations live on non-final states.)"""
    img = []
    for q in range(n - 1):
        o = P[q]
        if o < 3 + n or o - 3 - n >= n - 1:
            return None
        img.append(o - 3 - n)
    if sorted(img) != list(range(n - 1)):
        return None
    return tuple(img)


def right_to_left_permutation(P, n):
    img = []
    for q in range(n - 1):
        o = P[n + q]
        if o < 3 or o - 3 >= n - 1:
            return None
        img.append(o - 3)
    if sorted(img) != list(range(n - 1)):
        return None
    return tuple(img)


def compose_perm(a, b):
    """Permutation composition: apply ``a`` then ``b``."""
    return tuple(b[a[i]] for i in range(len(a)))


def group_closure(gens, n):
    """Subgroup of S_n generated by ``gens`` (set of permutation tuples)."""
    ident = tuple(range(n))
    group = {ident}
    frontier = [ident]
    gens = list(gens)
    while frontier:
        g = frontier.pop()
        for h in gens:
            for cand in (compose_perm(g, h), compose_perm(h, g)):
                if cand not in group:
                    group.add(cand)
                    frontier.append(cand)
    return group


def machine_permutation_group(trans, n, k):
    """Permutations induced by word profiles of this machine (both
    directions) and the group they generate."""
    profiles, _rows, _bits = profile_monoid(trans, n, k)
    perms = set()
    for P in profiles:
        for fn in (left_to_right_permutation, right_to_left_permutation):
            p = fn(P, n)
            if p is not None:
                perms.add(p)
    return perms, group_closure(perms, n - 1)


def all_permutations(n):
    return list(product(range(n), repeat=n)) if False else \
        [p for p in product(range(n), repeat=n) if len(set(p)) == n]


def subgroups_of_s5():
    """All subgroups of S_5 by closure expansion from the trivial group."""
    perms = all_permutations(5)
    ident = tuple(range(5))
    start = frozenset([ident])
    gens_of = {start: ()}
    frontier = [start]
    while frontier:
        H = frontier.pop()
        for g in perms:
            if g in H:
                continue
            gens = gens_of[H] + (g,)
            G = frozenset(group_closure(gens, 5))
            if G not in gens_of:
                gens_of[G] = gens
                frontier.append(G)
    return set(gens_of)


def is_transitive(H, n=5):
    orbit = {0}
    frontier = [0]
    while frontier:
        x = frontier.pop()
        for g in H:
            if g[x] not in orbit:
                orbit.add(g[x])
                frontier.append(g[x])
    return len(orbit) == n


def conjugate(H, g):
    ginv = [0] * len(g)
    for i, v in enumerate(g):
        ginv[v] = i
    ginv = tuple(ginv)
    return frozenset(compose_perm(compose_perm(ginv, h), g) for h in H)


# --------------------------------------------------------------------------
# Heuristic synthesis of complements beyond census range
# --------------------------------------------------------------------------

def _sig2_bits_on_words(sig2, k, max_len):
    """Accept bits of a two-valued signature on all words up to ``max_len``,
    in a fixed order (BFS over the signature DFA)."""
    bits = []
    frontier = [0]
    for _length in range(max_len + 1):
        nxt = []
        for state in frontier:
            bits.append(sig2[state][0])
            nxt.extend(sig2[state][1][j] for j in range(k))
        frontier = nxt
    return bits


def synthesise_complement(sig2, m, k, seed=0, restarts=40, steps=400,
                          max_len=7, halting=False):
    """Random-restart local search for an ``m``-state machine accepting the
    complement of ``sig2``.  Success is verified exactly by signature
    equality; failure proves nothing.  Returns the machine or None."""
    target = complement_signature(sig2)
    target_bits = _sig2_bits_on_words(target, k, max_len)
    rng = random.Random(seed)
    opts = [(q2, mv) for q2 in range(m) for mv in (-1, 1)]
    final_row = tuple([(m - 1, 1)] * (k + 2))

    def score(trans):
        if halting:
            cand_bits = _sig2_bits_on_words(signature3(trans, m, k), k, max_len)
        else:
            cand_bits = _sig2_bits_on_words(signature2(trans, m, k), k, max_len)
        return sum(a != b for a, b in zip(cand_bits, target_bits))

    def exact(trans):
        if halting:
            return signature3(trans, m, k) == target
        return signature2(trans, m, k) == target

    for _restart in range(restarts):
        trans = [tuple(rng.choice(opts) for _ in range(k + 2))
                 for _ in range(m - 1)] + [final_row]
        cur = score(trans)
        for _step in range(steps):
            if cur == 0 and exact(trans):
                return trans
            q = rng.randrange(m - 1)
            s = rng.randrange(k + 2)
            old = trans[q]
            row = list(old)
            row[s] = rng.choice(opts)
            trans[q] = tuple(row)
            new = score(trans)
            if new <= cur:
                cur = new
            else:
                trans[q] = old
        if cur == 0 and exact(trans):
            return trans
    return None


def crossing_counts(trans, n, k, word):
    """Number of head crossings of each tape boundary during the run
    (boundaries indexed 0..len(word)+1, boundary i is left of cell i).
    Returns None if the machine loops (crossings unbounded)."""
    tape = (0,) + tuple(word) + (k + 1,)
    pos, q = 0, 0
    seen = set()
    counts = [0] * (len(tape) + 1)
    while True:
        if q == n - 1:
            return counts
        if (pos, q) in seen:
            return None
        seen.add((pos, q))
        q, mv = trans[q][tape[pos]]
        if q == n - 1:
            return counts
        counts[pos + (1 if mv == 1 else 0)] += 1
        pos += mv
        if pos < 0 or pos >= len(tape):
            return counts
