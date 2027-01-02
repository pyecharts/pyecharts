import json
import unittest
from unittest.mock import patch

from pyecharts import options as opts
from pyecharts.charts import Bar, EffectScatter, Grid
from pyecharts.charts.basic_charts import scatter as scatter_mod
from pyecharts.commons.utils import JsCode
from pyecharts.faker import Faker


class TestEffectScatterChart(unittest.TestCase):
    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_effectscatter_base(self, fake_writer):
        c = EffectScatter().add_xaxis(Faker.choose()).add_yaxis("", Faker.values())
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertEqual(c.theme, "white")
        self.assertEqual(c.renderer, "canvas")

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_effectscatter_item_base(self, fake_writer):
        x_axis = Faker.choose()
        chart_item = [
            opts.EffectScatterItem(name=d[0], value=d[1])
            for d in list(zip(x_axis, Faker.values()))
        ]

        c = EffectScatter().add_xaxis(x_axis).add_yaxis("", chart_item)
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertEqual(c.theme, "white")
        self.assertEqual(c.renderer, "canvas")

    def test_effectscatter_dict_items_preserved(self):
        items = [
            {"name": "a", "value": 10},
            {"name": "b", "value": 20},
        ]
        c = EffectScatter().add_xaxis(["a", "b"]).add_yaxis("s", items)
        self.assertEqual(c.options["series"][0]["data"], items)
        serialized = json.loads(c.dump_options())["series"][0]["data"]
        self.assertEqual(serialized, items)

    def test_effectscatter_mixed_item_and_dict_preserved(self):
        item_obj = opts.EffectScatterItem(name="a", value=10)
        item_dict = {"name": "b", "value": 20}
        c = EffectScatter().add_xaxis(["a", "b"]).add_yaxis("s", [item_obj, item_dict])
        self.assertEqual(c.options["series"][0]["data"], [item_obj, item_dict])
        serialized = json.loads(c.dump_options())["series"][0]["data"]
        self.assertEqual(serialized[0]["name"], "a")
        self.assertEqual(serialized[0]["value"], 10)
        self.assertEqual(serialized[1], item_dict)

    def test_effectscatter_without_add_xaxis(self):
        points = [[10, 20], [30, 40]]
        c = EffectScatter().add_yaxis("s", points)
        self.assertEqual(c.options["series"][0]["data"], points)

    def test_effectscatter_empty_xaxis_preserves_data(self):
        points = [[10, 20], [30, 40]]
        c = EffectScatter().add_xaxis([]).add_yaxis("s", points)
        self.assertEqual(c.options["series"][0]["data"], points)

    def test_effectscatter_empty_xaxis_preserves_scalars(self):
        c = EffectScatter().add_xaxis([]).add_yaxis("s", [10, 20])
        self.assertEqual(c.options["series"][0]["data"], [10, 20])

    def test_effectscatter_empty_yaxis(self):
        c = EffectScatter().add_xaxis(["a", "b"]).add_yaxis("s", [])
        self.assertEqual(c.options["series"][0]["data"], [])

    def test_effectscatter_pairs_with_xaxis_index(self):
        c = (
            EffectScatter()
            .add_xaxis(["a", "b"])
            .extend_axis(xaxis=opts.AxisOpts(), xaxis_data=["x1", "x2"])
            .add_yaxis("s", [10, 20], xaxis_index=1)
        )
        series = json.loads(c.dump_options())["series"][0]
        self.assertEqual(series["xAxisIndex"], 1)
        self.assertEqual(series["data"], [["x1", 10], ["x2", 20]])

    def test_effectscatter_pairs_with_xaxis_index_zero(self):
        c = (
            EffectScatter()
            .add_xaxis(["a", "b"])
            .extend_axis(xaxis=opts.AxisOpts(), xaxis_data=["x1", "x2"])
            .add_yaxis("s", [10, 20], xaxis_index=0)
        )
        series = json.loads(c.dump_options())["series"][0]
        self.assertEqual(series["xAxisIndex"], 0)
        self.assertEqual(series["data"], [["a", 10], ["b", 20]])

    def test_effectscatter_pairs_with_xaxis_id(self):
        c = (
            EffectScatter()
            .add_xaxis(["a", "b"])
            .extend_axis(
                xaxis={"type": "category", "id": "second"}, xaxis_data=["x1", "x2"]
            )
            .add_yaxis("s", [10, 20], xaxis_id="second")
        )
        series = json.loads(c.dump_options())["series"][0]
        self.assertNotIn("xAxisIndex", series)
        self.assertEqual(series["xAxisId"], "second")
        self.assertEqual(series["data"], [["x1", 10], ["x2", 20]])

    def test_effectscatter_unmatched_xaxis_id_falls_back(self):
        c = (
            EffectScatter()
            .add_xaxis(["a", "b"])
            .extend_axis(
                xaxis={"type": "category", "id": "second"}, xaxis_data=["x1", "x2"]
            )
            .add_yaxis("s", [10, 20], xaxis_id="missing")
        )
        series = json.loads(c.dump_options())["series"][0]
        self.assertNotIn("xAxisIndex", series)
        self.assertEqual(series["xAxisId"], "missing")
        self.assertEqual(series["data"], [["a", 10], ["b", 20]])

    def test_effectscatter_extend_axis_none_data_falls_back(self):
        c = (
            EffectScatter()
            .add_xaxis(["a", "b"])
            .extend_axis(xaxis=opts.AxisOpts())
            .add_yaxis("s", [10, 20], xaxis_index=1)
        )
        self.assertEqual(c.options["series"][0]["data"], [["a", 10], ["b", 20]])

    def test_effectscatter_scalar_pairing_unchanged(self):
        c = EffectScatter().add_xaxis(["a", "b"]).add_yaxis("s", [10, 20])
        self.assertEqual(c.options["series"][0]["data"], [["a", 10], ["b", 20]])

    def test_effectscatter_bool_xaxis_index_does_not_select_axis(self):
        for flag in (True, False):
            with self.subTest(xaxis_index=flag):
                c = (
                    EffectScatter()
                    .add_xaxis(["a", "b"])
                    .extend_axis(xaxis=opts.AxisOpts(), xaxis_data=["x1", "x2"])
                    .add_yaxis("s", [10, 20], xaxis_index=flag)
                )
                self.assertEqual(c.options["series"][0]["data"], [["a", 10], ["b", 20]])

    def test_effectscatter_negative_xaxis_index_falls_back(self):
        c = (
            EffectScatter()
            .add_xaxis(["a", "b"])
            .extend_axis(xaxis=opts.AxisOpts(), xaxis_data=["x1", "x2"])
            .add_yaxis("s", [10, 20], xaxis_index=-1)
        )
        self.assertEqual(c.options["series"][0]["data"], [["a", 10], ["b", 20]])

    def test_effectscatter_out_of_range_xaxis_index_falls_back(self):
        c = (
            EffectScatter()
            .add_xaxis(["a", "b"])
            .add_yaxis("s", [10, 20], xaxis_index=99)
        )
        self.assertEqual(c.options["series"][0]["data"], [["a", 10], ["b", 20]])

    def test_effectscatter_none_xaxis_option_handled(self):
        c = EffectScatter().add_xaxis(["a", "b"])
        c.options["xAxis"] = None
        c.add_yaxis("s", [10, 20], xaxis_id="second")
        self.assertEqual(c.options["series"][0]["data"], [["a", 10], ["b", 20]])

    def test_effectscatter_grid_manual_index_re_pairs_global_axis(self):
        first = Bar().add_xaxis(["P", "Q"]).add_yaxis("first", [1, 2])
        s = (
            EffectScatter()
            .add_xaxis(["A", "B"])
            .extend_axis(
                xaxis={"type": "category", "id": "target"}, xaxis_data=["X", "Y", "Z"]
            )
            .add_yaxis("points", [3, 4], xaxis_index=1, yaxis_index=1)
        )
        standalone = s.dump_options()
        grid = (
            Grid()
            .add(first, opts.GridOpts(pos_bottom="65%"))
            .add(s, opts.GridOpts(pos_top="60%"), is_control_axis_index=True)
        )
        series = json.loads(grid.dump_options())["series"]
        self.assertEqual(series[1]["xAxisIndex"], 1)
        self.assertEqual(series[1]["data"], [["A", 3], ["B", 4]])
        self.assertEqual(s.dump_options(), standalone)

    def test_effectscatter_grid_automatic_index_after_xaxis_index_and_id(self):
        for kwargs in ({"xaxis_index": 1}, {"xaxis_id": "target"}):
            with self.subTest(kwargs=kwargs):
                s = (
                    EffectScatter()
                    .add_xaxis(["A", "B"])
                    .extend_axis(
                        xaxis={"type": "category", "id": "target"},
                        xaxis_data=["X", "Y", "Z"],
                    )
                    .add_yaxis("points", [3, 4, 5], **kwargs)
                )
                automatic = Grid().add(s, opts.GridOpts())
                series = json.loads(automatic.dump_options())["series"][0]
                self.assertEqual(series["xAxisIndex"], 0)
                self.assertEqual(series["data"], [["A", 3], ["B", 4]])

                manual = Grid().add(s, opts.GridOpts(), is_control_axis_index=True)
                manual_series = json.loads(manual.dump_options())["series"][0]
                self.assertEqual(manual_series["data"], [["X", 3], ["Y", 4], ["Z", 5]])

    def test_effectscatter_overlap_in_grid_uses_host_axis(self):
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
            EffectScatter()
            .add_xaxis(["A", "B"])
            .extend_axis(xaxis=opts.AxisOpts(), xaxis_data=["X", "Y", "Z"])
            .add_yaxis("overlapped", [3, 4], xaxis_index=1, yaxis_index=1)
        )
        standalone = child.dump_options()
        host.overlap(child)
        grid = (
            Grid()
            .add(first, opts.GridOpts(pos_bottom="65%"))
            .add(host, opts.GridOpts(pos_top="60%"), is_control_axis_index=True)
        )
        series = json.loads(grid.dump_options())["series"]
        self.assertEqual(series[1]["data"], [2, 4])
        self.assertEqual(series[2]["data"], [["A", 3], ["B", 4]])
        self.assertEqual(child.dump_options(), standalone)

    def test_effectscatter_empty_base_preserves_full_coordinate_rows(self):
        points = [["X", 3], ["Y", 4]]
        s = (
            EffectScatter()
            .add_xaxis([])
            .extend_axis(xaxis={"type": "category"}, xaxis_data=["X", "Y"])
            .add_yaxis("points", points, xaxis_index=1)
            .add_yaxis("scalars", [3, 4], xaxis_index=1)
        )
        grid = Grid().add(s, opts.GridOpts(), is_control_axis_index=True)
        for chart in (s, grid):
            series = json.loads(chart.dump_options())["series"]
            self.assertEqual(series[0]["data"], points)
            self.assertEqual(series[1]["data"], points)

    def test_effectscatter_grid_preserves_user_edited_and_removed_points(self):
        s_removed = (
            EffectScatter()
            .add_xaxis(["A", "B"])
            .extend_axis(xaxis=opts.AxisOpts(), xaxis_data=["X", "Y"])
            .add_yaxis("points", [3, 4], xaxis_index=1)
        )
        s_removed.options["series"][0]["data"].pop()
        grid_removed = Grid().add(
            s_removed, opts.GridOpts(), is_control_axis_index=True
        )
        self.assertEqual(grid_removed.options["series"][0]["data"], [["X", 3]])

        first = Bar().add_xaxis(["P"]).add_yaxis("first", [1])
        s_edited = (
            EffectScatter()
            .add_xaxis(["A", "B"])
            .extend_axis(xaxis=opts.AxisOpts(), xaxis_data=["X", "Y"])
            .add_yaxis("points", [3, 4], xaxis_index=1, yaxis_index=1)
        )
        s_edited.options["series"][0]["data"][0][1] = 9
        grid_edited = (
            Grid()
            .add(first, opts.GridOpts())
            .add(s_edited, opts.GridOpts(), is_control_axis_index=True)
        )
        self.assertEqual(grid_edited.options["series"][1]["data"], [["X", 9], ["Y", 4]])

    def test_effectscatter_preserves_legacy_zip_data_format(self):
        s = (
            EffectScatter()
            .add_xaxis(["A", "B"])
            .extend_axis(xaxis=opts.AxisOpts(), xaxis_data=["X", "Y"])
            .add_yaxis("points", [[10, 20], [30, 40]], xaxis_index=1)
        )
        self.assertEqual(
            s.options["series"][0]["data"], [["X", [10, 20]], ["Y", [30, 40]]]
        )

    def test_effectscatter_direct_overlap_uses_host_axis_and_keeps_child(self):
        for kwargs in ({"xaxis_index": 1}, {"xaxis_id": "target"}):
            with self.subTest(kwargs=kwargs):
                host = (
                    Bar()
                    .add_xaxis(["P", "Q"])
                    .extend_axis(
                        xaxis={"type": "category", "id": "target", "position": "top"},
                        xaxis_data=["A", "B"],
                    )
                    .add_yaxis("host", [1, 2])
                )
                child = (
                    EffectScatter()
                    .add_xaxis(["A", "B"])
                    .extend_axis(
                        xaxis={"type": "category", "id": "target", "position": "top"},
                        xaxis_data=["X", "Y"],
                    )
                    .add_yaxis("points", [3, 4], **kwargs)
                )
                standalone = child.dump_options()
                host.overlap(child)
                series = json.loads(host.dump_options())["series"]
                self.assertEqual(series[1]["data"], [["A", 3], ["B", 4]])
                self.assertEqual(child.dump_options(), standalone)

    def test_effectscatter_overlap_uses_host_only_xaxis_id(self):
        host = (
            Bar()
            .add_xaxis(["P", "Q"])
            .extend_axis(
                xaxis={"type": "category", "id": "target", "position": "top"},
                xaxis_data=["A", "B"],
            )
            .add_yaxis("host", [1, 2])
        )
        child = (
            EffectScatter()
            .add_xaxis(["X", "Y"])
            .add_yaxis("points", [3, 4], xaxis_id="target")
        )
        standalone = child.dump_options()
        host.overlap(child)
        series = json.loads(host.dump_options())["series"]
        self.assertEqual(series[1]["data"], [["A", 3], ["B", 4]])
        self.assertEqual(child.dump_options(), standalone)

    def test_effectscatter_grid_manual_xaxis_id_after_overlap(self):
        host = (
            Bar()
            .add_xaxis(["P", "Q"])
            .extend_axis(
                xaxis={"type": "category", "id": "target", "position": "top"},
                xaxis_data=["A", "B"],
            )
            .add_yaxis("host", [1, 2])
        )
        child = (
            EffectScatter()
            .add_xaxis(["A", "B"])
            .extend_axis(
                xaxis={"type": "category", "id": "target", "position": "top"},
                xaxis_data=["X", "Y"],
            )
            .add_yaxis("points", [3, 4], xaxis_id="target")
        )
        standalone = child.dump_options()
        grid = Grid().add(
            host.overlap(child), opts.GridOpts(), is_control_axis_index=True
        )
        series = json.loads(grid.dump_options())["series"]
        self.assertEqual(series[1]["xAxisId"], "target")
        self.assertEqual(series[1]["data"], [["A", 3], ["B", 4]])
        self.assertEqual(child.dump_options(), standalone)

    def test_effectscatter_grid_manual_xaxis_id_resolves_global_axis(self):
        first = (
            Bar()
            .add_xaxis(["P", "Q"])
            .extend_axis(
                xaxis={"type": "category", "id": "target", "position": "top"},
                xaxis_data=["G1", "G2"],
            )
            .add_yaxis("first", [1, 2])
        )
        child = (
            EffectScatter()
            .add_xaxis(["A", "B"])
            .add_yaxis("points", [3, 4], xaxis_id="target", yaxis_index=1)
        )
        standalone = child.dump_options()
        grid = (
            Grid()
            .add(first, opts.GridOpts(pos_bottom="65%"))
            .add(child, opts.GridOpts(pos_top="60%"), is_control_axis_index=True)
        )
        series = json.loads(grid.dump_options())["series"]
        self.assertEqual(series[1]["xAxisId"], "target")
        self.assertEqual(series[1]["data"], [["G1", 3], ["G2", 4]])
        self.assertEqual(child.dump_options(), standalone)

    def test_effectscatter_overlap_preserves_caller_edited_rows(self):
        for kwargs in ({"xaxis_index": 1}, {"xaxis_id": "target"}):
            with self.subTest(kwargs=kwargs):
                host = (
                    Bar()
                    .add_xaxis(["P", "Q"])
                    .extend_axis(
                        xaxis={"type": "category", "id": "target", "position": "top"},
                        xaxis_data=["A", "B"],
                    )
                    .add_yaxis("host", [1, 2])
                )
                child = (
                    EffectScatter()
                    .add_xaxis(["A", "B"])
                    .extend_axis(
                        xaxis={"type": "category", "id": "target", "position": "top"},
                        xaxis_data=["X", "Y"],
                    )
                    .add_yaxis("points", [3, 4], **kwargs)
                )
                child.options["series"][0]["data"][0][1] = 99
                standalone = child.dump_options()
                host.overlap(child)
                self.assertEqual(
                    json.loads(host.dump_options())["series"][1]["data"],
                    [["X", 99], ["Y", 4]],
                )
                grid = Grid().add(host, opts.GridOpts(), is_control_axis_index=True)
                self.assertEqual(
                    json.loads(grid.dump_options())["series"][1]["data"],
                    [["X", 99], ["Y", 4]],
                )
                # Post-overlap edits on host must persist in Grid without mutating child.
                host.options["series"][1]["data"][1][1] = 77
                grid_after_host_edit = Grid().add(
                    host, opts.GridOpts(), is_control_axis_index=True
                )
                self.assertEqual(
                    json.loads(grid_after_host_edit.dump_options())["series"][1][
                        "data"
                    ],
                    [["X", 99], ["Y", 77]],
                )
                self.assertEqual(child.dump_options(), standalone)

    def test_effectscatter_overlap_preserves_reordered_host_categories(self):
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
                    EffectScatter()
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

    def test_effectscatter_compatible_x_labels_fast_path_and_exact_types(self):
        host = (
            Bar()
            .add_xaxis(["P", "Q"])
            .extend_axis(xaxis=opts.AxisOpts(), xaxis_data=[True, 1.0])
            .add_yaxis("host", [1, 2])
        )
        child = (
            EffectScatter()
            .add_xaxis(["A", "B"])
            .extend_axis(xaxis=opts.AxisOpts(), xaxis_data=[1, 2])
            .add_yaxis("points", [10, 20], xaxis_index=1)
        )
        indexed = child.options["series"][0]["data"]
        with patch.object(
            scatter_mod, "_same_data", wraps=scatter_mod._same_data
        ) as same_spy:
            self.assertTrue(indexed._has_compatible_x_labels([2, 1]))
            self.assertEqual(same_spy.call_count, 0)

        # 1 vs True / 1.0 must re-pair against the host axis.
        host.overlap(child)
        overlapped = host.options["series"][1]["data"]
        self.assertIs(overlapped[0][0], True)
        self.assertIs(type(overlapped[1][0]), float)
        self.assertEqual(overlapped[1][0], 1.0)

        # Complex/unhashable labels (dict, JsCode) still fall back to _same_data.
        fallback_child = (
            EffectScatter()
            .add_xaxis(["A", "B"])
            .extend_axis(
                xaxis=opts.AxisOpts(),
                xaxis_data=[{"value": "X"}, JsCode("'Y'")],
            )
            .add_yaxis("fallback", [3, 4], xaxis_index=1)
        )
        fallback_data = fallback_child.options["series"][0]["data"]
        with patch.object(
            scatter_mod, "_same_data", wraps=scatter_mod._same_data
        ) as same_spy:
            self.assertTrue(
                fallback_data._has_compatible_x_labels([JsCode("'Y'"), {"value": "X"}])
            )
            self.assertGreater(same_spy.call_count, 0)

    def test_set_series_opts_keeps_the_ripple_effect(self):
        effect = {"show": True, "brushType": "fill", "scale": 10, "period": 1}
        c = (
            EffectScatter()
            .add_xaxis(["a", "b"])
            .add_yaxis(
                "s",
                [1, 2],
                effect_opts=opts.EffectOpts(brush_type="fill", scale=10, period=1),
            )
            .set_series_opts(label_opts=opts.LabelOpts(is_show=False))
        )
        series = json.loads(c.dump_options())["series"][0]
        self.assertFalse(series["label"]["show"])
        self.assertEqual(series["rippleEffect"], effect)

        c.set_series_opts(effect_opts=opts.EffectOpts(scale=5))
        series = json.loads(c.dump_options())["series"][0]
        self.assertEqual(series["rippleEffect"]["scale"], 5)
