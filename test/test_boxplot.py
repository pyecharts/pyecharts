import unittest
from decimal import Decimal, FloatOperation, localcontext
from unittest.mock import patch

try:
    import numpy as np
except ImportError:  # pragma: no cover
    np = None

from pyecharts import options as opts
from pyecharts.charts import Boxplot


class TestBoxplotChart(unittest.TestCase):

    def test_prepare_data_keeps_missing_groups_aligned(self):
        for missing in (None, [], [None], [1, None, 3]):
            with self.subTest(missing=missing):
                self.assertEqual(
                    Boxplot.prepare_data([missing, [1, 2, 3]]),
                    [[], [1, 1, 2, 3, 3]],
                )

    def test_prepare_data_decimal_quartiles(self):
        sample = list(map(Decimal, ["0.1", "0.2", "0.3", "0.4"]))
        expected = list(map(Decimal, ["0.1", "0.125", "0.25", "0.375", "0.4"]))
        self.assertEqual(Boxplot.prepare_data([sample]), [expected])
        with localcontext() as ctx:
            ctx.traps[FloatOperation] = True
            self.assertEqual(Boxplot.prepare_data([sample]), [expected])

    def test_prepare_data_nonfinite_decimals_keep_groups_aligned(self):
        for sample in (
            [Decimal("-Infinity"), Decimal("Infinity")],
            [Decimal("Infinity")],
            [Decimal("NaN"), Decimal("1")],
            [Decimal("sNaN")],
        ):
            with self.subTest(sample=sample):
                self.assertEqual(
                    Boxplot.prepare_data([sample, [1, 2, 3]]),
                    [[], [1, 1, 2, 3, 3]],
                )

    def test_prepare_data_nonfinite_floats_keep_groups_aligned(self):
        for value in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=value):
                self.assertEqual(
                    Boxplot.prepare_data([[4, value, 1, 3, 2], [1, 2, 3]]),
                    [[], [1, 1, 2, 3, 3]],
                )

    @unittest.skipIf(np is None, "NumPy is not installed")
    def test_prepare_data_nonfinite_numpy_floats_keep_groups_aligned(self):
        sample = [11, np.float32("nan"), 9, 8, 7, 6, 5, 4, 3, 2, 1]
        self.assertEqual(
            Boxplot.prepare_data([sample, [1, 2, 3]]),
            [[], [1, 1, 2, 3, 3]],
        )
        for dtype in (np.float16, np.float32, np.float64, np.longdouble):
            for value in ("nan", "inf", "-inf"):
                with self.subTest(dtype=dtype.__name__, value=value):
                    self.assertEqual(
                        Boxplot.prepare_data(
                            [[1, 2, 3], [4, dtype(value), 1, 3, 2], [1, 2, 3]]
                        ),
                        [[1, 1, 2, 3, 3], [], [1, 1, 2, 3, 3]],
                    )

    @unittest.skipIf(np is None, "NumPy is not installed")
    def test_prepare_data_finite_numpy_values(self):
        for dtype in (np.float16, np.float32, np.float64, np.longdouble, np.int64):
            with self.subTest(dtype=dtype.__name__):
                sample = [dtype(v) for v in (2, 7, 4, 6)]
                self.assertEqual(
                    Boxplot.prepare_data([sample]),
                    [[2, 2.5, 5, 6.75, 7]],
                )

    def test_prepare_data_short_samples(self):
        self.assertEqual(
            Boxplot.prepare_data([[7], [8, 2], [2, 7, 4, 6]]),
            [
                [7, 7, 7, 7, 7],
                [2, 2, 5, 8, 8],
                [2, 2.5, 5, 6.75, 7],
            ],
        )

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_boxplot_base(self, fake_writer):
        v1 = [
            [850, 740, 900, 1070, 930, 850, 950, 980, 980, 880, 1000, 980],
            [960, 940, 960, 940, 880, 800, 850, 880, 900, 840, 830, 790],
        ]
        v2 = [
            [890, 810, 810, 820, 800, 770, 760, 740, 750, 760, 910, 920],
            [890, 840, 780, 810, 760, 810, 790, 810, 820, 850, 870, 870],
        ]
        c = Boxplot()
        c.add_xaxis(["expr1", "expr2"]).add_yaxis(
            "A", c.prepare_data(v1), box_width=40
        ).add_yaxis("B", c.prepare_data(v2))
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertEqual(c.theme, "white")
        self.assertEqual(c.renderer, "canvas")
        self.assertIn("boxWidth", content)

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_boxplot_base_v1(self, fake_writer):
        v1 = [
            [1000, 1000, 1000],
            [200, 200, 200],
        ]
        v2 = [
            [1000, 1000, 1000],
            [200, 200, 200],
        ]
        c = Boxplot()
        c.add_xaxis(["expr1", "expr2"]).add_yaxis(
            "A", c.prepare_data(v1), box_width=40
        ).add_yaxis("B", c.prepare_data(v2))
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertEqual(c.theme, "white")
        self.assertEqual(c.renderer, "canvas")
        self.assertIn("boxWidth", content)

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_boxplot_base_v2(self, fake_writer):
        v1 = [
            None,
            [200, 200, 200],
        ]
        v2 = [
            [1000, None, 1000],
            [200, 200, 200],
        ]
        c = Boxplot()
        c.add_xaxis(["expr1", "expr2"]).add_yaxis(
            "A", c.prepare_data(v1), box_width=40
        ).add_yaxis("B", c.prepare_data(v2))
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertEqual(c.theme, "white")
        self.assertEqual(c.renderer, "canvas")
        self.assertIn("boxWidth", content)

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_boxplot_item_base(self, fake_writer):
        x_axis = ["expr1", "expr2"]
        v1 = [
            [850, 740, 900, 1070, 930, 850, 950, 980, 980, 880, 1000, 980],
            [960, 940, 960, 940, 880, 800, 850, 880, 900, 840, 830, 790],
        ]
        v2 = [
            [890, 810, 810, 820, 800, 770, 760, 740, 750, 760, 910, 920],
            [890, 840, 780, 810, 760, 810, 790, 810, 820, 850, 870, 870],
        ]
        c = Boxplot()

        series_a = [
            opts.BoxplotItem(name=x_axis[0], value=d) for d in c.prepare_data(v1)
        ]
        series_b = [
            opts.BoxplotItem(name=x_axis[1], value=d) for d in c.prepare_data(v2)
        ]

        c.add_xaxis(xaxis_data=x_axis).add_yaxis("A", series_a).add_yaxis("B", series_b)
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertEqual(c.theme, "white")
        self.assertEqual(c.renderer, "canvas")
