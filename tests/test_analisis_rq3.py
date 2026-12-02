"""Tes analisis RQ-3 (src/analisis_rq3.py). Tanpa jaringan, tanpa data asli."""

from __future__ import annotations

import unittest

from src.analisis_rq3 import ac1, ik_bootstrap, persen_sepakat_dan_kappa


class TestUkuranKesepakatan(unittest.TestCase):
    def test_kappa_sempurna(self):
        pasangan = [("a", "a"), ("b", "b"), ("a", "a"), ("b", "b")]
        po, k = persen_sepakat_dan_kappa(pasangan)
        self.assertEqual(po, 1.0)
        self.assertAlmostEqual(k, 1.0)

    def test_kappa_acak_mendekati_nol(self):
        pasangan = [("a", "a"), ("a", "b"), ("b", "a"), ("b", "b")]
        po, k = persen_sepakat_dan_kappa(pasangan)
        self.assertEqual(po, 0.5)
        self.assertAlmostEqual(k, 0.0)

    def test_ac1_dan_bootstrap_dapat_diulang(self):
        pasangan = [("a", "a")] * 8 + [("a", "b"), ("b", "b")]
        self.assertTrue(0 < ac1(pasangan) <= 1)
        self.assertEqual(ik_bootstrap(pasangan, n_boot=200), ik_bootstrap(pasangan, n_boot=200))


if __name__ == "__main__":
    unittest.main()
