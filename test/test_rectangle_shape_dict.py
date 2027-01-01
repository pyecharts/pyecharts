import copy
import json
import unittest

from pyecharts import options as opts
from pyecharts.charts import Bar


def _rendered(graphic):
    chart = Bar().set_global_opts(graphic_opts=[graphic])
    return json.loads(chart.dump_options())["graphic"][0]


class TestRectangleShapeDict(unittest.TestCase):
    def test_flat_dictionary_matches_shape_options(self):
        for width, height in ((40, 20), (0, 20), (0, 0)):
            with self.subTest(width=width, height=height):
                shape = {"x": 10, "y": 15, "width": width, "height": height, "r": 3}
                from_dict = _rendered(opts.GraphicRect(graphic_shape_opts=shape))
                from_opts = _rendered(
                    opts.GraphicRect(
                        graphic_shape_opts=opts.GraphicShapeOpts(
                            pos_x=10, pos_y=15, width=width, height=height, r=3
                        )
                    )
                )
                self.assertEqual(from_dict, {"type": "rect", "shape": shape})
                self.assertEqual(from_dict, from_opts)

    def test_wrapped_dictionary_is_not_nested_twice(self):
        for shape in (
            {"x": 10, "y": 15, "width": 40, "height": 20, "r": 3},
            {"width": 0, "height": 0},
        ):
            with self.subTest(shape=shape):
                rect = opts.GraphicRect(
                    graphic_shape_opts={"shape": shape},
                    graphic_basicstyle_opts={"fill": "#ff00ff"},
                )
                self.assertEqual(
                    _rendered(rect),
                    {"type": "rect", "shape": shape, "style": {"fill": "#ff00ff"}},
                )

    def test_graphic_item_options_stay_at_the_top_level(self):
        shape = {"width": 40, "height": 20}
        expected = {"type": "rect", "left": "center", "z": 100, "shape": shape}
        for shape_opts in (
            {"left": "center", "z": 100, "shape": shape},
            {"left": "center", "z": 100, **shape},
        ):
            with self.subTest(shape_opts=shape_opts):
                rect = opts.GraphicRect(graphic_shape_opts=shape_opts)
                self.assertEqual(_rendered(rect), expected)

        rect = opts.GraphicRect(graphic_shape_opts={"left": "center"})
        self.assertEqual(rect.opts, {"type": "rect", "left": "center"})

    def test_shape_of_the_graphic_item_is_kept(self):
        shape = {"x": 10, "y": 15, "width": 40, "height": 20, "r": 3}
        for layout in ({"x": 80, "y": 75}, {"width": 200, "height": 100}):
            with self.subTest(layout=layout):
                rect = opts.GraphicRect(
                    graphic_item={"shape": shape},
                    graphic_shape_opts=layout,
                    graphic_basicstyle_opts={"fill": "#ff00ff"},
                )
                expected = {"type": "rect", "shape": shape, **layout}
                expected["style"] = {"fill": "#ff00ff"}
                self.assertEqual(_rendered(rect), expected)

    def test_position_stays_on_the_item_when_the_shape_comes_later(self):
        position = {"x": 80, "y": 75}
        later = {"x": 10, "y": 15, "width": 40, "height": 20}
        for item in ({"shape": {}}, {"shape": None}, {}):
            with self.subTest(item=item):
                graphic = opts.GraphicRect(
                    graphic_item={"id": "probe", **item},
                    graphic_shape_opts=position,
                )
                self.assertEqual(
                    graphic.opts, {"type": "rect", "id": "probe", **item, **position}
                )
                # What chart.setOption() does when it sends the shape later
                updated = {**_rendered(graphic), "shape": later}
                self.assertEqual(
                    updated, {"type": "rect", "id": "probe", "shape": later, **position}
                )

    def test_wrapped_rectangle_inside_group(self):
        shape = {"x": 10, "y": 15, "width": 40, "height": 20}
        group = opts.GraphicGroup(
            graphic_item=opts.GraphicItem(left="center"),
            children=[
                opts.GraphicRect(graphic_shape_opts={"shape": shape}),
                opts.GraphicRect(graphic_shape_opts=shape),
            ],
        )
        children = _rendered(group)["children"]
        self.assertEqual(children, [{"type": "rect", "shape": shape}] * 2)

    def test_input_is_not_changed(self):
        flat = {"width": 40, "height": 20, "r": None}
        for shape_opts in (flat, {"shape": flat, "z": 100}):
            with self.subTest(shape_opts=shape_opts):
                before = copy.deepcopy(shape_opts)
                _rendered(opts.GraphicRect(graphic_shape_opts=shape_opts))
                self.assertEqual(shape_opts, before)

    def test_missing_shape_preserves_defaults(self):
        self.assertEqual(opts.GraphicRect().opts, {"type": "rect"})
        self.assertEqual(opts.GraphicRect(graphic_shape_opts={}).opts, {"type": "rect"})
