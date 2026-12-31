import json
import unittest
from unittest.mock import patch

from pyecharts import options as opts
from pyecharts.charts import Bar, Line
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

    def test_overlap_preserves_shared_palette_and_legend_selection(self):
        colors = ["navy"]
        selected = {"Orders": True}
        legend = opts.LegendOpts(selected_map=selected)

        def orders():
            return (
                Bar()
                .add_xaxis(["Jan"])
                .add_yaxis("Orders", [3])
                .set_colors(colors)
                .set_global_opts(legend_opts=legend)
            )

        host, independent = orders(), orders()
        before = independent.dump_options()
        forecast = (
            Line()
            .add_xaxis(["Jan"])
            .add_yaxis("Forecast", [5], color="orange")
            .set_global_opts(
                legend_opts=opts.LegendOpts(selected_map={"Forecast": False})
            )
        )
        host.overlap(forecast)
        merged = json.loads(host.dump_options())
        self.assertEqual(merged["color"], ["navy", "orange"])
        self.assertEqual(
            merged["legend"][0]["selected"], {"Orders": True, "Forecast": False}
        )
        self.assertEqual(selected, {"Orders": True})
        self.assertEqual(colors, ["navy"])
        self.assertEqual(independent.dump_options(), before)

    def test_overlap_preserves_custom_legend_data(self):
        items = [{"name": "Orders", "icon": "rect"}]
        host = Bar().add_xaxis(["Jan"]).add_yaxis("Orders", [3])
        host.set_global_opts(legend_opts={"data": items})
        host.overlap(Line().add_xaxis(["Jan"]).add_yaxis("Forecast", [5]))

        self.assertEqual(items, [{"name": "Orders", "icon": "rect"}])
        self.assertEqual(host.options["legend"][0]["data"], [items[0], "Forecast"])

    def test_overlap_with_tuple_palette(self):
        host = Bar().add_xaxis(["Jan"]).add_yaxis("Orders", [3]).set_colors(("navy",))
        host.overlap(Line().add_xaxis(["Jan"]).add_yaxis("Forecast", [5], color="red"))
        self.assertEqual(host.options["color"], ["navy", "red"])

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
