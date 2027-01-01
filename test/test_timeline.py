import copy
import json
import math
import pickle
import random
import re
import unittest
from unittest.mock import patch

from pyecharts import options as opts
from pyecharts.charts import (
    Bar,
    Bar3D,
    Calendar,
    Geo,
    Grid,
    Map,
    Map3D,
    MapGlobe,
    Parallel,
    Pie,
    Polar,
    Radar,
    ThemeRiver,
    Timeline,
    WordCloud,
)
from pyecharts.commons.utils import JsCode
from pyecharts.datasets import EXTRA, FILENAMES
from pyecharts.faker import Faker
from pyecharts.globals import CurrentConfig, NotebookType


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
    Those in `replaceMerge` are only merged if both have the same ID.
    """
    names = ["calendar", "singleAxis", "parallel", "parallelAxis", "series"]
    names += ["geo3D", "globe", "axisPointer", "brush"]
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
            new = frame.get(name, [])
            ids = [item.get("id") for item in (new if isinstance(new, list) else [new])]
            shown[name] = [
                old
                for old in shown[name]
                if old.get("id") is not None and old["id"] in ids
            ]
        merge(frame)
    return shown


def shown_backgrounds(timeline: Timeline, indices: list):
    """
    Get the background that ECharts shows in each of these frames. It keeps the one
    before if a frame has none.
    """
    options = json.loads(timeline.dump_options())
    shown = [options["baseOption"].get("backgroundColor")]
    for i in indices:
        shown.append(options["options"][i].get("backgroundColor", shown[-1]))
    return shown[1:]


class TestTimeLine(unittest.TestCase):
    def test_timeline_init_opts(self):
        timeline = Timeline(
            init_opts=opts.InitOpts(
                bg_color="#eee",
                animation_opts=opts.AnimationOpts(animation=False),
                aria_opts=opts.AriaOpts(is_enable=True),
            )
        )
        timeline.add(Bar().add_xaxis(["a"]).add_yaxis("s", [1]), "2025")
        timeline.add(Bar(init_opts=opts.InitOpts(bg_color="#fff")), "2026")
        options = json.loads(timeline.dump_options())
        self.assertEqual("#eee", options["baseOption"]["backgroundColor"])
        self.assertFalse(options["baseOption"]["animation"])
        self.assertTrue(options["baseOption"]["aria"]["enabled"])
        # The color of a chart takes precedence
        self.assertEqual(["#eee", "#fff"], shown_backgrounds(timeline, [0, 1]))

    def test_timeline_animation_opts(self):
        default = opts.AnimationOpts().opts
        for init_opts in (
            None,
            opts.InitOpts(bg_color="#eee"),
            {"bg_color": "#eee"},
        ):
            with self.subTest(init_opts=init_opts):
                timeline = Timeline(init_opts=init_opts) if init_opts else Timeline()
                base = json.loads(timeline.dump_options())["baseOption"]
                self.assertEqual(set(), set(default) & set(base))

        # Given options are used, also if they are the same as the defaults
        given = {"animation": False, "animationDurationUpdate": 800}
        for animation_opts, expected in (
            (opts.AnimationOpts(), default),
            (
                opts.AnimationOpts(animation=False, animation_duration_update=800),
                {**default, **given},
            ),
            (given, given),
        ):
            for init_opts in (
                opts.InitOpts(animation_opts=animation_opts),
                {"animationOpts": animation_opts},
            ):
                with self.subTest(expected=expected, init_opts=init_opts):
                    base = Timeline(init_opts=init_opts).options["baseOption"]
                    self.assertEqual(
                        expected, {key: base[key] for key in default if key in base}
                    )

    def test_timeline_animation_opts_of_copied_init_opts(self):
        def animation(init_opts):
            base = json.loads(Timeline(init_opts=init_opts).dump_options())["baseOption"]
            return base.get("animation"), base.get("animationDurationUpdate")

        copies = [
            lambda init_opts: init_opts,
            copy.copy,
            copy.deepcopy,
            lambda init_opts: pickle.loads(pickle.dumps(init_opts)),
            lambda init_opts: copy.deepcopy(init_opts.opts),
        ]
        for make_copy in copies:
            omitted = make_copy(opts.InitOpts(renderer="svg"))
            self.assertEqual((None, None), animation(omitted))
            for animation_opts, expected in (
                (opts.AnimationOpts(), (True, 300)),
                (opts.AnimationOpts(animation=False), (False, 300)),
                ({"animation": False}, (False, None)),
            ):
                given = make_copy(opts.InitOpts(animation_opts=animation_opts))
                self.assertEqual(expected, animation(given))

        # A copy can be changed afterwards
        changed = copy.deepcopy(opts.InitOpts())
        changed.opts["animationOpts"].opts["animation"] = False
        self.assertEqual((False, 300), animation(changed))
        self.assertEqual((None, None), animation(opts.InitOpts()))

        # The other charts keep their defaults
        chart = Bar(init_opts=copy.deepcopy(opts.InitOpts()))
        self.assertEqual(300, chart.options["animationDurationUpdate"])

    def test_timeline_background_of_each_frame(self):
        cases = [
            # timeline, theme, charts, shown in the frames 0, 1, 2 and then 0 again
            ("#eee", "white", [None, "#f00", None], ["#eee", "#f00", "#eee", "#eee"]),
            ("#eee", "dark", [None, "#f00", None], ["#eee", "#f00", "#eee", "#eee"]),
            ("#eee", "white", ["#f00", None, "#00f"], ["#f00", "#eee", "#00f", "#f00"]),
            (
                "#eee",
                "white",
                [None, "transparent", None],
                ["#eee", "transparent", "#eee", "#eee"],
            ),
            (
                None,
                "white",
                [None, "#f00", None],
                ["transparent", "#f00", "transparent", "transparent"],
            ),
            # The background of the theme isn't known
            (None, "dark", [None, "#f00", None], [None, "#f00", "#f00", "#f00"]),
            ("#eee", "white", [None, None, None], ["#eee"] * 4),
            (None, "white", [None, None, None], [None] * 4),
        ]
        for color, theme, colors, shown in cases:
            with self.subTest(color=color, theme=theme, colors=colors):
                timeline = Timeline(init_opts=opts.InitOpts(bg_color=color, theme=theme))
                for i, bg_color in enumerate(colors):
                    chart = Bar(init_opts=opts.InitOpts(bg_color=bg_color))
                    timeline.add(chart.add_xaxis(["a"]).add_yaxis("s", [1]), str(i))
                self.assertEqual(shown, shown_backgrounds(timeline, [0, 1, 2, 0]))
                # Only the rendered options change
                self.assertEqual(
                    colors, [f["backgroundColor"] for f in timeline.options["options"]]
                )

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

    @staticmethod
    def _dataset_bar(rows, dataset_id=None, reference=None, index=None):
        bar = Bar()
        if rows is not None or dataset_id is not None:
            source = None if rows is None else [["p", "v"], *rows]
            bar.add_dataset(source=source)
        bar.add_yaxis("s", None, dataset_index=index)
        if dataset_id is not None:
            bar.options["dataset"][0]["id"] = dataset_id
        if reference is not None:
            bar.options["series"][0]["datasetId"] = reference
        return bar

    @staticmethod
    def _dataset_grid(first, second):
        return (
            Grid()
            .add(first, opts.GridOpts(pos_right="60%"))
            .add(second, opts.GridOpts(pos_left="50%"))
        )

    def _assert_frame_rows(self, charts, expected):
        """Check the rows of each series, in every frame of the output."""
        tl = Timeline()
        for i, chart in enumerate(charts):
            tl.add(chart, str(i))
        options = json.loads(tl.dump_options())
        base = options["baseOption"]
        self.assertEqual(base["timeline"]["replaceMerge"], ["dataset", "series"])
        # Otherwise the first frame would start with series of the last one
        self.assertEqual(base["series"], [])
        self.assertNotIn("dataset", base)
        actual = []
        for frame in options["options"]:
            # An ID could keep a dataset at its position in the previous frame
            self.assertTrue(all("id" not in item for item in frame["dataset"]))
            self.assertTrue(all("datasetId" not in item for item in frame["series"]))
            actual.append(
                [
                    frame["dataset"][item.get("datasetIndex", 0)]["source"][1:]
                    for item in frame["series"]
                ]
            )
        self.assertEqual(actual, expected)
        return tl

    def test_timeline_keeps_shared_and_local_datasets_apart(self):
        bar, grid = self._dataset_bar, self._dataset_grid
        a, b, c = [["a", 5], ["b", 6]], [["a", 50]], [["a", 100], ["b", 200]]

        def shared():
            return grid(bar(a, "x", "x"), bar(None, "y", "x"))

        def local():
            return grid(bar(c, "x", "x"), bar(b, "x", "x"))

        # The last frame returns to the first chart
        self._assert_frame_rows(
            [shared(), local(), shared()], [[a, a], [c, b], [a, a]]
        )
        self._assert_frame_rows([local(), shared()], [[c, b], [a, a]])

    def test_timeline_with_different_dataset_ids(self):
        bar, grid = self._dataset_bar, self._dataset_grid
        a, b, c = [["a", 5]], [["a", 50]], [["a", 100]]
        self._assert_frame_rows(
            [
                grid(bar(a, "x", "x"), bar(b, "y", "y")),
                grid(bar(c, "p", "p"), bar(a, "q", "q")),
                # The IDs of the first frame in another order, used by index
                grid(bar(b, "y"), bar(c, "x")),
            ],
            [[a, b], [c, a], [b, c]],
        )
        self._assert_frame_rows(
            [bar(a, 7, "7"), bar(b), bar(c, "z", "z")], [[a], [b], [c]]
        )

    def test_timeline_resets_the_dataset_of_a_series_with_the_same_id(self):
        a, b, c = [["a", 5]], [["a", 50]], [["a", 100]]

        def first():
            chart = self._dataset_bar(c, "unused", index=1)
            chart.add_dataset(source=[["p", "v"], *a])
            chart.options["dataset"][1]["id"] = "shared"
            chart.options["series"][0]["id"] = "stable"
            return chart

        second = self._dataset_bar(b, "shared")
        second.options["series"][0]["id"] = "stable"
        tl = self._assert_frame_rows([first(), second, first()], [[a], [b], [a]])
        indices = [
            frame["series"][0]["datasetIndex"]
            for frame in json.loads(tl.dump_options())["options"]
        ]
        self.assertEqual(indices, [1, 0, 1])

    def test_timeline_adds_no_dataset_index_to_other_series(self):
        with_data = Bar().add_xaxis(["a"]).add_yaxis("s", [1], dataset_index=None)
        with_data.add_dataset(source=[["p", "v"], ["a", 2]])
        unknown = self._dataset_bar([["a", 5]], "x", "unknown")
        tl = Timeline().add(with_data, "first").add(unknown, "second")
        frames = json.loads(tl.dump_options())["options"]
        self.assertNotIn("datasetIndex", frames[0]["series"][0])
        self.assertNotIn("datasetIndex", frames[1]["series"][0])
        self.assertEqual(frames[1]["series"][0]["datasetId"], "unknown")

    def test_timeline_replaces_datasets_with_transforms(self):
        def get_chart(rows, dataset_id, limit):
            chart = self._dataset_bar(rows, dataset_id).add_dataset(
                from_dataset_id=dataset_id,
                transform={
                    "type": "filter",
                    "config": {"dimension": "v", ">": limit},
                },
            )
            chart.options["dataset"][1]["id"] = dataset_id + "-filter"
            chart.options["series"][0]["datasetId"] = dataset_id + "-filter"
            return chart

        charts = [get_chart([["a", 5]], "x", 1), get_chart([["a", 50]], "y", 10)]
        tl = Timeline().add(charts[0], "first").add(charts[1], "second")
        for frame in json.loads(tl.dump_options())["options"]:
            self.assertEqual(frame["dataset"][1]["fromDatasetIndex"], 0)
            self.assertNotIn("fromDatasetId", frame["dataset"][1])
            self.assertEqual(frame["series"][0]["datasetIndex"], 1)
        # Only the output changes, a chart can still be used elsewhere
        self.assertEqual(charts[0].options["series"][0]["datasetId"], "x-filter")
        self.assertEqual(charts[0].options["dataset"][0]["id"], "x")

    def test_timeline_keeps_datasets_with_the_same_structure(self):
        tl = Timeline()
        for value in (5, 50):
            tl.add(self._dataset_bar([["a", value]], "x", "x"), str(value))
        options = json.loads(tl.dump_options())
        self.assertNotIn("replaceMerge", options["baseOption"]["timeline"])
        for frame in options["options"]:
            self.assertEqual(frame["dataset"][0]["id"], "x")
            self.assertEqual(frame["series"][0]["datasetId"], "x")

    def test_timeline_adds_datasets_to_custom_replacements(self):
        for custom in ("legend", ["legend"]):
            with self.subTest(custom=custom):
                tl = Timeline()
                tl.options["baseOption"]["timeline"]["replaceMerge"] = custom
                tl.add(self._dataset_bar([["a", 5]], "x", "x"), "first")
                tl.add(self._dataset_bar([["a", 50]], "y", "y"), "second")
                tl.add(self._dataset_bar([["a", 7]], "z", "z"), "third")
                self.assertEqual(
                    tl.options["baseOption"]["timeline"]["replaceMerge"],
                    ["legend", "dataset", "series"],
                )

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

    def test_timeline_keeps_chart_components(self):
        components = {
            "axisPointer": opts.AxisPointerOpts(link=[{"xAxisIndex": "all"}]),
            "brush": opts.BrushOpts(tool_box=["rect"]),
            "geo3D": {"map": "china"},
            "globe": {"globeRadius": 100},
        }
        timeline = Timeline()
        for year in ("2025", "2026"):
            bar = Bar().add_xaxis(["a"]).add_yaxis("s", [1])
            bar.options.update(components)
            timeline.add(bar, year)
        for frame in timeline.options["options"]:
            for key, component in components.items():
                self.assertEqual(component, frame[key])

    def test_timeline_shows_components_in_their_own_frame_only(self):
        def bar(**components):
            chart = Bar().add_xaxis(["a", "b"]).add_yaxis("s", [1, 2])
            chart.options.update(components)
            return chart

        charts = {
            "plain": bar(),
            "axisPointer": bar(
                axisPointer=opts.AxisPointerOpts(link=[{"xAxisIndex": "all"}])
            ),
            "axisPointer without link": bar(axisPointer=opts.AxisPointerOpts()),
            "brush": bar(brush=opts.BrushOpts(tool_box=["rect"])),
            "geo3D": bar(geo3D={"map": "china"}),
            "globe": bar(globe={"globeRadius": 100}),
        }
        names = ["geo3D", "globe", "axisPointer", "brush"]
        alone = {
            name: merge_like_echarts({}, [json.loads(chart.dump_options())])
            for name, chart in charts.items()
        }
        for first in charts:
            for second in charts:
                timeline = Timeline().add(charts[first], "1").add(charts[second], "2")
                timeline.add(charts[first], "3")
                options = json.loads(timeline.dump_options())
                order = [first, second, first, first]
                for end in range(1, 5):
                    with self.subTest(first=first, second=second, end=end):
                        frames = [options["options"][i] for i in (0, 1, 2, 0)[:end]]
                        shown = merge_like_echarts(options["baseOption"], frames)
                        for name in names:
                            self.assertEqual(alone[order[end - 1]][name], shown[name])

    def test_timeline_replaces_nothing_for_components_with_other_values(self):
        timeline = Timeline()
        for name in ("china", "world"):
            chart = Bar().add_xaxis(["a"]).add_yaxis("s", [1])
            chart.options.update(geo3D={"map": name}, brush=opts.BrushOpts())
            timeline.add(chart, name)
        base = timeline.options["baseOption"]
        self.assertNotIn("replaceMerge", base["timeline"])

    def test_timeline_hides_only_the_brush_buttons(self):
        def bar(brush=None, toolbox=None):
            chart = Bar().add_xaxis(["a"]).add_yaxis("s", [1])
            return chart.set_global_opts(brush_opts=brush, toolbox_opts=toolbox)

        own_button = {"feature": {"brush": {"type": ["clear"]}}}
        charts = [
            bar(brush=opts.BrushOpts(tool_box=["rect"])),
            bar(),
            bar(toolbox=opts.ToolboxOpts()),
            bar(toolbox={"feature": {"restore": {}}}),
            bar(toolbox=own_button),
        ]
        timeline = Timeline()
        for i, chart in enumerate(charts):
            timeline.add(chart, str(i))
        dumped = timeline.dump_options()
        frames = json.loads(dumped)["options"]

        self.assertNotIn("toolbox", frames[0])
        self.assertEqual({"feature": {"brush": {"type": []}}}, frames[1]["toolbox"])
        expected = json.loads(charts[2].dump_options())["toolbox"]
        expected["feature"]["brush"] = {"type": []}
        self.assertEqual(expected, frames[2]["toolbox"])
        self.assertEqual(
            {"restore": {}, "brush": {"type": []}}, frames[3]["toolbox"]["feature"]
        )
        self.assertEqual(own_button, frames[4]["toolbox"])
        # The options of the charts don't change
        self.assertEqual(dumped, timeline.dump_options())
        self.assertIsNone(charts[1].options["toolbox"])

        # Without any brush, the toolboxes stay as they are
        frames = json.loads(
            Timeline().add(charts[1], "1").add(charts[3], "2").dump_options()
        )["options"]
        self.assertNotIn("toolbox", frames[0])
        self.assertEqual({"restore": {}}, frames[1]["toolbox"]["feature"])

    def test_timeline_hides_the_brush_buttons_for_an_empty_list(self):
        def bar(brush, toolbox=None):
            chart = Bar().add_xaxis(["a"]).add_yaxis("s", [1])
            return chart.set_global_opts(brush_opts=brush, toolbox_opts=toolbox)

        own_button = {"feature": {"brush": {"type": ["clear"]}}}
        hidden = {"feature": {"brush": {"type": []}}}
        for empty in ([], ()):
            with self.subTest(empty=empty):
                timeline = Timeline().add(bar(opts.BrushOpts(tool_box=["rect"])), "0")
                timeline.add(bar(empty), "1").add(bar(empty, own_button), "2")
                frames = json.loads(timeline.dump_options())["options"]
                self.assertNotIn("toolbox", frames[0])
                self.assertEqual(hidden, frames[1]["toolbox"])
                self.assertEqual(own_button, frames[2]["toolbox"])

    def test_timeline_hides_the_brush_buttons_of_each_toolbox(self):
        def bar(brush=None, toolbox=None):
            chart = Bar().add_xaxis(["a"]).add_yaxis("s", [1])
            return chart.set_global_opts(brush_opts=brush, toolbox_opts=toolbox)

        save = {"show": True, "feature": {"saveAsImage": {"show": True}}}
        restore = {"id": "r", "show": True, "feature": {"restore": {"show": True}}}
        own_button = {"feature": {"brush": {"type": ["clear"]}, "dataZoom": {}}}
        hidden = {"brush": {"type": []}}
        for toolboxes in (
            [save, restore, own_button],
            (opts.ToolboxOpts(feature=save["feature"]), restore, own_button),
        ):
            with self.subTest(type=type(toolboxes).__name__):
                timeline = Timeline().add(bar(brush=opts.BrushOpts()), "0")
                timeline.add(bar(toolbox=toolboxes), "1").add(bar(toolbox=[]), "2")
                frames = json.loads(timeline.dump_options())["options"]
                first, second, third = frames[1]["toolbox"]
                self.assertEqual({**save["feature"], **hidden}, first["feature"])
                self.assertTrue(first["show"])
                self.assertEqual(
                    {**restore, "feature": {**restore["feature"], **hidden}}, second
                )
                self.assertEqual(own_button, third)
                self.assertEqual({"feature": hidden}, frames[2]["toolbox"])
                # The options of the chart don't change
                self.assertNotIn("brush", save["feature"])

    def test_timeline_keeps_a_toolbox_written_as_js_code(self):
        def bar(brush=None, toolbox=None):
            chart = Bar().add_xaxis(["a"]).add_yaxis("s", [1])
            return chart.set_global_opts(brush_opts=brush, toolbox_opts=toolbox)

        feature = JsCode("({restore:{show:true}})")
        restore = {"feature": {"restore": {}}}
        hidden = {"feature": {"restore": {}, "brush": {"type": []}}}
        for toolbox, expected in (
            ({"show": True, "feature": feature}, {"show": True, "feature": feature}),
            (JsCode("({show:true})"), JsCode("({show:true})")),
            ([restore, JsCode("({show:true})")], [hidden, JsCode("({show:true})")]),
        ):
            with self.subTest(toolbox=toolbox):
                chart = bar(toolbox=toolbox)
                timeline = Timeline().add(bar(brush=opts.BrushOpts()), "0")
                frame = timeline.add(chart, "1").get_options()["options"][1]
                self.assertEqual(
                    json.dumps(expected, default=vars),
                    json.dumps(frame["toolbox"], default=vars),
                )
                self.assertIn("show:true", timeline.dump_options())

    def test_timeline_replaces_lists_of_components(self):
        def bar(brush=None):
            chart = Bar().add_xaxis(["a"]).add_yaxis("s", [1])
            chart.options.update(brush=brush)
            return chart

        a, b, c = ({"id": key, "brushType": "rect", "xAxisIndex": 0} for key in "abc")
        plain = {"brushType": "rect"}
        for first, second in (
            ([a, b], [c]),
            ([a, b], [a]),
            ([a], [b]),
            ([a, b], c),
            ([a, b], None),
            ([plain, plain], [plain]),
            ([plain], [a]),
        ):
            for charts in ((first, second), (second, first)):
                with self.subTest(charts=charts):
                    timeline = Timeline()
                    for i in (0, 1, 0):
                        timeline.add(bar(charts[i]), str(len(timeline._time_points)))
                    options = json.loads(timeline.dump_options())
                    frames = options["options"]
                    base = options["baseOption"]
                    self.assertEqual(["brush"], base["timeline"]["replaceMerge"])
                    for order in ((0,), (0, 1), (0, 1, 2), (0, 1, 2, 0)):
                        shown = merge_like_echarts(base, [frames[i] for i in order])
                        expected = charts[order[-1] % 2] or []
                        if isinstance(expected, dict):
                            expected = [expected]
                        self.assertEqual(expected, shown["brush"])

        # The same components stay, also as a single one instead of a list
        for first, second in (([a, b], [a, b]), ([a], a), ([plain], plain)):
            timeline = Timeline().add(bar(first), "0").add(bar(second), "1")
            self.assertNotIn("replaceMerge", timeline.options["baseOption"]["timeline"])

    def test_timeline_merges_a_brush_with_the_same_id(self):
        def bar(**brush):
            chart = Bar().add_xaxis(["a"]).add_yaxis("s", [1])
            chart.options.update(brush=brush)
            return chart

        def shown_brush(first: dict, second: dict) -> dict:
            timeline = Timeline().add(bar(**first), "0").add(bar(**second), "1")
            options = json.loads(timeline.dump_options())
            self.assertEqual(
                ["brush"], options["baseOption"]["timeline"]["replaceMerge"]
            )
            return merge_like_echarts(options["baseOption"], options["options"])["brush"]

        linked = {"id": "a", "brushLink": "all"}
        # The same ID means the same component, which keeps the other options
        self.assertEqual([linked], shown_brush(linked, {"id": "a"}))
        self.assertEqual([{"id": "b"}], shown_brush(linked, {"id": "b"}))
        self.assertEqual(
            [{"brushMode": "single"}],
            shown_brush({"brushLink": "all"}, {"brushMode": "single"}),
        )

    def test_timeline_map3d(self):
        chart = Map3D().add_schema(maptype="china").add("s", [("a", 1)])
        frame = Timeline().add(chart, "2026").options["options"][0]
        self.assertEqual(chart.options["geo3D"], frame["geo3D"])


def _custom_map(size: int = 1) -> dict:
    return {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "properties": {"name": "a"},
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [[[0, 0], [size, 0], [size, size], [0, 0]]],
                },
            }
        ],
    }


def _registered_maps(content: str) -> list:
    """The arguments of registerMap(), which has to come before init()"""
    before_init = content.split("echarts.init(")[0]
    assert content.count("registerMap(") == before_init.count("registerMap(")
    return [
        json.loads(f"[{arguments}]")
        for arguments in re.findall(r"registerMap\((.+)\);", before_init)
    ]


class TestTimelineCustomMaps(unittest.TestCase):
    @staticmethod
    def _map(name: str, geo_json: dict) -> Map:
        return Map().add_geo_json(geo_json).add("", [("a", 1)], name)

    def test_timeline_registers_custom_maps(self):
        first, second = _custom_map(1), _custom_map(2)
        timeline = (
            Timeline()
            .add(self._map("first", first), "1")
            .add(self._map("second", second), "2")
            .add(self._map("first", _custom_map(1)), "3")
            .add(Map().add("", [("a", 1)], "china"), "4")
        )
        expected = [["first", first], ["second", second]]

        for _ in range(2):
            self.assertEqual(_registered_maps(timeline.render_embed()), expected)

        for notebook_type in (NotebookType.JUPYTER_NOTEBOOK, NotebookType.JUPYTER_LAB):
            with self.subTest(notebook_type=notebook_type), patch.object(
                CurrentConfig, "NOTEBOOK_TYPE", notebook_type
            ):
                content = timeline.render_notebook().data
                self.assertEqual(_registered_maps(content), expected)

    def test_timeline_registers_custom_maps_of_grid(self):
        geo_json = _custom_map()
        geo = Geo().add_geo_json(geo_json).add_schema(maptype="custom")
        grid = Grid().add(geo, grid_opts=opts.GridOpts())

        timeline = Timeline().add(grid, "1").add(grid, "2")

        self.assertEqual(
            _registered_maps(timeline.render_embed()), [["custom", geo_json]]
        )

    def test_timeline_registers_equal_custom_maps_once(self):
        geo_json = _custom_map()
        reordered = dict(reversed(list(geo_json.items())))
        floats = _custom_map(1.0)
        with_nan, with_nan_reordered = (
            {**item, "bbox": [math.nan]} for item in (geo_json, reordered)
        )
        for equal in ((geo_json, reordered, floats), (with_nan, with_nan_reordered)):
            with self.subTest(equal=equal):
                timeline = Timeline()
                for index, item in enumerate(equal):
                    timeline.add(self._map("custom", item), str(index))

                self.assertEqual(len(_registered_maps(timeline.render_embed())), 1)

    def test_timeline_keeps_custom_maps_as_they_were_added(self):
        geo_json = _custom_map()
        timeline = Timeline().add(self._map("custom", geo_json), "1")

        geo_json["features"].clear()

        self.assertEqual(
            _registered_maps(timeline.render_embed()), [["custom", _custom_map()]]
        )
        with self.assertRaisesRegex(ValueError, "custom"):
            timeline.add(self._map("custom", geo_json), "2")

    def test_timeline_refuses_custom_map_with_the_name_of_another_map(self):
        def built_in(name: str) -> Map:
            return Map().add("", [("a", 1)], name)

        def grid(name: str) -> Grid:
            geo = Geo().add_schema(maptype=name)
            return Grid().add(geo, grid_opts=opts.GridOpts())

        def three_d(name: str) -> Map3D:
            return Map3D().add_schema(maptype=name)

        def three_d_series(name: str) -> Map3D:
            chart = Map3D().add_schema(maptype="world")
            return chart.add("", [("a", [1, 2, 3])], maptype=name)

        def globe(name: str) -> MapGlobe:
            return MapGlobe().add_schema(maptype=name).add("", [("a", 1)], name)

        def two_series(name: str) -> Map:
            return built_in(name).add("", [("a", 1)], "world")

        def switched(name: str) -> Geo:
            return Geo().add_schema(maptype="world").add_schema(maptype=name)

        def custom(name: str) -> Map:
            return self._map(name, _custom_map())

        # The names of registered files are up to the user
        files = ["my-map", "echarts-my-map", "themes/my-map"]
        for name, first, second in (
            ("china", built_in, custom),
            ("china", custom, built_in),
            ("china", grid, custom),
            ("china", three_d, custom),
            ("china", three_d_series, custom),
            ("china", globe, custom),
            ("china", two_series, custom),
            ("china", switched, custom),
            ("china", custom, switched),
            *((file, built_in, custom) for file in files),
            *((file, custom, grid) for file in files),
            ("roma", built_in, custom),
            ("from register_url", built_in, custom),
        ):
            with self.subTest(name=name, first=first, second=second), patch.dict(
                FILENAMES, {file: [file, "js"] for file in (*files, "roma")}
            ), patch.dict(
                EXTRA, {"https://a.b/": {"from register_url": ["my-map", "js"]}}
            ):
                timeline = Timeline().add(first(name), "1")

                with self.assertRaisesRegex(ValueError, name):
                    timeline.add(second(name), "2")

                self.assertEqual(len(timeline.options["options"]), 1)

    def test_timeline_accepts_custom_map_with_the_name_of_a_replaced_map(self):
        for chart in (Geo(), Map3D()):
            for name in ("china", "world"):
                chart.add_schema(maptype=name)
            geo = Geo().add_geo_json(_custom_map()).add_schema(maptype="china")
            for charts in ((chart, geo), (geo, chart)):
                with self.subTest(charts=[type(item) for item in charts]):
                    timeline = Timeline()
                    for index, item in enumerate(charts):
                        timeline.add(item, str(index))

                    self.assertEqual(
                        _registered_maps(timeline.render_embed()),
                        [["china", _custom_map()]],
                    )

    def test_timeline_checks_the_map_that_a_chart_had_when_it_was_added(self):
        geo = Geo().add_schema(maptype="china")
        timeline = Timeline().add(geo, "1")
        geo.add_schema(maptype="world")

        with self.assertRaisesRegex(ValueError, "china"):
            timeline.add(self._map("china", _custom_map()), "2")

    def test_timeline_accepts_custom_map_next_to_a_built_in_map(self):
        built_in = Map(opts.InitOpts(theme="roma")).add("", [("a", 1)], "china")
        built_in.render_embed()
        built_in.js_dependencies.add("my-plugin")
        # "china2" is similar to "china", "roma" is also a theme, and "my-plugin"
        # a file that isn't a map
        for name in ("china2", "roma", "my-plugin"):
            with self.subTest(name=name), patch.dict(
                FILENAMES, {"my-plugin": ["my-plugin", "js"]}
            ):
                timeline = (
                    Timeline()
                    .add(built_in, "1")
                    .add(self._map(name, _custom_map()), "2")
                )
                if name != "my-plugin":
                    timeline.add(Map().add("", [("a", 1)], name), "3")

                self.assertEqual(
                    _registered_maps(timeline.render_embed()), [[name, _custom_map()]]
                )

    def test_timeline_refuses_two_custom_maps_with_the_same_name(self):
        timeline = Timeline().add(self._map("custom", _custom_map(1)), "1")

        with self.assertRaisesRegex(ValueError, "custom"):
            timeline.add(self._map("custom", _custom_map(2)), "2")

        self.assertEqual(len(timeline.options["options"]), 1)

    def test_timeline_split_area_style_stays_in_its_frame(self):
        def get_timeline(*styles):
            tl = Timeline()
            for i, style in enumerate(styles):
                split_area = opts.SplitAreaOpts(**style)
                bar = Bar().add_xaxis(["a", "b"]).add_yaxis("", [1, 2])
                bar.set_global_opts(yaxis_opts=opts.AxisOpts(splitarea_opts=split_area))
                tl.add(bar, str(i))
            return tl.options.get("baseOption")

        hidden = {"areastyle_opts": opts.AreaStyleOpts(opacity=0, color=["red"])}
        half = {"areastyle_opts": opts.AreaStyleOpts(opacity=0.5, color=["blue"])}
        # ECharts would merge the style into the frame that leaves it to the theme
        for styles in (({}, hidden), (hidden, {}), ({}, half)):
            with self.subTest(styles=styles):
                base = get_timeline(*styles)
                self.assertEqual(base["timeline"].get("replaceMerge"), ["yAxis"])
                self.assertNotIn("yAxis", base)
        for styles in (({}, {}), (hidden, half)):
            with self.subTest(styles=styles):
                base = get_timeline(*styles)
                self.assertNotIn("replaceMerge", base["timeline"])
                self.assertIn("yAxis", base)

    def test_timeline_split_area_style_of_axes_with_the_same_id(self):
        # ECharts merges these, so the ID has to stay and the style has to be given
        half = opts.AreaStyleOpts(opacity=0.5, color=["red"])
        tl = Timeline()
        for i, style in enumerate(({}, {"areastyle_opts": half}, {})):
            split_area = opts.SplitAreaOpts(**style)
            bar = Bar().add_xaxis(["a", "b"]).add_yaxis("", [1, 2])
            bar.set_global_opts(yaxis_opts=opts.AxisOpts(splitarea_opts=split_area))
            bar.options["yAxis"][0]["id"] = "axis"
            tl.add(bar, str(i))
        options = json.loads(tl.dump_options_with_quotes())
        timeline = options["baseOption"]["timeline"]
        self.assertEqual(timeline["replaceMerge"], ["yAxis"])
        axes = [frame["yAxis"][0] for frame in options["options"]]
        self.assertEqual([axis["id"] for axis in axes], ["axis"] * 3)
        styles = [axis["splitArea"].get("areaStyle", {}) for axis in axes]
        self.assertEqual([style.get("opacity") for style in styles], [None, 0.5, None])
