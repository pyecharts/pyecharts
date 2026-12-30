import json
import random
import unittest

from pyecharts import options as opts
from pyecharts.charts import (
    Bar,
    Bar3D,
    Calendar,
    Geo,
    Grid,
    Parallel,
    Pie,
    Polar,
    Radar,
    ThemeRiver,
    Timeline,
    WordCloud,
)
from pyecharts.commons.utils import JsCode
from pyecharts.faker import Faker


def get_bar_3d_chart(i: int):
    data = [(i, j, random.randint(0, 12)) for i in range(6) for j in range(24)]
    c = (
        Bar3D()
        .add(
            "",
            [[d[1], d[0], d[2]] for d in data],
            xaxis3d_opts=opts.Axis3DOpts(Faker.clock, type_="category"),
            yaxis3d_opts=opts.Axis3DOpts(Faker.week_en, type_="category"),
            zaxis3d_opts=opts.Axis3DOpts(type_="value"),
        )
        .set_global_opts(
            visualmap_opts=opts.VisualMapOpts(max_=20),
            title_opts=opts.TitleOpts(title=f"Bar3D-{i}"),
        )
    )

    return c


def get_calendar_chart(year: str):
    return Calendar().add(
        "", [[f"{year}-01-01", 1]], calendar_opts=opts.CalendarOpts(range_=year)
    )


def get_theme_river_chart(pos_top: str = "10%"):
    return ThemeRiver().add(
        ["a"],
        [["2026/01/01", 1, "a"]],
        singleaxis_opts=opts.SingleAxisOpts(type_="time", pos_top=pos_top),
    )


def get_parallel_chart(axes: str, series_count: int = 1):
    names = axes.split()
    c = Parallel().add_schema(
        [opts.ParallelAxisOpts(dim=i, name=name) for i, name in enumerate(names)]
    )
    for i in range(series_count):
        c.add(f"series {i}", [[1] * len(names)])
    return c


def get_word_cloud_chart(**kwargs):
    return WordCloud().add("", [("alpha", 50), ("beta", 40)], **kwargs)


def merge_like_echarts(base: dict, frames: list):
    """
    Get the components shown after a timeline was opened at the first of these
    frames and moved to the others. ECharts merges components of the same type.
    """
    names = ["calendar", "singleAxis", "parallel", "parallelAxis", "series"]
    shown = {name: [] for name in names}

    def merge(option):
        for name, old in shown.items():
            new = option.get(name, [])
            for i, item in enumerate(new if isinstance(new, list) else [new]):
                if i == len(old):
                    old.append(item)
                elif old[i].get("type") == item.get("type"):
                    old[i] = {**old[i], **item}
                else:
                    old[i] = item

    merge(base)
    merge(frames[0])
    for frame in frames[1:]:
        for name in base["timeline"].get("replaceMerge", []):
            shown[name] = []
        merge(frame)
    return shown


class TestTimeLine(unittest.TestCase):
    def setUp(self):
        bar0 = (
            Bar()
            .add_xaxis(["a", "b"])
            .add_yaxis("shop a", [1, 2])
            .add_yaxis("shop b", [3, 4])
            .set_global_opts(
                title_opts=opts.TitleOpts("test"), visualmap_opts=opts.VisualMapOpts()
            )
        )
        self.tl = Timeline().add(bar0, "year 2015")

    def test_timeline_preserves_grid_layout_for_each_frame(self):
        chart = Bar().add_xaxis(["a"]).add_yaxis("sales", [1])
        first = Grid().add(chart, grid_opts=opts.GridOpts(pos_left="10%"))
        second = Grid().add(chart, grid_opts=opts.GridOpts(pos_left="30%"))
        timeline = Timeline().add(first, "first").add(second, "second")

        frames = json.loads(timeline.dump_options())["options"]
        self.assertEqual(frames[0]["grid"][0]["left"], "10%")
        self.assertEqual(frames[1]["grid"][0]["left"], "30%")

    def _assert_component_kept_for_each_frame(
        self, component, first, second, in_base=True
    ):
        timeline = Timeline().add(first, "first").add(second, "second")
        options = json.loads(timeline.dump_options_with_quotes())
        expected = [
            json.loads(chart.dump_options_with_quotes())[component]
            for chart in (first, second)
        ]

        self.assertNotEqual(expected[0], expected[1])
        self.assertEqual([f.get(component) for f in options["options"]], expected)
        self.assertEqual(component in options["baseOption"], in_base)

    def test_timeline_preserves_calendar_for_each_frame(self):
        self._assert_component_kept_for_each_frame(
            "calendar",
            *(get_calendar_chart(year) for year in ("2025", "2026")),
            in_base=False,
        )

    def test_timeline_preserves_single_axis_for_each_frame(self):
        self._assert_component_kept_for_each_frame(
            "singleAxis",
            *(get_theme_river_chart(pos_top) for pos_top in ("10%", "30%")),
            in_base=False,
        )

    def test_timeline_preserves_radar_for_each_frame(self):
        self._assert_component_kept_for_each_frame(
            "radar",
            *(
                Radar()
                .add_schema([opts.RadarIndicatorItem(name=name, max_=5)])
                .add("", [[1]])
                for name in ("speed", "power")
            ),
        )

    def test_timeline_preserves_parallel_for_each_frame(self):
        charts = [
            Parallel()
            .add_schema(
                [opts.ParallelAxisOpts(dim=0, name=name)],
                parallel_opts=opts.ParallelOpts(pos_left=left),
            )
            .add("", [[1]])
            for name, left in (("speed", "10%"), ("power", "30%"))
        ]
        for component in ("parallelAxis", "parallel"):
            self._assert_component_kept_for_each_frame(
                component, *charts, in_base=False
            )

    def test_timeline_preserves_polar_for_each_frame(self):
        charts = [
            Polar()
            .add_schema(
                angleaxis_opts=opts.AngleAxisOpts(data=[name], type_="category")
            )
            .add("", [1], type_="bar", center=[left, "50%"])
            for name, left in (("speed", "30%"), ("power", "60%"))
        ]
        for component in ("polar", "angleAxis"):
            self._assert_component_kept_for_each_frame(component, *charts)

    def test_timeline_preserves_geo_for_each_frame(self):
        self._assert_component_kept_for_each_frame(
            "geo",
            *(Geo().add_schema(maptype=maptype) for maptype in ("china", "world")),
        )

    def test_timeline_shows_no_components_of_other_frames(self):
        timelines = {
            "fewer bar series": [
                Bar().add_xaxis(["a"]).add_yaxis("x", [1]).add_yaxis("y", [2]),
                Bar().add_xaxis(["a"]).add_yaxis("x", [3]),
            ],
            "more bar series in the last chart": [
                Bar().add_xaxis(["a"]).add_yaxis("x", [1]),
                Bar().add_xaxis(["a"]).add_yaxis("x", [2]).add_yaxis("y", [3]),
            ],
            "3 and 2 axes": [
                get_parallel_chart("speed power weight"),
                get_parallel_chart("depth height"),
            ],
            "3 axes and 1 axis": [
                get_parallel_chart("speed power weight"),
                get_parallel_chart("depth"),
            ],
            "calendar and themeRiver": [
                get_calendar_chart("2025"),
                get_theme_river_chart(),
                get_calendar_chart("2026"),
            ],
            "fewer series on the same axes": [
                get_parallel_chart("speed power", series_count=2),
                get_parallel_chart("speed power"),
            ],
            "more series in the last chart": [
                get_parallel_chart("speed power"),
                Pie().add("", [("a", 1)]).add("", [("b", 1)]),
            ],
            "fewer series in another chart": [
                get_parallel_chart("speed power", series_count=2),
                get_theme_river_chart(),
                Pie().add("", [("a", 1)]),
            ],
            "word cloud with a text style": [
                get_word_cloud_chart(),
                get_word_cloud_chart(
                    textstyle_opts=opts.TextStyleOpts(font_family="monospace"),
                    emphasis_shadow_blur=12,
                ),
                get_word_cloud_chart(),
            ],
            "word cloud with a text style in the last chart": [
                get_word_cloud_chart(),
                get_word_cloud_chart(textstyle_opts={"fontWeight": "bold"}),
            ],
            "word cloud with a position": [
                get_word_cloud_chart(pos_left="5%"),
                get_word_cloud_chart(),
            ],
        }
        for name, charts in timelines.items():
            timeline = Timeline()
            for chart in charts:
                timeline.add(chart, "")
            options = json.loads(timeline.dump_options_with_quotes())
            expected = [
                merge_like_echarts({}, [json.loads(chart.dump_options_with_quotes())])
                for chart in charts
            ]

            back_and_forth = [*range(len(charts)), *reversed(range(len(charts)))]
            for start in range(len(charts)):
                for moves in range(len(back_and_forth) + 1):
                    indexes = [start] + back_and_forth[:moves]
                    frames = [options["options"][index] for index in indexes]
                    with self.subTest(timeline=name, indexes=indexes):
                        self.assertEqual(
                            merge_like_echarts(options["baseOption"], frames),
                            expected[indexes[-1]],
                        )

    def test_timeline_keeps_what_the_user_selected_on_the_same_axes(self):
        # ECharts would clear a selected area with the parallelAxis it belongs to
        for series_count in (1, 2):
            timeline = Timeline()
            timeline.add(get_parallel_chart("speed power", series_count), "2025")
            timeline.add(get_parallel_chart("speed power"), "2026")
            replaced = timeline.options["baseOption"]["timeline"]["replaceMerge"]
            self.assertNotIn("parallelAxis", replaced)

    def test_timeline_base_option_has_no_theme_river_series(self):
        # ECharts can't create the series without its singleAxis
        base = Timeline().add(get_theme_river_chart(), "2026").options["baseOption"]
        self.assertNotIn("singleAxis", base)
        self.assertEqual(base["series"], [])

    def test_timeline_replaces_nothing_for_other_charts(self):
        self.assertNotIn("replaceMerge", self.tl.options["baseOption"]["timeline"])

    def test_timeline_replaces_nothing_for_word_clouds_with_the_same_options(self):
        timeline = Timeline()
        for name in ("2025", "2026"):
            style = opts.TextStyleOpts(font_family="monospace", color=None)
            timeline.add(get_word_cloud_chart(textstyle_opts=style), name)
        self.assertNotIn("replaceMerge", timeline.options["baseOption"]["timeline"])

    def test_timeline_preserves_custom_replacements_for_word_clouds(self):
        timeline = Timeline()
        timeline.options["baseOption"]["timeline"]["replaceMerge"] = "legend"
        timeline.add(get_word_cloud_chart(), "2025")
        timeline.add(get_word_cloud_chart(textstyle_opts={"color": "red"}), "2026")
        self.assertEqual(
            timeline.options["baseOption"]["timeline"]["replaceMerge"],
            ["legend", "series"],
        )

    def test_timeline_preserves_custom_replacements_for_bar_charts(self):
        for custom in ("legend", ["legend"], ["legend", "series"]):
            with self.subTest(custom=custom):
                tl = Timeline()
                tl.options["baseOption"]["timeline"]["replaceMerge"] = custom
                tl.add(Bar().add_xaxis(["a"]).add_yaxis("x", [1]), "first")
                tl.add(
                    Bar().add_xaxis(["a"]).add_yaxis("x", [2]).add_yaxis("y", [3]),
                    "second",
                )
                tl.add(Bar().add_xaxis(["a"]).add_yaxis("x", [4]), "third")
                self.assertEqual(
                    tl.options["baseOption"]["timeline"]["replaceMerge"],
                    ["legend", "series"],
                )

    def test_default_label(self):
        self.assertEqual(
            None, self.tl.options.get("baseOption").get("timeline").get("label")
        )

    def test_custom_label(self):
        custom_label_opts = {"custom": "label"}
        self.tl.add_schema(label_opts=custom_label_opts)
        self.assertEqual(
            custom_label_opts,
            self.tl.options.get("baseOption").get("timeline").get("label"),
        )

    def test_timeline_vertical(self):
        self.tl.add_schema(orient="vertical")
        self.assertEqual(
            "vertical", self.tl.options.get("baseOption").get("timeline").get("orient")
        )

    def test_timeline_inverse(self):
        self.tl.add_schema(is_inverse=True)
        self.assertEqual(
            True, self.tl.options.get("baseOption").get("timeline").get("inverse")
        )

    def test_timeline_width_height(self):
        width, height = "20", "30"
        self.tl.add_schema(width=width, height=height)
        self.assertEqual(
            width, self.tl.options.get("baseOption").get("timeline").get("width")
        )
        self.assertEqual(
            height, self.tl.options.get("baseOption").get("timeline").get("height")
        )

    def test_timeline_visual_map(self):
        self.assertEqual(
            type(opts.VisualMapOpts()),
            type(self.tl.options.get("options")[0].get("visualMap")),
        )

    def test_timeline_graphic(self):
        self.tl.add_schema(
            graphic_opts=[
                opts.GraphicGroup(
                    graphic_item=opts.GraphicItem(
                        rotation=JsCode("Math.PI / 4"),
                        bounding="raw",
                        right=110,
                        bottom=110,
                        z=100,
                    ),
                    children=[
                        opts.GraphicRect(
                            graphic_item=opts.GraphicItem(
                                left="center", top="center", z=100
                            ),
                            graphic_shape_opts=opts.GraphicShapeOpts(
                                width=400, height=50
                            ),
                            graphic_basicstyle_opts=opts.GraphicBasicStyleOpts(
                                fill="rgba(0,0,0,0.3)"
                            ),
                        ),
                        opts.GraphicText(
                            graphic_item=opts.GraphicItem(
                                left="center", top="center", z=100
                            ),
                            graphic_textstyle_opts=opts.GraphicTextStyleOpts(
                                text="pyecharts bar chart",
                                font="bold 26px Microsoft YaHei",
                                graphic_basicstyle_opts=opts.GraphicBasicStyleOpts(
                                    fill="#fff"
                                ),
                            ),
                        ),
                    ],
                )
            ]
        )
        self.assertEqual(
            type(opts.GraphicGroup()),
            type(self.tl.options.get("baseOption").get("timeline").get("graphic")[0]),
        )

    def test_timeline_graphic_v1(self):
        self.tl.add_schema(
            graphic_opts=[
                opts.GraphicGroup(
                    graphic_item=opts.GraphicItem(
                        rotation=JsCode("Math.PI / 4"),
                        bounding="raw",
                        right=110,
                        bottom=110,
                        z=100,
                    ),
                    children=[
                        opts.GraphicRect(
                            graphic_item=opts.GraphicItem(
                                left="center", top="center", z=100
                            ),
                            graphic_shape_opts=opts.GraphicShapeOpts(
                                width=400, height=50
                            ),
                            graphic_basicstyle_opts=opts.GraphicBasicStyleOpts(
                                fill="rgba(0,0,0,0.3)"
                            ),
                        ),
                        opts.GraphicText(
                            graphic_item=opts.GraphicItem(
                                left="center", top="center", z=100
                            ),
                            graphic_textstyle_opts=opts.GraphicTextStyleOpts(
                                text="pyecharts bar chart",
                                font="bold 26px Microsoft YaHei",
                            ),
                        ),
                    ],
                )
            ]
        )
        self.assertEqual(
            type(opts.GraphicGroup()),
            type(self.tl.options.get("baseOption").get("timeline").get("graphic")[0]),
        )

    def test_page_with_multi_axis(self):
        tl = Timeline()
        for i in range(2015, 2020):
            bar = (
                Bar()
                .add_xaxis(Faker.choose())
                .add_yaxis("商家A", Faker.values())
                .add_yaxis("商家B", Faker.values())
            )
            tl.add(bar, "{}年".format(i))

        for t in tl.options.get("options"):
            assert "xAxis" in t
            assert "color" in t

    def test_timeline_with_3d_chart(self):
        tl = Timeline()
        for i in range(2, 5):
            bar_3d = get_bar_3d_chart(i=i)
            tl.add(bar_3d, "{}".format(i))

        for t in tl.options.get("options"):
            assert "xAxis3D" in t
            assert "yAxis3D" in t
            assert "zAxis3D" in t
