import json
import unittest
from itertools import permutations
from unittest.mock import patch

import numpy as np

from pyecharts import options as opts
from pyecharts.charts import Bar, EffectScatter, Grid, Line, Scatter, Timeline
from pyecharts.charts.basic_charts.scatter import _same_data
from pyecharts.commons.utils import find_axis_index


class TestLineChart(unittest.TestCase):
    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_line_base(self, fake_writer):
        c = (
            Line()
            .add_xaxis(["A", "B", "C"])
            .add_yaxis("series0", [1, 2, 4])
            .add_yaxis("series1", [2, 3, 6])
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertEqual(c.theme, "white")
        self.assertEqual(c.renderer, "canvas")

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_line_with_emphasis(self, fake_writer):
        c = (
            Line()
            .add_xaxis(["A", "B", "C"])
            .add_yaxis("series0", [1, 2, 4], emphasis_opts=opts.EmphasisOpts())
            .add_yaxis("series1", [2, 3, 6], emphasis_opts=opts.EmphasisOpts())
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertEqual(c.theme, "white")
        self.assertEqual(c.renderer, "canvas")
        self.assertIn("emphasis", content)

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_line_item_base(self, fake_writer):
        x_axis = ["A", "B", "C"]
        y_axis_0 = [1, 2, 4]
        line_item_0 = [
            opts.LineItem(name=d[0], value=d[1]) for d in list(zip(x_axis, y_axis_0))
        ]
        y_axis_1 = [2, 3, 6]
        line_item_1 = [
            opts.LineItem(name=d[0], value=d[1]) for d in list(zip(x_axis, y_axis_1))
        ]

        c = (
            Line()
            .add_xaxis(x_axis)
            .add_yaxis("series0", line_item_0)
            .add_yaxis("series1", line_item_1)
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertEqual(c.theme, "white")
        self.assertEqual(c.renderer, "canvas")

    def test_line_dict_values_on_numeric_axis(self):
        points = [{"value": 2, "status": "ready"}, {"value": 0, "status": "sold"}]
        chart = (
            Line()
            .add_xaxis([1, 2.2])
            .add_yaxis("stock", points)
            .set_global_opts(xaxis_opts=opts.AxisOpts(type_="value"))
        )
        self.assertEqual(
            chart.get_options()["series"][0]["data"],
            [
                {"value": [1, 2], "status": "ready"},
                {"value": [2.2, 0], "status": "sold"},
            ],
        )
        self.assertEqual([point["value"] for point in points], [2, 0])

    def test_line_mixed_items_on_numeric_axis(self):
        item = opts.LineItem(name="two", value=2, symbol="triangle")
        explicit = opts.LineItem(name="four", value=[12, 4])
        chart = (
            Line()
            .add_xaxis([1, 2.2, 6.5, 9])
            .add_yaxis("series", [1, item, {"value": 3}, explicit])
            .set_global_opts(xaxis_opts=opts.AxisOpts(type_="value"))
        )
        data = json.loads(chart.dump_options())["series"][0]["data"]
        self.assertEqual(data[0], [1, 1])
        self.assertEqual(data[1]["value"], [2.2, 2])
        self.assertEqual(data[1]["name"], "two")
        self.assertEqual(data[1]["symbol"], "triangle")
        self.assertEqual(data[2]["value"], [6.5, 3])
        self.assertEqual(data[3]["value"], [12, 4])
        self.assertEqual(item.opts["value"], 2)

    def test_line_explicit_points_beyond_xaxis(self):
        first = opts.LineItem(name="one", value=1)
        second = {"value": (10, 2), "status": "ready"}
        last = opts.LineItem(name="three", value=[12, 3], symbol="triangle")
        points = [first, second, 4, last]
        chart = Line().add_xaxis([2.2]).add_yaxis("series", points)
        rows = json.loads(chart.dump_options())["series"][0]["data"]
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]["value"], [2.2, 1])
        self.assertEqual(rows[1], {"value": [10, 2], "status": "ready"})
        self.assertEqual(rows[2]["value"], [12, 3])
        self.assertEqual(rows[2]["name"], "three")
        self.assertEqual(rows[2]["symbol"], "triangle")
        self.assertEqual(first.opts["value"], 1)
        self.assertEqual(second["value"], (10, 2))
        self.assertEqual(last.opts["value"], [12, 3])

    def test_line_short_xaxis_skips_incomplete_points(self):
        points = [
            1,
            2,
            {"value": 3},
            opts.LineItem(value=4),
            {"value": []},
            opts.LineItem(value=[5]),
        ]
        chart = Line().add_xaxis([2.2]).add_yaxis("series", points)
        self.assertEqual(chart.get_options()["series"][0]["data"], [[2.2, 1]])

    def test_line_scalar_items_keep_implicit_positions(self):
        items = [opts.LineItem(name="one", value=1), opts.LineItem(name="two", value=2)]
        for chart in (Line(), Line().add_xaxis([2023, 2024])):
            chart.add_yaxis("series", items)
            self.assertEqual(chart.options["series"][0]["data"], items)

    def test_line_explicit_points_need_no_xaxis_data(self):
        points = [opts.LineItem(name="one", value=1), {"value": [3, 4]}]
        chart = Line().add_yaxis("series", points)
        self.assertEqual(chart.options["series"][0]["data"], points)

    def test_line_dict_on_secondary_axis(self):
        points = [1, {"value": 2, "status": "new"}, {"value": ["C", 3]}]
        chart = (
            Line()
            .add_xaxis(["first"])
            .extend_axis(
                xaxis={"type": "category", "id": "top"},
                xaxis_data=["A", "B", "C"],
            )
            .add_yaxis("series", points, xaxis_id="top")
        )
        self.assertEqual(
            chart.get_options()["series"][0]["data"],
            [["A", 1], {"value": ["B", 2], "status": "new"}, {"value": ["C", 3]}],
        )

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_set_global_opts(self, fake_writer):
        test_type, test_range = "test_type", [-10001, 10001]
        c = (
            Line()
            .set_global_opts(
                xaxis_opts=opts.AxisOpts(is_inverse=True),
                datazoom_opts=opts.DataZoomOpts(type_=test_type),
                visualmap_opts=opts.VisualMapOpts(type_="size", range_size=test_range),
            )
            .add_xaxis(["A", "B", "C"])
            .add_yaxis("series0", [1, 2, 4])
            .add_yaxis("series1", [2, 3, 6])
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertIn('"inverse": true', content)
        self.assertIn("test_type", content)
        self.assertIn("-10001", content)

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_data_label_none_animation_opts(self, fake_writer):
        c = (
            Line()
            .add_xaxis(["A", "B", "C"])
            .add_yaxis("series0", [1, 2, 4], is_hover_animation=False)
            .add_yaxis("series1", [2, 3, 6], is_hover_animation=False)
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertIn("hoverAnimation", content)

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_line_opts_with_zlevel_z(self, fake_writer):
        c = (
            Line()
            .add_xaxis(["A", "B", "C"])
            .add_yaxis("series0", [1, 2, 4])
            .add_yaxis("series1", [2, 3, 6], z_level=2, z=1)
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertIn("zlevel", content)
        self.assertIn("z", content)

    def test_line_dataset(self):
        c = (
            Line()
            .add_dataset(
                source=[
                    ["product", "2012", "2013", "2014", "2015", "2016", "2017"],
                    ["Milk Tea", 56.5, 82.1, 88.7, 70.1, 53.4, 85.1],
                    ["Matcha Latte", 51.1, 51.4, 55.1, 53.3, 73.8, 68.7],
                    ["Cheese Cocoa", 40.1, 62.2, 69.5, 36.4, 45.2, 32.5],
                    ["Walnut Brownie", 25.2, 37.1, 41.2, 18, 33.9, 49.1],
                ]
            )
            .add_yaxis(
                series_name="Milk Tea",
                y_axis=[],
                is_smooth=True,
                series_layout_by="row",
            )
            .add_yaxis(
                series_name="Matcha Latte",
                y_axis=[],
                is_smooth=True,
                series_layout_by="row",
            )
            .add_yaxis(
                series_name="Cheese Cocoa",
                y_axis=[],
                is_smooth=True,
                series_layout_by="row",
            )
            .add_yaxis(
                series_name="Walnut Brownie",
                y_axis=[],
                is_smooth=True,
                series_layout_by="row",
            )
            .set_global_opts(
                title_opts=opts.TitleOpts(title="Dataset Line Example"),
                xaxis_opts=opts.AxisOpts(type_="category"),
            )
        )
        self.assertEqual(c.options.get("series")[0].get("data"), None)

    def test_line_dataset_with_none_y_axis(self):
        """
        Issue #2428: y_axis=None 应明确表示使用外部 dataset，
        series 的 data 字段应为 None。
        """
        source = [
            ["product", "2012", "2013"],
            ["Milk Tea", 56.5, 82.1],
            ["Matcha Latte", 51.1, 51.4],
        ]
        c = (
            Line()
            .add_dataset(source=source)
            .add_yaxis(series_name="Milk Tea", y_axis=None, series_layout_by="row")
            .add_yaxis(series_name="Matcha Latte", y_axis=None, series_layout_by="row")
        )
        self.assertEqual(c.options.get("series")[0].get("data"), None)
        self.assertEqual(c.options.get("series")[1].get("data"), None)

    def test_line_multi_series_shared_dataset_via_grid(self):
        """
        Issue #2428: 多个 Series 共用 Grid 层面的 Dataset 时，
        各 series 的 data 应为 None，不应因 y_axis 判断而报错。
        """
        source = [
            ["product", "2012", "2013", "2014"],
            ["Milk Tea", 56.5, 82.1, 88.7],
            ["Matcha Latte", 51.1, 51.4, 55.1],
            ["Cheese Cocoa", 40.1, 62.2, 69.5],
        ]

        # line1 持有 dataset，line2/line3 通过 y_axis=None 声明使用外部 dataset
        line1 = (
            Line()
            .add_dataset(source=source)
            .add_yaxis(series_name="Milk Tea", y_axis=None, series_layout_by="row")
        )
        line2 = (
            Line()
            .add_yaxis(series_name="Matcha Latte", y_axis=None, series_layout_by="row")
        )
        line3 = (
            Line()
            .add_yaxis(series_name="Cheese Cocoa", y_axis=None, series_layout_by="row")
        )

        # line1 自带 dataset，series data 应为 None
        self.assertEqual(line1.options.get("series")[0].get("data"), None)
        # line2/line3 无 chart 级 dataset，但 y_axis=None 仍应使 data=None
        self.assertEqual(line2.options.get("series")[0].get("data"), None)
        self.assertEqual(line3.options.get("series")[0].get("data"), None)

    @staticmethod
    def _line_on_second_axis(**kwargs):
        return (
            Line()
            .add_xaxis(["A", "B"])
            .extend_axis(
                xaxis={"type": "category", "position": "top", "id": "top"},
                xaxis_data=["X", "Y", "Z"],
            )
            .add_yaxis("line", [3, 4, 5], xaxis_id="top", **kwargs)
        )

    def test_line_xaxis_id(self):
        series = self._line_on_second_axis().options["series"][0]
        self.assertEqual(series["data"], [["X", 3], ["Y", 4], ["Z", 5]])
        # The index of the first axis would take precedence over the id
        self.assertIsNone(series["xAxisIndex"])
        self.assertEqual(series["xAxisId"], "top")

    def test_line_unknown_xaxis_id(self):
        c = Line().add_xaxis(["A", "B"]).add_yaxis("line", [3, 4], xaxis_id="host")
        self.assertEqual(c.options["series"][0]["data"], [["A", 3], ["B", 4]])
        # ECharts can't draw an unknown ID, so the output uses the first axis
        charts = {
            "line": c,
            "grid": Grid().add(c, opts.GridOpts(), is_control_axis_index=True),
            "overlap": Bar().add_xaxis(["A", "B"]).overlap(c),
        }
        for name, chart in charts.items():
            with self.subTest(chart=name):
                self.assertEqual(chart.get_options()["series"][-1]["xAxisIndex"], 0)
                self.assertIn('"xAxisIndex": 0', chart.dump_options())
        frame = Timeline().add(c, "1").get_options()["options"][0]
        self.assertEqual(frame["series"][0]["xAxisIndex"], 0)
        # Rendering must not fix the axis: Overlap can still resolve the ID
        self.assertIsNone(c.options["series"][0]["xAxisIndex"])
        host = self._line_host().overlap(c).get_options()["series"][1]
        self.assertEqual(host["data"], [["H", 3], ["I", 4]])
        self.assertEqual(host["xAxisIndex"], 1)

    def test_line_known_xaxis_id_output(self):
        series = self._line_on_second_axis().get_options()["series"][0]
        self.assertEqual(series["xAxisIndex"], 1)
        self.assertEqual(series["data"], [["X", 3], ["Y", 4], ["Z", 5]])

    def test_xaxis_id_number_and_string(self):
        # ECharts matches a number with the same ID as a string
        labels, values = ["X", "Y", "Z"], [3, 4, 5]
        expected = [["X", 3], ["Y", 4], ["Z", 5]]
        for chart_type in (Line, Scatter, EffectScatter):
            for axis_id, xaxis_id in permutations((7, 7.0, "7", np.float32(7)), 2):
                names = {"axis_id": repr(axis_id), "xaxis_id": repr(xaxis_id)}
                with self.subTest(chart=chart_type.__name__, **names):
                    axis = {"xaxis": {"id": axis_id}, "xaxis_data": labels}
                    alone = chart_type().add_xaxis(["A", "B"]).extend_axis(**axis)
                    alone.add_yaxis("s", values, xaxis_id=xaxis_id)
                    guest = chart_type().add_xaxis(["A", "B"])
                    guest.add_yaxis("s", values, xaxis_id=xaxis_id)
                    host = Bar().add_xaxis(["A", "B"]).extend_axis(**axis)
                    host.add_yaxis("bar", [1, 2]).overlap(guest)
                    grid = Grid().add(host, opts.GridOpts(), is_control_axis_index=True)
                    for chart in (alone, host, grid):
                        series = chart.get_options()["series"][-1]
                        self.assertEqual(series["data"], expected)
                        if chart_type is Line:
                            self.assertEqual(series["xAxisIndex"], 1)

    def test_find_axis_index(self):
        axes = [None, {"id": "7.0"}, {"id": 1.5}, {"id": 7}, {}]
        ids = (("7.0", 1), (1.5, 2), ("1.5", 2), (7.0, 3), ("7", 3), ("8", None))
        for axis_id, index in ids + ((float("nan"), None), (float("inf"), None)):
            with self.subTest(axis_id=axis_id):
                self.assertEqual(find_axis_index(axes, axis_id), index)

    def test_line_xaxis_id_in_timeline(self):
        def line(**kwargs):
            axis = {"type": "category", "id": "top"}
            c = Line().add_xaxis(["A", "B"])
            c.extend_axis(xaxis=axis, xaxis_data=["X", "Y", "Z"])
            return c.add_yaxis("line", [3, 4, 5], **kwargs)

        # An index left out of one frame would be taken from another one
        second, first = [["X", 3], ["Y", 4], ["Z", 5]], [["A", 3], ["B", 4]]
        frames = [
            (line(xaxis_id="top"), 1, second),
            (line(xaxis_index=0), 0, first),
            (line(xaxis_id="unknown"), 0, first),
        ]
        for order in (frames, frames[::-1]):
            timeline = Timeline()
            for i, (chart, _, _) in enumerate(order):
                timeline.add(chart, str(i))
            output = timeline.get_options()
            for frame, (_, index, data) in zip(output["options"], order):
                self.assertEqual(frame["series"][0]["xAxisIndex"], index)
                self.assertEqual(frame["series"][0]["data"], data)
            base = output["baseOption"]["series"][0]
            self.assertEqual(base["xAxisIndex"], order[-1][1])

    @staticmethod
    def _line_host():
        return (
            Bar()
            .add_xaxis(["A", "B"])
            .extend_axis(xaxis={"id": "host"}, xaxis_data=["H", "I", "J"])
            .add_yaxis("bar", [1, 2])
        )

    def _compose_with_host(self, y_axis):
        line = Line().add_xaxis(["A", "B"]).add_yaxis("line", y_axis, xaxis_id="host")
        overlap = self._line_host().overlap(line)
        grid = Grid().add(overlap, opts.GridOpts(), is_control_axis_index=True)
        return [c.options["series"][1]["data"] for c in (overlap, grid)]

    def test_line_xaxis_id_numpy_nan(self):
        y_axis = [np.float32(3), np.float32("nan"), np.float32(5)]
        for data in self._compose_with_host(y_axis):
            self.assertEqual([row[0] for row in data], ["H", "I", "J"])
            self.assertEqual(data[2][1], 5)

    def test_line_xaxis_id_numpy_arrays(self):
        y_axis = [np.array([1, 2]), np.array([3, np.nan]), np.array([5, 6])]
        for data in self._compose_with_host(y_axis):
            self.assertEqual([row[0] for row in data], ["H", "I", "J"])

    def test_same_data_numpy(self):
        class Incomparable:
            def __eq__(self, other):
                raise ValueError

        for same, left, right in (
            (True, np.float32("nan"), np.float32("nan")),
            (True, float("nan"), float("nan")),
            (True, np.array([1, np.nan]), np.array([1, np.nan])),
            (True, (np.array([1]),), (np.array([1]),)),
            (False, np.float32(1), np.float32(2)),
            (False, np.float32("nan"), np.float32(1)),
            (False, np.float32(1), np.float64(1)),
            (False, np.array([1, 2]), np.array([1, 3])),
            (False, np.array([1, 2]), np.array([[1, 2]])),
            (False, np.array([1]), np.array([1.0])),
            (False, Incomparable(), Incomparable()),
        ):
            with self.subTest(left=left, right=right):
                self.assertIs(_same_data(left, right, same_nan=True), same)
        self.assertFalse(_same_data(np.float32("nan"), np.float32("nan")))

    def test_line_xaxis_id_in_grid(self):
        first = Bar().add_xaxis(["P", "Q"]).add_yaxis("bar", [1, 2])
        expected = {
            # Grid gives the series the first axis of the line chart
            False: [["A", 3], ["B", 4]],
            True: [["X", 3], ["Y", 4], ["Z", 5]],
        }
        for is_control, data in expected.items():
            with self.subTest(is_control_axis_index=is_control):
                line = self._line_on_second_axis(yaxis_index=1)
                grid = (
                    Grid()
                    .add(first, opts.GridOpts())
                    .add(line, opts.GridOpts(), is_control_axis_index=is_control)
                )
                self.assertEqual(grid.options["series"][1]["data"], data)
                # The line chart itself can still be used alone
                self.assertEqual(
                    line.options["series"][0]["data"], [["X", 3], ["Y", 4], ["Z", 5]]
                )

    def test_line_xaxis_id_preserves_item_labels_in_overlap_and_grid(self):
        item = opts.LineItem(name="middle", value=20)
        point = {"value": 10, "status": "ready"}
        for points in (
            [point, {"value": 20}, {"value": 30}],
            [point, item, 30],
            [point, item, {"value": [0, 30]}],
            [point, item, opts.LineItem(value=[0, 30])],
        ):
            with self.subTest(points=points):
                line = (
                    Line()
                    .add_xaxis(["A", "B", "C"])
                    .set_global_opts(xaxis_opts={"id": "main"})
                    .add_yaxis("line", points, xaxis_id="main")
                )
                host = (
                    Bar()
                    .add_xaxis(["C", "B", "A"])
                    .add_yaxis("bar", [1, 2, 3])
                    .set_global_opts(xaxis_opts={"id": "main"})
                    .overlap(line)
                )
                grid = Grid()
                grid.add(host, opts.GridOpts(), is_control_axis_index=True)
                for chart in (host, grid):
                    data = chart.options["series"][1]["data"]
                    self.assertEqual(data[0]["value"], ["A", 10])
                    self.assertEqual(data[1]["value"], ["B", 20])
                    original = line.options["series"][0]["data"]
                    if isinstance(data[2], opts.LineItem):
                        self.assertEqual(data[2].opts, original[2].opts)
                    else:
                        self.assertEqual(data[2], original[2])
                    data[0]["value"][1] = 99
                    self.assertEqual(original[0]["value"], ["A", 10])
                self.assertEqual(point["value"], 10)
                self.assertEqual(item.opts["value"], 20)

    def test_line_xaxis_id_rebinds_items_to_different_labels(self):
        style = opts.ItemStyleOpts(color="red")
        item = opts.LineItem(value=20, itemstyle_opts=style)
        for explicit in ({"value": ["I", 30]}, opts.LineItem(value=["I", 30])):
            with self.subTest(explicit=explicit):
                points = [{"value": 10}, item, explicit]
                line = (
                    Line()
                    .add_xaxis(["A", "B", "C"])
                    .add_yaxis("line", points, xaxis_id="host")
                )
                host = self._line_host().overlap(line)
                grid = Grid()
                grid.add(host, opts.GridOpts(), is_control_axis_index=True)
                for chart in (host, grid):
                    series = json.loads(chart.dump_options())["series"]
                    data = series[1]["data"]
                    self.assertEqual(
                        [row["value"] for row in data],
                        [["H", 10], ["I", 20], ["I", 30]],
                    )
                    self.assertEqual(data[1]["itemStyle"]["color"], "red")
                self.assertEqual(item.opts["value"], 20)

    def test_line_xaxis_id_overlap(self):
        host = (
            Bar()
            .add_xaxis(["A", "B"])
            .extend_axis(xaxis={"id": "host"}, xaxis_data=["H", "I", "J"])
            .add_yaxis("bar", [1, 2])
        )
        line = Line().add_xaxis(["A", "B"]).add_yaxis("line", [3, 4, 5], xaxis_id="host")
        series = host.overlap(line).options["series"]
        self.assertEqual(series[1]["data"], [["H", 3], ["I", 4], ["J", 5]])

    def test_line_xaxis_id_grid_keeps_edited_item_style(self):
        style = opts.ItemStyleOpts(color="red")
        points = [1, opts.LineItem(value=2, itemstyle_opts=style)]
        line = (
            Line()
            .add_xaxis(["X", "Y"])
            .extend_axis(xaxis={"id": "top"}, xaxis_data=["A", "B"])
            .add_yaxis("line", points, xaxis_id="top")
        )
        source = line.options["series"][0]["data"][1]["itemStyle"]
        source.update(color="green")
        bar = Bar().add_xaxis(["P"]).add_yaxis("bar", [1])
        grid = Grid().add(bar, opts.GridOpts()).add(line, opts.GridOpts())
        point = grid.options["series"][1]["data"][1]
        self.assertEqual(point["value"], ["B", 2])
        self.assertEqual(point["itemStyle"].get("color"), "green")
        point["itemStyle"].update(color="blue")
        self.assertEqual(source.get("color"), "green")
        self.assertEqual(style.get("color"), "red")

    def test_line_xaxis_id_isolates_explicit_points(self):
        points = [{"value": ["A", 10]}, opts.LineItem(value=["B", 20])]
        line = Line().add_xaxis(["A"]).add_yaxis("line", points, xaxis_id="main")
        bar = (
            Bar()
            .add_xaxis(["B", "A"])
            .add_yaxis("bar", [1, 2])
            .set_global_opts(xaxis_opts={"id": "main"})
        )
        grid = (
            Grid()
            .add(bar, opts.GridOpts())
            .add(line, opts.GridOpts(), is_control_axis_index=True)
        )
        for chart in (grid, bar.overlap(line)):
            first, second = chart.options["series"][-1]["data"]
            self.assertEqual(first["value"], ["A", 10])
            self.assertEqual(second.get("value"), ["B", 20])
            first["value"][1] = second.get("value")[1] = 0
        for source in (points, line.options["series"][0]["data"]):
            self.assertEqual(source[0]["value"], ["A", 10])
            self.assertEqual(source[1].get("value"), ["B", 20])

    def test_line_xaxis_id_keeps_edited_data_in_grid(self):
        line = self._line_on_second_axis()
        line.options["series"][0]["data"].pop()
        grid = Grid().add(line, opts.GridOpts(), is_control_axis_index=True)
        self.assertEqual(grid.options["series"][0]["data"], [["X", 3], ["Y", 4]])
