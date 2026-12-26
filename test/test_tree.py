import json
import unittest
from unittest.mock import patch

from pyecharts import options as opts
from pyecharts.charts import Tree

TEST_DATA = [
    {
        "children": [
            {"name": "B"},
            {
                "children": [{"children": [{"name": "I"}], "name": "E"}, {"name": "F"}],
                "name": "C",
            },
            {
                "children": [
                    {"children": [{"name": "J"}, {"name": "K"}], "name": "G"},
                    {"name": "H"},
                ],
                "name": "D",
            },
        ],
        "name": "A",
    }
]


class TestTreeChart(unittest.TestCase):
    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_tree_base(self, fake_writer):
        c = Tree().add("", TEST_DATA)
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertEqual(c.theme, "white")
        self.assertEqual(c.renderer, "canvas")

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_tree_collapse_interval(self, fake_writer):
        c = Tree().add("", TEST_DATA, collapse_interval=1)
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertEqual(c.theme, "white")
        self.assertEqual(c.renderer, "canvas")

    def test_collapse_interval_is_local_to_each_tree(self):
        branch = {"name": "branch", "children": [{"name": "leaf"}]}
        data = [{"name": "root", "children": [branch, branch]}]
        original = Tree().add("", data)
        chart = Tree().add("", data, collapse_interval=2)

        self.assertNotIn("collapsed", branch)
        self.assertEqual(json.loads(original.dump_options())["series"][0]["data"], data)
        children = json.loads(chart.dump_options())["series"][0]["data"][0]["children"]
        self.assertIs(children[0]["collapsed"], True)
        self.assertEqual(children[1], branch)

    def test_collapse_interval_with_tree_items(self):
        branch = opts.TreeItem(name="branch", children=[opts.TreeItem(name="leaf")])
        root = opts.TreeItem(name="root", children=[branch])
        chart = Tree().add("", [root], collapse_interval=1)

        child = json.loads(chart.dump_options())["series"][0]["data"][0]["children"][0]
        self.assertIs(child["collapsed"], True)
        self.assertEqual(child["children"], [{"name": "leaf"}])
        self.assertNotIn("collapsed", branch.opts)

    def test_collapse_interval_with_tuple_data(self):
        data = ({"name": "root", "children": ({"name": "child"},)},)
        chart = Tree().add("", data, collapse_interval=1)
        root = json.loads(chart.dump_options())["series"][0]["data"][0]
        self.assertIs(root["children"][0]["collapsed"], True)

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_tree_options(self, fake_writer):
        c = Tree().add(
            series_name="tree",
            data=TEST_DATA,
            orient="BT",
            initial_tree_depth=1,
            label_opts=opts.LabelOpts(),
            leaves_opts=opts.TreeLeavesOpts(),
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertIn("orient", content)
        self.assertIn("initialTreeDepth", content)
        self.assertIn("label", content)
        self.assertIn("leaves", content)
