from pathlib import Path
import json
import tempfile
import unittest
import wave

import numpy as np

from studio import LENGTHS, RATE, analyze, decode, read_plan
from niches.talking_animals.stage import CAST, SCENES, frame


class StudioTests(unittest.TestCase):
    def setUp(self):
        self.plan = read_plan("examples/fox.json")

    def test_classic(self):
        self.plan["style"] = "classic"
        self.assertEqual(frame(self.plan, self.plan["beats"][0], 0.8, 0.5, 1).size, (540, 960))

    def test_cinema_coverage(self):
        from niches.talking_animals.cinema import device

        try:
            device(1)
        except Exception as error:
            self.skipTest(str(error))
        frames = [
            np.asarray(frame(self.plan, b, b["at"] + 0.35, 0.5, 1)) for b in self.plan["beats"]
        ]
        self.assertTrue(all(np.std(im) > 20 for im in frames))
        self.assertGreater(np.abs(frames[0].astype(float) - frames[-1]).mean(), 15)

    def test_cast(self):
        self.plan["style"] = "classic"
        for i, name in enumerate(CAST):
            self.plan.update(animal=name, scene=SCENES[i % 3])
            self.assertEqual(frame(self.plan, self.plan["beats"][4], 0.7, 0.5, 1).size, (540, 960))

    def test_durations(self):
        for key, (lo, hi) in LENGTHS.items():
            self.plan["length"] = key
            pcm = np.ones(RATE * lo)
            levels, starts = analyze(self.plan, pcm, 30)
            self.assertEqual(len(levels), lo * 30)
            self.assertEqual(starts[-1], 19.98)
            with self.assertRaises(ValueError):
                analyze(self.plan, pcm[:-1], 30)

    def test_pause_estimate(self):
        self.plan["beats"] = [{"text": "A test."}, {"text": "A test."}]
        data = np.ones(RATE * 22)
        data[11 * RATE : 12 * RATE] = 0
        mouth, starts = analyze(self.plan, data, 30)
        self.assertAlmostEqual(starts[1], 11, delta=0.2)
        self.assertEqual(mouth[345], 0)

    def test_bad_timing(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            del self.plan["beats"][3]["at"]
            path.write_text(json.dumps(self.plan))
            with self.assertRaises(ValueError):
                read_plan(path)

    def test_silence(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "quiet.wav"
            with wave.open(str(path), "wb") as f:
                f.setparams((1, 2, RATE, 0, "NONE", "NONE"))
                f.writeframes(bytes(RATE * 4))
            with self.assertRaises(ValueError):
                decode(path)
