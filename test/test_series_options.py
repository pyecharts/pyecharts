import json
import unittest

from pyecharts.charts import Line
from pyecharts.commons.utils import remove_key_with_none_value
from pyecharts.options.global_options import AxisOpts
from pyecharts.options.series_options import (
    AnimationOpts,
    LabelOpts,
    ItemStyleOpts,
    LineStyleOpts,
    MarkPointItem,
    MarkLineItem,
    MarkLineOpts,
    MarkAreaItem,
    MarkAreaOpts,
    MarkPointOpts,
    MinorTickOpts,
    MinorSplitLineOpts,
    SplitAreaOpts,
    TreeMapBreadcrumbOpts,
)


class TestSeriesOptions(unittest.TestCase):
    def test_label_options_defaults(self):
        option = LabelOpts()
        expected = {
            "show": True,
            "position": None,
            "color": None,
            "distance": None,
            "rotate": None,
            "margin": 8,
            "minMargin": None,
            "offset": None,
            "opacity": None,
            "interval": None,
            "fontSize": None,
            "fontStyle": None,
            "fontWeight": None,
            "fontFamily": None,
            "align": None,
            "verticalAlign": None,
            "formatter": None,
            "backgroundColor": None,
            "borderColor": None,
            "borderWidth": None,
            "borderRadius": None,
            "padding": None,
            "width": None,
            "height": None,
            "textBorderColor": None,
            "textBorderWidth": None,
            "textMargin": None,
            "textShadowColor": None,
            "textShadowBlur": None,
            "textShadowOffsetX": None,
            "textShadowOffsetY": None,
            "textStyle": None,
            "overflow": None,
            "rich": None,
            "richInheritPlainLabel": True,
            "valueAnimation": False,
        }
        self.assertEqual(expected, option.opts)

    def test_label_options_custom(self):
        option = LabelOpts(
            background_color="red",
            border_color="green",
            border_width=1,
            border_radius=2,
            text_border_color="black",
            text_border_width=3,
            text_shadow_color="whitesmoke",
            text_shadow_blur=.1,
            text_shadow_offset_x=.2,
            text_shadow_offset_y=.3,
        )
        expected = {
            "show": True,
            "position": None,
            "color": None,
            "distance": None,
            "rotate": None,
            "margin": 8,
            "minMargin": None,
            "offset": None,
            "opacity": None,
            "interval": None,
            "fontSize": None,
            "fontStyle": None,
            "fontWeight": None,
            "fontFamily": None,
            "align": None,
            "verticalAlign": None,
            "formatter": None,
            "backgroundColor": "red",
            "borderColor": "green",
            "borderWidth": 1,
            "borderRadius": 2,
            "padding": None,
            "width": None,
            "height": None,
            "textBorderColor": "black",
            "textBorderWidth": 3,
            "textShadowColor": "whitesmoke",
            "textShadowBlur": .1,
            "textShadowOffsetX": .2,
            "textShadowOffsetY": .3,
            "textMargin": None,
            "textStyle": None,
            "overflow": None,
            "rich": None,
            "richInheritPlainLabel": True,
            "valueAnimation": False,
        }
        self.assertEqual(expected, option.opts)

    def test_mark_point_item_remove_none(self):
        item = MarkPointItem()
        expected = {}
        self.assertEqual(expected, remove_key_with_none_value(item.opts))

    def test_mark_line_item_remove_none(self):
        item = MarkLineItem()
        expected = {}
        self.assertEqual(expected, remove_key_with_none_value(item.opts))

    def test_mark_area_item_remove_none(self):
        item = MarkAreaItem()
        expected = [
            {
                "itemStyle": None,
                "label": None,
                "name": None,
                "type": None,
                "valueDim": None,
                "valueIndex": None,
                "xAxis": None,
                "yAxis": None,
            },
            {
                "type": None,
                "valueDim": None,
                "valueIndex": None,
                "xAxis": None,
                "yAxis": None,
            },
        ]
        self.assertEqual(expected, remove_key_with_none_value(item.opts))

    def test_mark_area_options_remove_none(self):
        label_opts = LabelOpts()
        option = MarkAreaOpts(label_opts=label_opts)
        expected = {
            "silent": False,
            "label": label_opts,
        }
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_tree_map_breadcrumb_options_remove_none(self):
        item_opts = ItemStyleOpts()
        option = TreeMapBreadcrumbOpts(item_opts=item_opts)
        expected = {
            "show": True,
            "left": "center",
            "right": "auto",
            "top": "auto",
            "bottom": 0,
            "height": 22,
            "emptyItemWidth": 25,
            "itemStyle": item_opts,
        }
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_minor_tick_options_remove_none(self):
        option = MinorTickOpts()
        expected = {
            "show": False,
            "splitNumber": 5,
            "length": 3,
        }
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_minor_split_line_options_remove_none(self):
        option = MinorSplitLineOpts()
        self.assertEqual({"show": False}, remove_key_with_none_value(option.opts))

    def test_minor_split_line_options_line_style(self):
        option = MinorSplitLineOpts(is_show=True, width=3, type_="dashed", opacity=0.5)
        expected = {
            "show": True,
            "lineStyle": {"width": 3, "type": "dashed", "opacity": 0.5},
        }
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_minor_split_line_options_keep_the_theme(self):
        # Only values that are set may override the line style of a theme
        color = {"color": "red"}
        cases = [
            ({}, None),
            ({"width": 1, "type_": "solid"}, {"width": 1, "type": "solid"}),
            ({"linestyle_opts": color}, color),
            ({"linestyle_opts": LineStyleOpts(color="red")}, {"show": False, **color}),
            ({"width": 1, "linestyle_opts": color}, {"width": 1, **color}),
        ]
        for kwargs, expected in cases:
            with self.subTest(kwargs=list(kwargs)):
                option = MinorSplitLineOpts(is_show=True, **kwargs)
                line = Line().set_global_opts(
                    yaxis_opts=AxisOpts(minor_split_line_opts=option)
                )
                y_axis = json.loads(line.dump_options_with_quotes())["yAxis"][0]
                self.assertEqual(expected, y_axis["minorSplitLine"].get("lineStyle"))

    def test_minor_split_line_options_linestyle_opts_first(self):
        linestyle_opts = LineStyleOpts(is_show=True, color="red", width=2)
        for style in (linestyle_opts, {"show": True, "color": "red", "width": 2}):
            with self.subTest(style=type(style).__name__):
                option = MinorSplitLineOpts(
                    width=3, type_="dashed", linestyle_opts=style
                )
                self.assertEqual(
                    {"show": True, "color": "red", "width": 2, "type": "dashed"},
                    remove_key_with_none_value(option.opts)["lineStyle"],
                )
        self.assertIsNone(linestyle_opts.opts["type"])

    def test_split_area_is_visible_by_default(self):
        # An opacity of 0 would hide it, any other one would override the theme
        line = Line().set_global_opts(
            yaxis_opts=AxisOpts(splitarea_opts=SplitAreaOpts(is_show=True))
        )
        split_area = json.loads(line.dump_options_with_quotes())["yAxis"][0]["splitArea"]
        self.assertIs(split_area["show"], True)
        self.assertNotIn("opacity", split_area.get("areaStyle", {}))

    def test_area_color_in_item_styles(self):
        op = ItemStyleOpts(area_color="red")
        self.assertEqual(op.opts["areaColor"], "red")

    def test_mark_point_opts_with_animation(self):
        op = MarkPointOpts(animation_opts=AnimationOpts(animation=True))
        self.assertEqual(op.opts["animation"], True)

    def test_mark_line_opts_with_animation(self):
        op = MarkLineOpts(animation_opts=AnimationOpts(animation=True))
        self.assertEqual(op.opts["animation"], True)

    def test_mark_area_opts_with_animation(self):
        op = MarkAreaOpts(animation_opts=AnimationOpts(animation=True))
        self.assertEqual(op.opts["animation"], True)

    def test_animation_opts_as_dict(self):
        animation = {"animation": False, "animationDuration": 500}
        for opts_class in (AxisOpts, MarkPointOpts, MarkLineOpts, MarkAreaOpts):
            with self.subTest(opts_class=opts_class.__name__):
                op = opts_class(animation_opts=animation)
                self.assertEqual(
                    animation,
                    {k: v for k, v in op.opts.items() if k.startswith("animation")},
                )
                # The same as with the options object
                expected = opts_class(animation_opts=AnimationOpts(animation=False))
                op = opts_class(animation_opts=AnimationOpts(animation=False).opts)
                self.assertEqual(expected.opts.keys(), op.opts.keys())
                self.assertFalse(op.opts["animation"])
        self.assertEqual({"animation": False, "animationDuration": 500}, animation)

    def test_animation_opts_as_dict_in_chart(self):
        line = (
            Line()
            .add_xaxis(["a", "b"])
            .add_yaxis(
                "",
                [1, 2],
                markline_opts=MarkLineOpts(
                    data=[MarkLineItem(type_="max")],
                    animation_opts={"animationDuration": 500},
                ),
            )
            .set_global_opts(xaxis_opts=AxisOpts(animation_opts={"animation": False}))
        )
        options = json.loads(line.dump_options_with_quotes())
        self.assertIs(options["xAxis"][0]["animation"], False)
        self.assertEqual(500, options["series"][0]["markLine"]["animationDuration"])
