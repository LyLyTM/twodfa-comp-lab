import itertools
import random
import unittest

from twodfacomp.core import (
    ACCEPT, REJECT, LOOP,
    simulate, cell_profile, compose, identity_profile, word_profile,
    outcome_of_profile, profile_monoid, signature3, signature2, project2,
    complement_signature, is_halting_signature, machines, machine_count,
    census, complement_costs, left_to_right_permutation,
    right_to_left_permutation, compose_perm, group_closure,
    machine_permutation_group, subgroups_of_s5, is_transitive, conjugate,
    synthesise_complement, crossing_counts,
)


def random_machine(rng, n, k):
    opts = [(q2, mv) for q2 in range(n) for mv in (-1, 1)]
    return [tuple(rng.choice(opts) for _ in range(k + 2))
            for _ in range(n - 1)] + [tuple([(n - 1, 1)] * (k + 2))]


class TestProfiles(unittest.TestCase):
    def test_profile_matches_simulation(self):
        rng = random.Random(42)
        for _ in range(120):
            n = rng.choice([2, 3, 4])
            k = rng.choice([1, 2])
            trans = random_machine(rng, n, k)
            for length in range(6):
                for word in itertools.product(range(1, k + 1), repeat=length):
                    P = word_profile(trans, n, k, word)
                    self.assertEqual(outcome_of_profile(trans, n, k, P),
                                     simulate(trans, n, k, word))

    def test_compose_associative_and_identity(self):
        rng = random.Random(7)
        for _ in range(200):
            n, k = 3, 2
            trans = random_machine(rng, n, k)
            cells = [cell_profile(trans, n, s) for s in range(1, k + 1)]
            a, b, c = (rng.choice(cells) for _ in range(3))
            self.assertEqual(compose(compose(a, b, n), c, n),
                             compose(a, compose(b, c, n), n))
            self.assertEqual(compose(identity_profile(n), a, n), a)
            self.assertEqual(compose(a, identity_profile(n), n), a)

    def test_empty_word(self):
        # Start on left marker; immediate move right then off right marker.
        trans = [((1, 1), (1, 1), (0, 1)), ((1, 1),) * 3]
        self.assertEqual(simulate(trans, 2, 1, ()), ACCEPT)
        trans = [((0, 1), (0, 1), (0, 1)), ((1, 1),) * 3]
        self.assertEqual(simulate(trans, 2, 1, ()), REJECT)
        trans = [((0, 1), (0, 1), (0, -1)), ((1, 1),) * 3]
        self.assertEqual(simulate(trans, 2, 1, ()), LOOP)


class TestSignatures(unittest.TestCase):
    def test_signature_bits_match_simulation(self):
        rng = random.Random(3)
        for _ in range(60):
            n, k = rng.choice([(2, 2), (3, 1), (3, 2)])
            trans = random_machine(rng, n, k)
            sig = signature3(trans, n, k)
            for length in range(7):
                for word in itertools.product(range(1, k + 1), repeat=length):
                    state = 0
                    for s in word:
                        state = sig[state][1][s - 1]
                    self.assertEqual(sig[state][0], simulate(trans, n, k, word))

    def test_complement_signature_flips(self):
        rng = random.Random(5)
        for _ in range(40):
            trans = random_machine(rng, 3, 2)
            sig2 = signature2(trans, 3, 2)
            comp = complement_signature(sig2)
            self.assertEqual(complement_signature(comp), sig2)
            for length in range(6):
                for word in itertools.product((1, 2), repeat=length):
                    a, b = 0, 0
                    for s in word:
                        a = sig2[a][1][s - 1]
                        b = comp[b][1][s - 1]
                    self.assertEqual(sig2[a][0] + comp[b][0], 1)

    def test_project2_consistent(self):
        rng = random.Random(9)
        for _ in range(40):
            trans = random_machine(rng, 2, 2)
            self.assertEqual(project2(signature3(trans, 2, 2)),
                             signature2(trans, 2, 2))


class TestCensus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c22 = census(2, 2)
        cls.c21 = census(2, 1)
        cls.c31 = census(3, 1)

    def test_machine_counts(self):
        self.assertEqual(machine_count(2, 2), 256)
        self.assertEqual(machine_count(3, 1), 46656)
        self.assertEqual(sum(1 for _ in machines(2, 3)), 1024)

    def test_census_small_values(self):
        # Independently recomputed by brute-force signature enumeration.
        self.assertEqual(len(self.c21["sig3"]), 7)
        self.assertEqual(len(self.c21["sig2"]), 4)
        self.assertEqual(len(self.c22["sig3"]), 21)
        self.assertEqual(len(self.c22["sig2"]), 12)
        self.assertEqual(len(self.c31["sig2"]), 11)

    def test_halting_subset(self):
        for cens in (self.c21, self.c22, self.c31):
            self.assertTrue(cens["halting"] <= cens["sig3"])
            for s in cens["halting"]:
                self.assertTrue(is_halting_signature(s))

    def test_complement_same_n_n2(self):
        looping, _halting = complement_costs(self.c22, {2: self.c22})
        self.assertEqual(looping, {2: 12})

    def test_complement_n3k1_one_hard_language(self):
        looping, halting = complement_costs(
            self.c31, {2: self.c21, 3: self.c31})
        self.assertEqual(sum(v for c, v in looping.items() if c is None), 1)
        self.assertEqual(sum(v for c, v in halting.items() if c is None), 1)

    def test_halting_complement_costlier_n2k2(self):
        _looping, halting = complement_costs(self.c22, {2: self.c22})
        # Only some complements are realisable by a halting 2-state machine.
        self.assertLess(halting.get(2, 0), 12)


class TestPermutations(unittest.TestCase):
    def test_identity_profile_permutations(self):
        P = identity_profile(3)
        self.assertEqual(left_to_right_permutation(P, 3), (0, 1))
        self.assertEqual(right_to_left_permutation(P, 3), (0, 1))

    def test_group_closure_s3(self):
        gens = {(1, 0, 2), (1, 2, 0)}
        self.assertEqual(len(group_closure(gens, 3)), 6)
        self.assertEqual(compose_perm((1, 0, 2), (1, 2, 0)), (2, 1, 0))

    def test_machine_permutation_group_divides_factorial(self):
        rng = random.Random(11)
        for _ in range(30):
            trans = random_machine(rng, 3, 2)
            _perms, group = machine_permutation_group(trans, 3, 2)
            self.assertIn(2 % len(group), (0,))  # group inside S_{n-1}=S_2

    def test_s5_subgroup_census(self):
        subs = subgroups_of_s5()
        self.assertEqual(len(subs), 156)  # classical count
        orders = {}
        for H in subs:
            orders[len(H)] = orders.get(len(H), 0) + 1
        self.assertEqual(orders[120], 1)
        self.assertEqual(orders[60], 1)   # A5
        self.assertEqual(orders[1], 1)
        # Normal subgroups of S5: trivial, A5, S5.
        from twodfacomp.core import all_permutations
        normal = [H for H in subs
                  if all(conjugate(H, g) == H for g in all_permutations(5))]
        self.assertEqual(sorted(len(H) for H in normal), [1, 60, 120])
        transitive = [H for H in subs if is_transitive(H)]
        self.assertTrue(all(len(H) % 5 == 0 for H in transitive))


class TestSynthesisAndCrossings(unittest.TestCase):
    def test_synthesise_easy_complement(self):
        # Language: accept iff word contains symbol 1 (2-state machine).
        trans = [((0, 1), (1, 1), (0, 1), (0, 1)), ((1, 1),) * 4]
        sig2 = signature2(trans, 2, 2)
        found = synthesise_complement(sig2, 3, 2, seed=1, restarts=30,
                                      steps=300)
        self.assertIsNotNone(found)
        self.assertEqual(signature2(found, 3, 2), complement_signature(sig2))

    def test_crossing_counts(self):
        trans = [((0, 1), (0, 1), (0, 1), (0, 1)), ((1, 1),) * 4]
        counts = crossing_counts(trans, 2, 2, (1, 2))
        self.assertEqual(counts, [0, 1, 1, 1, 1])
        loop_trans = [((0, 1), (0, 1), (0, -1), (0, -1)), ((1, 1),) * 4]
        self.assertIsNone(crossing_counts(loop_trans, 2, 2, (1,)))


if __name__ == "__main__":
    unittest.main()
