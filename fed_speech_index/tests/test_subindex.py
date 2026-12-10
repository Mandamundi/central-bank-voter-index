"""The subindex scoring pass (subindex_rubric.py, score_subindex.py) and build (build_subindexes.py)."""
import hashlib
import json
from pathlib import Path
import unittest
from unittest import mock

import build_subindexes
import config
import stance_filter
import subindex_rubric

# After editing subindex_rubric.py: update this checksum and bump subindex_rubric.VERSION (a new score vintage).
SUBINDEX_RUBRIC_SHA256 = "9ac255fd5267eb8c66caebe80d4a6bf7ffdbbca1f4f66f5478a98e7fa1d9db9f"
PARAMS = {"sd_c": 12.0, "halflife_c": 250.0, "sd_d": 8.5, "halflife_d": 380.0, "noise": 8.5}


class SubindexTests(unittest.TestCase):
    def test_rubric_is_pinned(self):
        source = Path(subindex_rubric.__file__).read_bytes()
        self.assertEqual(hashlib.sha256(source).hexdigest(), SUBINDEX_RUBRIC_SHA256)

    def test_score_vintage_follows_the_rubric_version(self):
        self.assertEqual(config.SUB_SCORER_VERSION, f"{config.MODEL}:{subindex_rubric.VERSION}")

    def test_stored_filter_parameters_match_the_score_vintage(self):
        stored = json.loads(config.SUB_FILTER_PARAMS.read_text())
        self.assertEqual(stored["scorer_version"], config.SUB_SCORER_VERSION)
        for _, _, axis, _ in build_subindexes.SUBINDEXES:
            self.assertEqual(set(stored["axes"][axis]["params"]), set(stance_filter.PARAMS))

    def test_published_axes_exist_in_the_rubric(self):
        for _, _, axis, _ in build_subindexes.SUBINDEXES:
            self.assertIn(axis, subindex_rubric.AXES)

    def _rows(self, flip):
        speeches = [{"date": "2020-01-01", "id": "x", "key": ("smith", "j"), "value": 80.0, "level": 8}]
        day = {"date": "2020-03-05", "index": 70.0, "index_sd": 5.0, "disagreement": 0.0, "members": {}}
        with mock.patch.object(build_subindexes.build_index, "filtered_days", return_value=(None, [day])):
            return build_subindexes.series(speeches, None, None, PARAMS, flip)

    def test_no_published_subindex_is_flipped(self):
        # all three are published on their own scale: 50 = at target / maximum employment / neutral
        self.assertEqual([flip for *_, flip in build_subindexes.SUBINDEXES], [False, False, False])
        self.assertEqual([axis for _, _, axis, _ in build_subindexes.SUBINDEXES], ["inflation", "labor", "restrictiveness"])

    def test_flip_reverses_value_and_band(self):
        (_, v, lo, hi), = self._rows(flip=False)
        (_, fv, flo, fhi), = self._rows(flip=True)
        self.assertAlmostEqual(fv, 100 - v)
        self.assertAlmostEqual(flo, 100 - hi)
        self.assertAlmostEqual(fhi, 100 - lo)
        self.assertLess(flo, fv)
        self.assertLess(fv, fhi)

    def test_days_before_the_publication_start_are_dropped(self):
        day = {"date": "2008-01-15", "index": 50.0, "index_sd": 40.0, "disagreement": 0.0, "members": {}}
        with mock.patch.object(build_subindexes.build_index, "filtered_days", return_value=(None, [day])):
            self.assertEqual(build_subindexes.series([], None, None, PARAMS, False), [])


if __name__ == "__main__":
    unittest.main()
