import json
import unittest
from decimal import Decimal
from unittest.mock import patch

from pyecharts import options as opts
from pyecharts.charts import Bar, EffectScatter, Grid, Line, Scatter
from pyecharts.commons.utils import JsCode


class TestChartClass(unittest.TestCase):

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_chart_dark_mode(self, fake_writer):
        x_data = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        y_data1 = [140, 232, 101, 264, 90, 340, 250]
        y_data2 = [120, 282, 111, 234, 220, 340, 310]
        c = (
            Line()
            .add_xaxis(xaxis_data=x_data)
            .add_yaxis(series_name="品类 1", y_axis=y_data1, color="#80FFA5")
            .add_yaxis(series_name="品类 2", y_axis=y_data2, color="#00DDFF")
            .set_dark_mode()
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertIn("darkMode", content)

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_chart_line_style_opts(self, fake_writer):
        x_data = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        y_data1 = [140, 232, 101, 264, 90, 340, 250]
        y_data2 = [120, 282, 111, 234, 220, 340, 310]
        c = (
            Line()
            .add_xaxis(xaxis_data=x_data)
            .add_yaxis(series_name="品类 1", y_axis=y_data1, color="#80FFA5")
            .add_yaxis(series_name="品类 2", y_axis=y_data2, color="#00DDFF")
            .set_series_opts(linestyle_opts=opts.LineStyleOpts())
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertIn("lineStyle", content)

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_chart_split_line_style_opts(self, fake_writer):
        x_data = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        y_data1 = [140, 232, 101, 264, 90, 340, 250]
        y_data2 = [120, 282, 111, 234, 220, 340, 310]
        c = (
            Line()
            .add_xaxis(xaxis_data=x_data)
            .add_yaxis(series_name="品类 1", y_axis=y_data1, color="#80FFA5")
            .add_yaxis(series_name="品类 2", y_axis=y_data2, color="#00DDFF")
            .set_series_opts(splitline_opts=opts.SplitLineOpts())
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertIn("splitLine", content)

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_chart_area_style_opts(self, fake_writer):
        x_data = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        y_data1 = [140, 232, 101, 264, 90, 340, 250]
        y_data2 = [120, 282, 111, 234, 220, 340, 310]
        c = (
            Line()
            .add_xaxis(xaxis_data=x_data)
            .add_yaxis(series_name="品类 1", y_axis=y_data1, color="#80FFA5")
            .add_yaxis(series_name="品类 2", y_axis=y_data2, color="#00DDFF")
            .set_series_opts(areastyle_opts=opts.AreaStyleOpts())
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertIn("areaStyle", content)

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_chart_axis_line_opts(self, fake_writer):
        x_data = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        y_data1 = [140, 232, 101, 264, 90, 340, 250]
        y_data2 = [120, 282, 111, 234, 220, 340, 310]
        c = (
            Line()
            .add_xaxis(xaxis_data=x_data)
            .add_yaxis(series_name="品类 1", y_axis=y_data1, color="#80FFA5")
            .add_yaxis(series_name="品类 2", y_axis=y_data2, color="#00DDFF")
            .set_series_opts(axisline_opts=opts.AxisLineOpts())
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertIn("axisLine", content)

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_chart_mark_point_opts(self, fake_writer):
        x_data = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        y_data1 = [140, 232, 101, 264, 90, 340, 250]
        y_data2 = [120, 282, 111, 234, 220, 340, 310]
        c = (
            Line()
            .add_xaxis(xaxis_data=x_data)
            .add_yaxis(series_name="品类 1", y_axis=y_data1, color="#80FFA5")
            .add_yaxis(series_name="品类 2", y_axis=y_data2, color="#00DDFF")
            .set_series_opts(markpoint_opts=opts.MarkPointOpts())
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertIn("markPoint", content)

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_chart_mark_line_opts(self, fake_writer):
        x_data = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        y_data1 = [140, 232, 101, 264, 90, 340, 250]
        y_data2 = [120, 282, 111, 234, 220, 340, 310]
        c = (
            Line()
            .add_xaxis(xaxis_data=x_data)
            .add_yaxis(series_name="品类 1", y_axis=y_data1, color="#80FFA5")
            .add_yaxis(series_name="品类 2", y_axis=y_data2, color="#00DDFF")
            .set_series_opts(markline_opts=opts.MarkLineOpts())
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertIn("markLine", content)

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_chart_mark_area_opts(self, fake_writer):
        x_data = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        y_data1 = [140, 232, 101, 264, 90, 340, 250]
        y_data2 = [120, 282, 111, 234, 220, 340, 310]
        c = (
            Line()
            .add_xaxis(xaxis_data=x_data)
            .add_yaxis(series_name="品类 1", y_axis=y_data1, color="#80FFA5")
            .add_yaxis(series_name="品类 2", y_axis=y_data2, color="#00DDFF")
            .set_series_opts(markarea_opts=opts.MarkAreaOpts())
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertIn("markArea", content)

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_chart_tooltip_opts(self, fake_writer):
        x_data = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        y_data1 = [140, 232, 101, 264, 90, 340, 250]
        y_data2 = [120, 282, 111, 234, 220, 340, 310]
        c = (
            Line()
            .add_xaxis(xaxis_data=x_data)
            .add_yaxis(series_name="品类 1", y_axis=y_data1, color="#80FFA5")
            .add_yaxis(series_name="品类 2", y_axis=y_data2, color="#00DDFF")
            .set_series_opts(tooltip_opts=opts.TooltipOpts())
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertIn("tooltip", content)

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_chart_item_style_opts(self, fake_writer):
        x_data = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        y_data1 = [140, 232, 101, 264, 90, 340, 250]
        y_data2 = [120, 282, 111, 234, 220, 340, 310]
        c = (
            Line()
            .add_xaxis(xaxis_data=x_data)
            .add_yaxis(series_name="品类 1", y_axis=y_data1, color="#80FFA5")
            .add_yaxis(series_name="品类 2", y_axis=y_data2, color="#00DDFF")
            .set_series_opts(itemstyle_opts=opts.ItemStyleOpts())
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertIn("itemStyle", content)

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_chart_append_color(self, fake_writer):
        x_data = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        y_data1 = [140, 232, 101, 264, 90, 340, 250]
        y_data2 = [120, 282, 111, 234, 220, 340, 310]

        c = (
            Line()
            .add_xaxis(xaxis_data=x_data)
            .add_yaxis(series_name="品类 1", y_axis=y_data1, color="#80FFA5")
            .add_yaxis(series_name="品类 2", y_axis=y_data2, color="#00DDFF")
        )
        c.render()
        _, content = fake_writer.call_args[0]

        # New Version
        expected_result = ["#80FFA5", "#00DDFF"]
        self.assertEqual(c.options.get("color"), expected_result)

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_chart_add_dataset(self, fake_writer):
        c = (
            Bar()
            .add_dataset(
                source=[
                    ["product", "2015", "2016", "2017"],
                    ["Matcha Latte", 43.3, 85.8, 93.7],
                    ["Milk Tea", 83.1, 73.4, 55.1],
                    ["Cheese Cocoa", 86.4, 65.2, 82.5],
                    ["Walnut Brownie", 72.4, 53.9, 39.1],
                ]
            )
            .add_dataset(from_dataset_index=1, from_transform_result=1)
            .add_yaxis(series_name="2015", y_axis=[])
            .add_yaxis(series_name="2016", y_axis=[])
            .add_yaxis(series_name="2017", y_axis=[])
            .set_global_opts(
                title_opts=opts.TitleOpts(title="Dataset simple bar example"),
                xaxis_opts=opts.AxisOpts(type_="category"),
            )
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertIn("dataset", content)

    def test_chart_extend_axis_reuses_options(self):
        for to_opts in (lambda o: o, lambda o: o.opts):
            axis = to_opts(opts.AxisOpts(name="extra"))
            before = dict(axis if isinstance(axis, dict) else axis.opts)
            first = Bar().extend_axis(xaxis_data=["a", "b"], xaxis=axis, yaxis=axis)
            second = Bar().extend_axis(xaxis_data=["c", "d"], xaxis=axis)

            self.assertEqual(first.options["xAxis"][1]["data"], ["a", "b"])
            self.assertEqual(second.options["xAxis"][1]["data"], ["c", "d"])
            self.assertNotIn("data", first.options["yAxis"][1])
            self.assertEqual(axis if isinstance(axis, dict) else axis.opts, before)

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_chart_extend_axis(self, fake_writer):
        v1 = [2.0, 4.9, 7.0, 23.2, 25.6, 76.7, 135.6, 162.2, 32.6, 20.0, 6.4, 3.3]
        v2 = [2.6, 5.9, 9.0, 26.4, 28.7, 70.7, 175.6, 182.2, 48.7, 18.8, 6.0, 2.3]
        v3 = [2.0, 2.2, 3.3, 4.5, 6.3, 10.2, 20.3, 23.4, 23.0, 16.5, 12.0, 6.2]

        bar = (
            Bar()
            .add_xaxis([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12])
            .add_yaxis("蒸发量", v1)
            .add_yaxis("降水量", v2)
            .extend_axis(
                xaxis=opts.AxisOpts(),
                yaxis=opts.AxisOpts(
                    axislabel_opts=opts.LabelOpts(formatter="{value} °C"), interval=5
                ),
            )
            .set_series_opts(label_opts=opts.LabelOpts(is_show=False))
            .set_global_opts(
                title_opts=opts.TitleOpts(title="Overlap-bar+line"),
                yaxis_opts=opts.AxisOpts(
                    axislabel_opts=opts.LabelOpts(formatter="{value} ml")
                ),
            )
        )

        line = (
            Line()
            .add_xaxis([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12])
            .add_yaxis("平均温度", v3, yaxis_index=0, z_level=999)
            .set_global_opts(xaxis_opts=opts.AxisOpts(type_="value"))
        )
        bar.overlap(line)
        bar.render()
        _, content = fake_writer.call_args[0]
        self.assertIn("xAxis", content)

    def test_overlap_keeps_series_options_local_to_each_chart(self):
        line = Line().add_xaxis(["Jan"]).add_yaxis("Forecast", [5])
        original = line.dump_options()
        orders = Bar().add_xaxis(["Jan"]).add_yaxis("Orders", [2]).overlap(line)
        sales = Bar().add_xaxis(["Jan"]).add_yaxis("Sales", [3]).overlap(line)
        sales_before = sales.dump_options()

        orders.set_series_opts(label_opts=opts.LabelOpts(is_show=False))

        series = json.loads(orders.dump_options())["series"]
        self.assertFalse(series[1]["label"]["show"])
        self.assertEqual(line.dump_options(), original)
        self.assertEqual(sales.dump_options(), sales_before)

    def test_overlap_keeps_javascript_local_to_each_chart(self):
        host_formatter = "const formatPrice = p => '$' + p.value[1];"
        child_formatter = "const formatPrice = p => p.value[1] + ' USD';"
        bar = (
            Bar()
            .add_xaxis(["Jan"])
            .add_yaxis("Orders", [2])
            .add_js_funcs(host_formatter)
        )
        line = (
            Line()
            .add_xaxis(["Jan"])
            .add_yaxis(
                "Price", [5], label_opts=opts.LabelOpts(formatter=JsCode("formatPrice"))
            )
            .add_js_funcs(child_formatter)
        )

        content = bar.overlap(line).render_embed()

        self.assertIn(host_formatter, content)
        self.assertIn('"formatter": formatPrice', content)
        self.assertNotIn(child_formatter, content)
        self.assertIn(child_formatter, line.render_embed())

    def test_overlap_loads_shared_dependency_once(self):
        bar = Bar().add_xaxis(["Jan"]).add_yaxis("Orders", [2])
        first = Line().add_xaxis(["Jan"]).add_yaxis("Mean", [5]).use_echarts_stat()
        second = Line().add_xaxis(["Jan"]).add_yaxis("Median", [4]).use_echarts_stat()

        content = bar.overlap(first).overlap(second).render_embed()

        self.assertEqual(content.count("echarts.min.js"), 1)
        self.assertEqual(content.count("ecStat.min.js"), 1)

    def test_overlap_keeps_dataset_of_each_chart(self):
        orders, prices = [["Jan", 2]], [["Jan", 5]]
        line = Line().add_dataset(source=prices).add_yaxis("Price", None)
        for _ in range(2):
            bar = Bar().add_dataset(source=orders).add_yaxis("Orders", None)
            options = bar.overlap(line).get_options()
            self.assertEqual(
                options["dataset"], [{"source": orders}, {"source": prices}]
            )
            self.assertEqual([s["datasetIndex"] for s in options["series"]], [0, 1])
        # The added chart stays the same
        self.assertIsNone(line.options["series"][0]["datasetIndex"])
        self.assertEqual(len(line.options["dataset"]), 1)

        # The same dataset ID in both charts
        bar = Bar().add_dataset(source=orders).add_yaxis("Orders", None)
        for chart in (bar, line):
            chart.options["dataset"][0]["id"] = "x"
            chart.options["series"][0].update(datasetIndex=None, datasetId="x")
        options = bar.overlap(line).get_options()
        self.assertEqual(options["series"][1]["datasetIndex"], 1)
        self.assertNotIn("datasetId", options["series"][1])
        self.assertEqual(line.options["series"][0]["datasetId"], "x")

        # A chart without a dataset uses the one of the host
        bar = Bar().add_dataset(source=orders).add_yaxis("Orders", None)
        options = bar.overlap(Line().add_yaxis("Same", None)).get_options()
        self.assertEqual(options["dataset"], [{"source": orders}])
        self.assertNotIn("datasetIndex", options["series"][1])

    def test_reversal_axis_swaps_points(self):
        x_data = ["A", "B", "C"]
        for chart_class in (Line, Scatter, EffectScatter):
            with self.subTest(chart=chart_class.__name__):
                chart = chart_class().add_xaxis(x_data).add_yaxis("s", [1, 2, 4])
                chart.reversal_axis()
                expected = [[1, "A"], [2, "B"], [4, "C"]]
                self.assertEqual(chart.options["series"][0]["data"], expected)
                self.assertIsNone(chart.options["xAxis"][0]["data"])
                self.assertEqual(chart.options["yAxis"][0]["data"], x_data)
                # a second call doesn't swap the points back
                chart.reversal_axis()
                self.assertEqual(chart.options["series"][0]["data"], expected)

    def test_reversal_axis_numeric_labels(self):
        # ECharts takes a number on an axis with labels for the index of a label
        cases = (
            ([2015, 2016, 2017], ["2015", "2016", "2017"]),
            ([120, 200, 0.5], ["120", "200", "0.5"]),
            ([1.0, -2.5, 1e-07], ["1", "-2.5", 2]),
            # the text is not unique, or JavaScript writes another one
            ([1, 1, 2], [0, 1, "2"]),
            ([1, "1", 3], [0, "1", "3"]),
            ([True, 10**21, 2**60], [0, 1, 2]),
            ([Decimal("1.50"), float("inf"), 5], [0, 1, "5"]),
        )
        for chart_class in (Line, Scatter, EffectScatter):
            for x_data, labels in cases:
                with self.subTest(chart=chart_class.__name__, x_data=x_data):
                    chart = chart_class().add_xaxis(x_data)
                    chart.add_yaxis("s", [120, 200, None])
                    chart.reversal_axis().reversal_axis()
                    expected = [[y, label] for y, label in zip([120, 200, None], labels)]
                    self.assertEqual(chart.options["series"][0]["data"], expected)
                    self.assertEqual(chart.options["yAxis"][0]["data"], x_data)

    def test_overlap_keeps_numeric_labels_in_another_order(self):
        for chart_class in (Line, Scatter, EffectScatter):
            with self.subTest(chart=chart_class.__name__):
                host = chart_class().add_xaxis([2015, 2016, 2017])
                host.add_yaxis("host", [1, 2, 3]).reversal_axis()
                child = chart_class().add_xaxis([2017, 2016, 2015])
                child.add_yaxis("child", [10, 20, 30]).reversal_axis()
                expected = [[10, "2017"], [20, "2016"], [30, "2015"]]
                host.overlap(child)
                self.assertEqual(host.options["series"][1]["data"], expected)
                host.set_global_opts(yaxis_opts=opts.AxisOpts(type_="value"))
                self.assertEqual(child.options["series"][0]["data"], expected)

    def test_reversal_axis_with_unusual_axis_indexes(self):
        types = {
            "xaxis_opts": opts.AxisOpts(type_="category"),
            "yaxis_opts": opts.AxisOpts(type_="value"),
        }
        original = [["A", 1], ["B", 2]]
        for chart_class in (Line, Scatter, EffectScatter):
            for index in (1, 1.0, 7, 0.5, -1, "1", float("nan"), float("inf")):
                with self.subTest(chart=chart_class.__name__, index=index):
                    chart = chart_class().add_xaxis(["A", "B"])
                    chart.extend_axis(yaxis=opts.AxisOpts(type_="value"))
                    chart.add_yaxis("s", [1, 2], yaxis_index=index)
                    chart.set_global_opts(**types).reversal_axis()
                    self.assertEqual(chart.options["series"][0]["data"], original)
            chart = chart_class().add_xaxis(["A", "B"])
            chart.add_yaxis("s", [1, 2], xaxis_index=0.0, yaxis_index=0.0)
            chart.reversal_axis()
            self.assertEqual(chart.options["series"][0]["data"], [[1, "A"], [2, "B"]])

    def test_reversal_axis_follows_explicit_axis_types(self):
        original, swapped = [["A", 1], ["B", 2]], [[1, "A"], [2, "B"]]
        cases = (
            ("category", "value", original),
            ("value", "value", original),
            (None, "value", original),
            ("value", "category", swapped),
            ("category", None, swapped),
            ("category", "category", swapped),
        )
        for chart_class in (Line, Scatter, EffectScatter):
            for x_type, y_type, expected in cases:
                types = {
                    "xaxis_opts": opts.AxisOpts(type_=x_type),
                    "yaxis_opts": opts.AxisOpts(type_=y_type),
                }
                with self.subTest(chart=chart_class.__name__, x=x_type, y=y_type):
                    chart = chart_class().add_xaxis(["A", "B"]).add_yaxis("s", [1, 2])
                    chart.set_global_opts(**types).reversal_axis()
                    self.assertEqual(chart.options["series"][0]["data"], expected)

                    chart = chart_class().add_xaxis(["A", "B"]).add_yaxis("s", [1, 2])
                    chart.reversal_axis().set_global_opts(**types)
                    self.assertEqual(chart.options["series"][0]["data"], expected)
                    chart.set_global_opts(yaxis_opts=opts.AxisOpts())
                    self.assertEqual(chart.options["series"][0]["data"], swapped)

    def test_reversal_axis_with_a_second_y_axis(self):
        chart = Line().add_xaxis(["A", "B"]).extend_axis(yaxis=opts.AxisOpts())
        chart.add_yaxis("first", [1, 2]).add_yaxis("second", [3, 4], yaxis_index=1)
        chart.reversal_axis()
        data = [series["data"] for series in chart.options["series"]]
        # only the first Y axis gets the labels
        self.assertEqual(data, [[[1, "A"], [2, "B"]], [["A", 3], ["B", 4]]])

    def test_reversal_axis_keeps_extra_dimensions(self):
        chart = Scatter().add_xaxis(["A", "B"]).add_yaxis("s", [[1, "x"], [2, "y"]])
        chart.reversal_axis()
        self.assertEqual(
            chart.options["series"][0]["data"], [[1, "A", "x"], [2, "B", "y"]]
        )

    def test_reversal_axis_keeps_other_data(self):
        items = [opts.LineItem(value=1), opts.LineItem(value=2)]
        line = Line().add_xaxis(["A", "B"]).add_yaxis("s", items).reversal_axis()
        self.assertEqual(line.options["series"][0]["data"], items)

        bar = Bar().add_xaxis(["A", "B"]).add_yaxis("s", [1, 2]).reversal_axis()
        self.assertEqual(bar.options["series"][0]["data"], [1, 2])

        shared = Line().add_xaxis(["A", "B"]).add_yaxis("s", None).reversal_axis()
        self.assertIsNone(shared.options["series"][0]["data"])

        points = [["B", 1], ["A", 2]]
        scatter = Scatter().add_xaxis([]).add_yaxis("s", points).reversal_axis()
        self.assertEqual(scatter.options["series"][0]["data"], points)

    def test_reversal_axis_keeps_encoded_and_non_cartesian_points(self):
        for kwargs in ({"encode": {"x": 1, "y": 0}}, {"coordinate_system": "polar"}):
            for chart_class in (Line, Scatter, EffectScatter):
                with self.subTest(chart=chart_class.__name__, **kwargs):
                    chart = chart_class().add_xaxis(["A", "B"])
                    chart.add_yaxis("s", [1, 2], **kwargs).reversal_axis()
                    self.assertEqual(
                        chart.options["series"][0]["data"], [["A", 1], ["B", 2]]
                    )

        chart = Line().add_xaxis(["A", "B"])
        chart.add_yaxis("s", [1, 2], coordinate_system="cartesian2d").reversal_axis()
        self.assertEqual(chart.options["series"][0]["data"], [[1, "A"], [2, "B"]])

    def test_reversal_axis_without_a_list_of_labels(self):
        for x_data in (None, JsCode("labels")):
            with self.subTest(x_data=x_data):
                line = Line().add_xaxis(["A", "B"]).add_yaxis("line", [3, 4])
                bar = Bar().add_xaxis(x_data).add_yaxis("bar", [1, 2])
                bar.overlap(line).reversal_axis()
                self.assertEqual(bar.options["series"][1]["data"], [["A", 3], ["B", 4]])
                self.assertIs(bar.options["yAxis"][0]["data"], x_data)

    def test_reversal_axis_only_swaps_points_of_the_first_x_axis(self):
        line = (
            Line()
            .add_xaxis(["A", "B"])
            .set_global_opts(xaxis_opts={"id": "first"})
            .extend_axis(xaxis_data=["A", "B"], xaxis={"id": "second"})
            .add_yaxis("by index", [1, 2], xaxis_index=1)
            .add_yaxis("by id", [1, 2], xaxis_id="second")
            .add_yaxis("first", [1, 2], xaxis_id="first")
            .reversal_axis()
        )
        data = [series["data"] for series in line.options["series"]]
        self.assertEqual(data[:2], [[["A", 1], ["B", 2]]] * 2)
        self.assertEqual(data[2], [[1, "A"], [2, "B"]])

    def test_reversal_axis_after_overlap_keeps_the_added_chart(self):
        line = Line().add_xaxis(["A", "B"]).add_yaxis("line", [3, 4])
        bar = Bar().add_xaxis(["A", "B"]).add_yaxis("bar", [1, 2])
        bar.overlap(line).reversal_axis()
        self.assertEqual(bar.options["series"][1]["data"], [[3, "A"], [4, "B"]])
        self.assertEqual(line.options["series"][0]["data"], [["A", 3], ["B", 4]])

    def test_overlap_points_follow_the_axes_of_the_first_chart(self):
        def bar():
            return Bar().add_xaxis([1, 2]).add_yaxis("bar", [5, 6])

        def line():
            return Line().add_xaxis([1, 2]).add_yaxis("line", [1, 4])

        original, swapped = [[1, 1], [2, 4]], [[1, "1"], [4, "2"]]
        types = {
            "xaxis_opts": opts.AxisOpts(type_="category"),
            "yaxis_opts": opts.AxisOpts(type_="value"),
        }
        name = {"yaxis_opts": opts.AxisOpts(name="n")}
        cases = (
            (bar().overlap(line().reversal_axis()), original),
            (bar().overlap(line().reversal_axis()).reversal_axis(), swapped),
            (bar().reversal_axis().overlap(line()), swapped),
            (bar().reversal_axis().overlap(line().reversal_axis()), swapped),
            (
                bar()
                .reversal_axis()
                .overlap(line().reversal_axis())
                .set_global_opts(**name),
                swapped,
            ),
            (
                bar()
                .set_global_opts(**types)
                .reversal_axis()
                .overlap(line().reversal_axis()),
                original,
            ),
        )
        for i, (chart, expected) in enumerate(cases):
            with self.subTest(case=i):
                self.assertEqual(chart.options["series"][1]["data"], expected)
                chart.set_global_opts(**types)
                self.assertEqual(chart.options["series"][1]["data"], original)
                self.assertEqual(chart.options["series"][0]["data"], [5, 6])

    def test_reversal_axis_keeps_js_code_data(self):
        line = Line().add_xaxis(["A"]).add_yaxis("s", [1])
        line.options["series"][0]["data"] = data = JsCode("points")
        self.assertIs(line.reversal_axis().options["series"][0]["data"], data)

    def test_reversal_axis_in_grid(self):
        line = Line().add_xaxis(["A", "B"]).add_yaxis("s", [1, 2]).reversal_axis()
        grid = Grid().add(line, grid_opts=opts.GridOpts())
        self.assertEqual(grid.options["series"][0]["data"], [[1, "A"], [2, "B"]])
