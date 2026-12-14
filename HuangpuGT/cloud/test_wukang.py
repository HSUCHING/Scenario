"""Native shot boundaries and continuous, music-free film controls."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'source'))
import wukang_film as film


class WukangTests(unittest.TestCase):
    def test_coverage(self):
        self.assertEqual(sorted(film.ORDER),list(range(25)))
        self.assertEqual([i for a,b in film.SECTIONS for i in range(a,b)], list(range(7200)))

    def test_only_two_fades(self):
        filters = [film.grade(a,b) for a,b in film.SECTIONS]
        self.assertIn('fade=t=in:st=0:d=0.5',filters[0])
        self.assertIn('fade=t=out:st=2.75:d=1.25',filters[-1])
        self.assertEqual(sum(v.count('fade=') for v in filters),2)
        self.assertTrue(all('drawtext' not in v and 'bt709' in v for v in filters))

    def test_separate_film_and_budget(self):
        self.assertIn('Wukang', film.MOVIE.name)
        self.assertLess(120*(6_570_000+256_000/8)+500_000,film.tour_film.MAX_BYTES)

    def test_timeline(self):
        path=ROOT/'film/frames/wukang60.csv'
        t, speed, cabin, rain, rpm, load = film.soundtrack.controls(path)
        self.assertEqual(t[-1],120)
        self.assertTrue(speed.min()>0)
        self.assertTrue(26<speed.max()<28)
        self.assertTrue(all(rain[(t>38.95)&(t<77)]>.12))
        self.assertTrue(all(rain[t>=83.25]==0))
