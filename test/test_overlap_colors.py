import unittest
from pyecharts.charts import Bar, Line


class TestOverlapColors(unittest.TestCase):
    def test_overlap_keeps_source_colors(self):
        bar = Bar().add_xaxis(["a"]).add_yaxis("bar", [1])
        red = Line().add_xaxis(["a"]).add_yaxis("red", [2], color="red")
        blue = Line().add_xaxis(["a"]).add_yaxis("blue", [3], color="blue")
        bar.overlap(red).overlap(blue)
        self.assertEqual(red.options["color"], ["red"])
