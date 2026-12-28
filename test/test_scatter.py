import json
import unittest
from unittest.mock import patch

from pyecharts import options as opts
from pyecharts.charts import Bar, Grid, Scatter
from pyecharts.charts.basic_charts import scatter as scatter_mod
from pyecharts.commons.utils import JsCode
from pyecharts.faker import Faker


class TestScatterChart(unittest.TestCase):
    def test_scatter_empty_series_with_xaxis(self):
        chart = (
            Scatter()
            .add_xaxis(["A", "B"])
            .add_yaxis("filtered", [])
            .add_yaxis("all", [1, 2])
        )
        series = json.loads(chart.dump_options())["series"]
        self.assertEqual(series[0]["data"], [])
        self.assertEqual(series[1]["data"], [["A", 1], ["B", 2]])

    def test_scatter_uses_selected_xaxis(self):
        chart = (
            Scatter()
            .add_xaxis([1, 2])
            .extend_axis(xaxis=opts.AxisOpts(), xaxis_data=[10, 20, 30])
            .add_yaxis("extended", [3, 4, 5], xaxis_index=1)
            .add_yaxis("default", [6, 7])
        )
        series = json.loads(chart.dump_options())["series"]
        self.assertEqual(series[0]["xAxisIndex"], 1)
        self.assertEqual(series[0]["data"], [[10, 3], [20, 4], [30, 5]])
        self.assertEqual(series[1]["data"], [[1, 6], [2, 7]])

    def test_scatter_extended_xaxis_by_id(self):
        chart = (
            Scatter()
            .add_xaxis([1])
            .extend_axis(xaxis={"id": 7}, xaxis_data=[10, 20])
            .add_yaxis("points", [[3, "a"], [4, "b"]], xaxis_id=7)
        )
        series = json.loads(chart.dump_options())["series"][0]
        self.assertEqual(series["data"], [[10, 3, "a"], [20, 4, "b"]])

    def test_scatter_empty_base_preserves_complete_points(self):
        for axis_type, labels in [("category", ["X", "Y"]), ("value", [10, 20])]:
            with self.subTest(axis_type=axis_type):
                points = [[labels[0], 3], [labels[1], 4]]
                scatter = (
                    Scatter()
                    .add_xaxis([])
                    .extend_axis(xaxis={"type": axis_type}, xaxis_data=labels)
                    .add_yaxis("points", points, xaxis_index=1)
                    .add_yaxis("scalars", [3, 4], xaxis_index=1)
                )
                grid = Grid().add(scatter, opts.GridOpts(), is_control_axis_index=True)
                for chart in (scatter, grid):
                    series = json.loads(chart.dump_options())["series"]
                    self.assertEqual(series[0]["data"], points)
                    self.assertEqual(series[1]["data"], points)

    def test_scatter_grid_automatic_index_after_xaxis_id(self):
        scatter = (
            Scatter()
            .add_xaxis(["A", "B"])
            .extend_axis(
                xaxis={"type": "category", "id": "target"}, xaxis_data=["X", "Y", "Z"]
            )
            .add_yaxis("points", [3, 4, 5], xaxis_id="target")
        )
        automatic = Grid().add(scatter, opts.GridOpts())
        series = json.loads(automatic.dump_options())["series"][0]
        self.assertEqual(series["xAxisIndex"], 0)
        self.assertEqual(series["data"], [["A", 3], ["B", 4]])

        manual = Grid().add(scatter, opts.GridOpts(), is_control_axis_index=True)
        for chart in (scatter, manual):
            series = json.loads(chart.dump_options())["series"][0]
            self.assertEqual(series["xAxisId"], "target")
            self.assertEqual(series["data"], [["X", 3], ["Y", 4], ["Z", 5]])

    def test_scatter_external_xaxis_index(self):
        chart = Scatter().add_xaxis([10, 20]).add_yaxis("grid", [3, 4], xaxis_index=2)
        series = json.loads(chart.dump_options())["series"][0]
        self.assertEqual(series["xAxisIndex"], 2)
        self.assertEqual(series["data"], [[10, 3], [20, 4]])

    def test_scatter_grid_uses_global_xaxis_indices(self):
        first = Bar().add_xaxis(["P", "Q"]).add_yaxis("first", [1, 2])
        scatter = (
            Scatter()
            .add_xaxis(["A", "B"])
            .extend_axis(
                xaxis={"type": "category", "position": "top"},
                xaxis_data=["X", "Y", "Z"],
            )
            .add_yaxis("base", [3, 4], xaxis_index=1, yaxis_index=1)
            .add_yaxis("extended", [5, 6, 7], xaxis_index=2, yaxis_index=1)
        )
        standalone = scatter.dump_options()
        grid = (
            Grid()
            .add(first, opts.GridOpts(pos_bottom="60%"))
            .add(scatter, opts.GridOpts(pos_top="60%"), is_control_axis_index=True)
        )
        series = json.loads(grid.dump_options())["series"]
        self.assertEqual(series[1]["xAxisIndex"], 1)
        self.assertEqual(series[1]["data"], [["A", 3], ["B", 4]])
        self.assertEqual(series[2]["xAxisIndex"], 2)
        self.assertEqual(series[2]["data"], [["X", 5], ["Y", 6], ["Z", 7]])
        automatic = Grid().add(scatter, opts.GridOpts())
        self.assertEqual(automatic.options["series"][0]["xAxisIndex"], 0)
        self.assertEqual(automatic.options["series"][0]["data"], [["A", 3], ["B", 4]])
        self.assertEqual(scatter.dump_options(), standalone)

    def test_scatter_grid_pairs_multidimensional_js_code(self):
        first = Bar().add_xaxis(["P", "Q"]).add_yaxis("first", [1, 2])
        scatter = (
            Scatter()
            .add_xaxis(["A", "B"])
            .extend_axis(
                xaxis={"type": "category", "position": "top"}, xaxis_data=["X", "Y"]
            )
            .add_yaxis(
                "points", [[3, JsCode("42")], [4, 43]], xaxis_index=1, yaxis_index=1
            )
        )
        grid = (
            Grid()
            .add(first, opts.GridOpts(pos_bottom="65%"))
            .add(scatter, opts.GridOpts(pos_top="60%"), is_control_axis_index=True)
        )
        series = json.loads(grid.dump_options())["series"]
        self.assertEqual(series[1]["data"], [["A", 3, 42], ["B", 4, 43]])

    def test_scatter_grid_counts_all_preceding_xaxes(self):
        first = (
            Bar()
            .add_xaxis(["P"])
            .extend_axis(xaxis=opts.AxisOpts(), xaxis_data=["Q"])
            .add_yaxis("first", [1])
        )
        scatter = (
            Scatter()
            .add_xaxis(["A"])
            .extend_axis(xaxis={"id": "top"}, xaxis_data=["X", "Y"])
            .add_yaxis("base", [2], xaxis_index=2, yaxis_index=1)
            .add_yaxis("extended", [3, 4], xaxis_index=3, yaxis_index=1)
            .add_yaxis("by id", [5, 6], xaxis_id="top", yaxis_index=1)
        )
        grid = (
            Grid()
            .add(first, opts.GridOpts())
            .add(scatter, opts.GridOpts(), is_control_axis_index=True)
        )
        series = json.loads(grid.dump_options())["series"]
        self.assertEqual(series[1]["data"], [["A", 2]])
        self.assertEqual(series[2]["data"], [["X", 3], ["Y", 4]])
        self.assertEqual(series[3]["data"], [["X", 5], ["Y", 6]])

    def test_scatter_grid_extended_axis_with_empty_base(self):
        first = Bar().add_xaxis(["P"]).add_yaxis("first", [1])
        scatter = (
            Scatter()
            .add_xaxis([])
            .extend_axis(xaxis=opts.AxisOpts(), xaxis_data=["X", "Y"])
            .add_yaxis("extended", [3, 4], xaxis_index=2, yaxis_index=1)
        )
        grid = (
            Grid()
            .add(first, opts.GridOpts())
            .add(scatter, opts.GridOpts(), is_control_axis_index=True)
        )
        self.assertEqual(grid.options["series"][1]["data"], [["X", 3], ["Y", 4]])

    def test_scatter_overlap_in_grid_uses_host_axis(self):
        first = Bar().add_xaxis(["P", "Q"]).add_yaxis("first", [1, 2])
        host = (
            Bar()
            .add_xaxis(["A", "B"])
            .extend_axis(
                xaxis={"type": "category", "position": "top"},
                xaxis_data=["X", "Y", "Z"],
            )
            .add_yaxis("host", [2, 4], xaxis_index=1, yaxis_index=1)
        )
        child = (
            Scatter()
            .add_xaxis(["A", "B"])
            .extend_axis(xaxis=opts.AxisOpts(), xaxis_data=["X", "Y", "Z"])
            .add_yaxis("overlapped", [3, 4], xaxis_index=1, yaxis_index=1)
        )
        standalone = child.dump_options()
        host.overlap(child)
        overlapped = host.dump_options()
        grid = (
            Grid()
            .add(first, opts.GridOpts(pos_bottom="65%"))
            .add(host, opts.GridOpts(pos_top="60%"), is_control_axis_index=True)
        )
        series = json.loads(grid.dump_options())["series"]
        self.assertEqual(series[1]["data"], [2, 4])
        expected = json.loads(standalone)["series"][0]
        expected["data"] = [["A", 3], ["B", 4]]
        self.assertEqual(series[2], expected)
        self.assertEqual(host.dump_options(), overlapped)
        self.assertEqual(child.dump_options(), standalone)

    def test_scatter_overlap_keeps_original_values_when_reordered(self):
        host = Bar().add_xaxis(["A", "B"]).add_yaxis("bar", [1, 2])
        child = (
            Scatter()
            .add_xaxis(["A", "B"])
            .extend_axis(xaxis=opts.AxisOpts(), xaxis_data=["X"])
            .add_yaxis("same", [3, 4], xaxis_index=1)
            .add_yaxis("same", [5, 6], xaxis_index=1)
        )
        host.overlap(child)
        host.options["series"].reverse()
        grid = Grid().add(host, opts.GridOpts())
        series = json.loads(grid.dump_options())["series"]
        self.assertEqual(series[0]["data"], [["A", 5], ["B", 6]])
        self.assertEqual(series[1]["data"], [["A", 3], ["B", 4]])
        self.assertEqual(series[2]["data"], [1, 2])
        self.assertEqual(child.options["series"][0]["data"], [["X", 3]])

    def test_scatter_overlap_uses_axis_defined_only_on_host(self):
        host = (
            Bar()
            .add_xaxis(["A"])
            .extend_axis(xaxis=opts.AxisOpts(), xaxis_data=["X", "Y"])
            .add_yaxis("bar", [1])
        )
        child = Scatter().add_xaxis(["A"]).add_yaxis("points", [3, 4], xaxis_index=1)
        host.overlap(child)
        grid = Grid().add(host, opts.GridOpts(), is_control_axis_index=True)
        self.assertEqual(grid.options["series"][1]["data"], [["X", 3], ["Y", 4]])
        self.assertEqual(child.options["series"][0]["data"], [["A", 3]])

    def test_scatter_grid_preserves_removed_point(self):
        scatter = (
            Scatter()
            .add_xaxis(["A", "B"])
            .extend_axis(xaxis=opts.AxisOpts(), xaxis_data=["A", "B"])
            .add_yaxis("points", [3, 4], xaxis_index=1)
        )
        scatter.options["series"][0]["data"].pop()
        grid = Grid().add(scatter, opts.GridOpts(), is_control_axis_index=True)
        self.assertEqual(grid.options["series"][0]["data"], [["A", 3]])

    def test_scatter_grid_preserves_edited_point(self):
        first = Bar().add_xaxis(["P"]).add_yaxis("first", [1])
        scatter = (
            Scatter()
            .add_xaxis(["A", "B"])
            .extend_axis(xaxis=opts.AxisOpts(), xaxis_data=["A", "B"])
            .add_yaxis("points", [3, 4], xaxis_index=1, yaxis_index=1)
        )
        scatter.options["series"][0]["data"][0][1] = 9
        grid = (
            Grid()
            .add(first, opts.GridOpts())
            .add(scatter, opts.GridOpts(), is_control_axis_index=True)
        )
        self.assertEqual(grid.options["series"][1]["data"], [["A", 9], ["B", 4]])

    def test_scatter_string_yaxis(self):
        chart = (
            Scatter()
            .add_xaxis(["A", "B"])
            .add_yaxis("numbers", ["10", "25"])
            .add_yaxis("categories", ["low", "high"])
            .add_yaxis("rows", [[1, "x"], [2, "y"]])
            .add_yaxis("empty_first", ["-", [1, 2]])
            .add_yaxis("row_first", [[1, 2], "10"])
        )
        series = json.loads(chart.dump_options())["series"]
        self.assertEqual(series[0]["data"], [["A", "10"], ["B", "25"]])
        self.assertEqual(series[1]["data"], [["A", "low"], ["B", "high"]])
        self.assertEqual(series[2]["data"], [["A", 1, "x"], ["B", 2, "y"]])
        self.assertEqual(series[3]["data"], [["A", "-"], ["B", 1, 2]])
        self.assertEqual(series[4]["data"], [["A", 1, 2], ["B", "10"]])

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_scatter_base(self, fake_writer):
        c = (
            Scatter()
            .add_xaxis(["A", "B", "C"])
            .add_yaxis("series0", [1, 2, 4])
            .add_yaxis("series1", [2, 3, 6])
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertEqual(c.theme, "white")
        self.assertEqual(c.renderer, "canvas")

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_scatter_base_no_xaxis(self, fake_writer):
        c = (
            Scatter()
            .add_xaxis([])
            .add_yaxis("series0", [1, 2, 4])
            .add_yaxis("series1", [2, 3, 6])
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertEqual(c.theme, "white")
        self.assertEqual(c.renderer, "canvas")

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_scatter_item_base(self, fake_writer):
        x_axis = ["A", "B", "C"]
        y_axis = [1, 2, 4]
        chart_item = [
            opts.ScatterItem(name=d[0], value=d[1]) for d in list(zip(x_axis, y_axis))
        ]

        c = (
            Scatter()
            .add_xaxis(x_axis)
            .add_yaxis("series0", chart_item)
            .set_global_opts(title_opts=opts.TitleOpts(title="Scatter-基本示例"))
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertEqual(c.theme, "white")
        self.assertEqual(c.renderer, "canvas")

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_scatter_dataset(self, fake_writer):
        with open(
            "test/fixtures/life-expectancy-table.json", "r", encoding="utf-8"
        ) as f:
            j = json.load(f)

        l1_1 = (
            Scatter()
            .add_dataset(
                dimensions=[
                    "Income",
                    "Life Expectancy",
                    "Population",
                    "Country",
                    {"name": "Year", "type": "ordinal"},
                ],
                source=j,
            )
            .add_yaxis(
                series_name="",
                y_axis=[],
                symbol_size=2.5,
                xaxis_index=0,
                yaxis_index=0,
                encode={
                    "x": "Income",
                    "y": "Life Expectancy",
                    "tooltip": [0, 1, 2, 3, 4],
                },
                label_opts=opts.LabelOpts(is_show=False),
            )
            .set_global_opts(
                xaxis_opts=opts.AxisOpts(
                    type_="value",
                    grid_index=0,
                    name="Income",
                    axislabel_opts=opts.LabelOpts(rotate=50, interval=0),
                ),
                yaxis_opts=opts.AxisOpts(
                    type_="value", grid_index=0, name="Life Expectancy"
                ),
                title_opts=opts.TitleOpts(title="Encode and Matrix"),
            )
        )

        l1_2 = (
            Scatter()
            .add_dataset()
            .add_yaxis(
                series_name="",
                y_axis=[],
                symbol_size=2.5,
                xaxis_index=1,
                yaxis_index=1,
                encode={"x": "Country", "y": "Income", "tooltip": [0, 1, 2, 3, 4]},
                label_opts=opts.LabelOpts(is_show=False),
            )
            .set_global_opts(
                xaxis_opts=opts.AxisOpts(
                    type_="category",
                    grid_index=1,
                    name="Country",
                    boundary_gap=False,
                    axislabel_opts=opts.LabelOpts(rotate=50, interval=0),
                ),
                yaxis_opts=opts.AxisOpts(type_="value", grid_index=1, name="Income"),
            )
        )

        l2_1 = (
            Scatter()
            .add_dataset()
            .add_yaxis(
                series_name="",
                y_axis=[],
                symbol_size=2.5,
                xaxis_index=2,
                yaxis_index=2,
                encode={"x": "Income", "y": "Population", "tooltip": [0, 1, 2, 3, 4]},
                label_opts=opts.LabelOpts(is_show=False),
            )
            .set_global_opts(
                xaxis_opts=opts.AxisOpts(
                    type_="value",
                    grid_index=2,
                    name="Income",
                    axislabel_opts=opts.LabelOpts(rotate=50, interval=0),
                ),
                yaxis_opts=opts.AxisOpts(
                    type_="value", grid_index=2, name="Population"
                ),
            )
        )

        l2_2 = (
            Scatter()
            .add_dataset()
            .add_yaxis(
                series_name="",
                y_axis=[],
                symbol_size=2.5,
                xaxis_index=3,
                yaxis_index=3,
                encode={
                    "x": "Life Expectancy",
                    "y": "Population",
                    "tooltip": [0, 1, 2, 3, 4],
                },
                label_opts=opts.LabelOpts(is_show=False),
            )
            .set_global_opts(
                xaxis_opts=opts.AxisOpts(
                    type_="value",
                    grid_index=3,
                    name="Life Expectancy",
                    axislabel_opts=opts.LabelOpts(rotate=50, interval=0),
                ),
                yaxis_opts=opts.AxisOpts(
                    type_="value", grid_index=3, name="Population"
                ),
            )
        )

        grid = (
            Grid(init_opts=opts.InitOpts(width="1280px", height="960px"))
            .add(
                chart=l1_1,
                grid_opts=opts.GridOpts(pos_right="57%", pos_bottom="57%"),
                grid_index=0,
            )
            .add(
                chart=l1_2,
                grid_opts=opts.GridOpts(pos_left="57%", pos_bottom="57%"),
                grid_index=1,
            )
            .add(
                chart=l2_1,
                grid_opts=opts.GridOpts(pos_right="57%", pos_top="57%"),
                grid_index=2,
            )
            .add(
                chart=l2_2,
                grid_opts=opts.GridOpts(pos_left="57%", pos_top="57%"),
                grid_index=3,
            )
        )
        grid.render()
        _, content = fake_writer.call_args[0]
        self.assertIn("grid", content)

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_scatter_multi_dimension_data(self, fake_writer):
        js_code_for_label_opts = JsCode(
            "function(params){return params.value[1] +' : '+ params.value[2];}"
        )
        js_code_for_tooltip = JsCode(
            "function (params) {return params.name + ' : ' + params.value[2];}"
        )
        c = (
            Scatter()
            .add_xaxis(Faker.choose())
            .add_yaxis(
                "商家A",
                [list(z) for z in zip(Faker.values(), Faker.choose())],
                label_opts=opts.LabelOpts(formatter=js_code_for_label_opts),
            )
            .set_global_opts(
                title_opts=opts.TitleOpts(title="Scatter-多维度数据"),
                tooltip_opts=opts.TooltipOpts(formatter=js_code_for_tooltip),
                visualmap_opts=opts.VisualMapOpts(
                    type_="color", max_=150, min_=20, dimension=1
                ),
            )
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertEqual(c.theme, "white")
        self.assertEqual(c.renderer, "canvas")

    def test_scatter_overlap_preserves_reordered_host_categories(self):
        for kwargs in ({"xaxis_index": 1}, {"xaxis_id": "target"}):
            with self.subTest(kwargs=kwargs):
                host = (
                    Bar()
                    .add_xaxis(["P", "Q"])
                    .extend_axis(
                        xaxis={"type": "category", "id": "target", "position": "top"},
                        xaxis_data=["B", "A"],
                    )
                    .add_yaxis("host", [1, 2])
                )
                child = (
                    Scatter()
                    .add_xaxis(["A", "B"])
                    .extend_axis(
                        xaxis={"type": "category", "id": "target", "position": "top"},
                        xaxis_data=["A", "B"],
                    )
                    .add_yaxis("points", [3, 4], **kwargs)
                )
                standalone = child.dump_options()
                host.overlap(child)
                self.assertEqual(
                    json.loads(host.dump_options())["series"][1]["data"],
                    [["A", 3], ["B", 4]],
                )
                grid = Grid().add(host, opts.GridOpts(), is_control_axis_index=True)
                self.assertEqual(
                    json.loads(grid.dump_options())["series"][1]["data"],
                    [["A", 3], ["B", 4]],
                )
                host.options["series"][1]["data"][0][1] = 99
                self.assertEqual(child.dump_options(), standalone)

    def test_scatter_compatible_x_labels_fast_path_and_exact_types(self):
        class _IntSubclass(int):
            pass

        child = (
            Scatter()
            .add_xaxis(["P", "Q"])
            .extend_axis(
                xaxis=opts.AxisOpts(),
                xaxis_data=[1, True, 1.0, "1", None],
            )
            .add_yaxis("points", [10, 20, 30, 40, 50], xaxis_index=1)
        )
        indexed = child.options["series"][0]["data"]
        reordered = [None, "1", 1.0, True, 1]
        with patch.object(
            scatter_mod, "_same_data", wraps=scatter_mod._same_data
        ) as same_spy:
            self.assertTrue(indexed._has_compatible_x_labels(reordered))
            self.assertEqual(same_spy.call_count, 0)

        # Distinct exact scalar types (e.g. 1 vs True / 1.0 / "1") must not match.
        self.assertFalse(indexed._has_compatible_x_labels([True, 1.0, "1", None]))

        # Unhashable, JsCode, subclass, and NaN labels must use _same_data fallback.
        fallback_items = [
            {"value": "A"},
            ["B"],
            JsCode("'C'"),
            _IntSubclass(1),
        ]
        fallback_chart = (
            Scatter()
            .add_xaxis(["P"])
            .extend_axis(xaxis=opts.AxisOpts(), xaxis_data=fallback_items)
            .add_yaxis("fallback", [1, 2, 3, 4], xaxis_index=1)
        )
        fallback_data = fallback_chart.options["series"][0]["data"]
        reordered_fallback = [
            _IntSubclass(1),
            JsCode("'C'"),
            ["B"],
            {"value": "A"},
        ]
        with patch.object(
            scatter_mod, "_same_data", wraps=scatter_mod._same_data
        ) as same_spy:
            self.assertTrue(fallback_data._has_compatible_x_labels(reordered_fallback))
            self.assertGreater(same_spy.call_count, 0)

        # NaN must not match a distinct NaN instance.
        nan_chart = (
            Scatter()
            .add_xaxis(["P"])
            .extend_axis(xaxis=opts.AxisOpts(), xaxis_data=[float("nan")])
            .add_yaxis("nan", [1], xaxis_index=1)
        )
        nan_data = nan_chart.options["series"][0]["data"]
        self.assertFalse(nan_data._has_compatible_x_labels([float("nan")]))

        # Exact int subclass must not match plain int in fast path.
        int_chart = (
            Scatter()
            .add_xaxis(["P"])
            .extend_axis(xaxis=opts.AxisOpts(), xaxis_data=[1])
            .add_yaxis("int", [1], xaxis_index=1)
        )
        int_data = int_chart.options["series"][0]["data"]
        self.assertFalse(int_data._has_compatible_x_labels([_IntSubclass(1)]))

    def test_scatter_large_input_overlap_and_grid_fast_path(self):
        n = 10_000
        labels = [f"cat-{i}" for i in range(n)]
        host = (
            Bar()
            .add_xaxis(labels)
            .extend_axis(xaxis=opts.AxisOpts(), xaxis_data=labels)
            .add_yaxis("bar", [1] * n)
        )
        child = (
            Scatter()
            .add_xaxis(labels)
            .extend_axis(xaxis=opts.AxisOpts(), xaxis_data=labels)
            .add_yaxis("scatter", list(range(n)), xaxis_index=1)
        )
        indexed = child.options["series"][0]["data"]
        with patch.object(
            scatter_mod, "_same_data", wraps=scatter_mod._same_data
        ) as same_spy:
            self.assertTrue(indexed._has_compatible_x_labels(labels))
            self.assertEqual(same_spy.call_count, 0)
        host.overlap(child)
        self.assertEqual(len(host.options["series"][1]["data"]), n)
        grid = Grid().add(child, opts.GridOpts(), is_control_axis_index=True)
        self.assertEqual(len(grid.options["series"][0]["data"]), n)
