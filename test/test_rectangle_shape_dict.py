import json
import unittest

from pyecharts import options as opts
from pyecharts.charts import Bar


class TestRectangleShapeDict(unittest.TestCase):
    def test_dictionary_matches_shape_options(self):
        for width, height in ((40, 20), (0, 20)):
            with self.subTest(width=width, height=height):
                shape = {"width": width, "height": height}
                graphics = [
                    opts.GraphicRect(graphic_shape_opts=shape),
                    opts.GraphicRect(
                        graphic_shape_opts=opts.GraphicShapeOpts(
                            width=width, height=height
                        )
                    ),
                ]
                chart = Bar().set_global_opts(graphic_opts=graphics)
                actual = json.loads(chart.dump_options())["graphic"]
                self.assertEqual(actual[0]["shape"]["width"], width)
                self.assertEqual(actual[0]["shape"]["height"], height)
                for key, value in shape.items():
                    self.assertEqual(actual[0]["shape"][key], actual[1]["shape"][key])
                self.assertNotIn("width", actual[0])
                self.assertNotIn("height", actual[0])
                self.assertEqual(shape, {"width": width, "height": height})

    def test_missing_shape_preserves_defaults(self):
        self.assertEqual(opts.GraphicRect().opts, {"type": "rect"})
        self.assertEqual(opts.GraphicRect(graphic_shape_opts={}).opts, {"type": "rect"})
