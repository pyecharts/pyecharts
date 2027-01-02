import json
import unittest
from collections import UserDict, UserList, UserString
from datetime import date
from decimal import Decimal

from pyecharts.commons import utils
from pyecharts.datasets import EXTRA


class TestUtils(unittest.TestCase):
    def test_utils_produce_require_dict(self):
        cfg = utils.produce_require_dict(
            utils.OrderedSet("echarts"), "https://example.com"
        )
        self.assertEqual(
            cfg["config_items"], ["'echarts':'https://example.comecharts.min'"]
        )
        self.assertEqual(cfg["libraries"], ["'echarts'"])

        cfg_1 = utils.produce_require_dict(
            utils.OrderedSet("https://api.map.baidu.com"),
            "https://example.com",
        )
        self.assertEqual(
            cfg_1["config_items"],
            ["'baidu_map_api25':'https://api.map.baidu.com'"],
        )
        self.assertEqual(cfg_1["libraries"], ["'baidu_map_api25'"])

        cfg_2 = utils.produce_require_dict(
            utils.OrderedSet("https://webapi.amap.com"),
            "https://example.com",
        )
        self.assertEqual(
            cfg_2["config_items"],
            ["'amap_map_api23':'https://webapi.amap.com'"],
        )
        self.assertEqual(cfg_2["libraries"], ["'amap_map_api23'"])

    def test_utils_produce_require_dict_with_extra(self):
        global EXTRA
        EXTRA["https://api.baidu.com"] = {
            "https://api.baidu.com/test.min": ["https://api.baidu.com/test.min", "css"]
        }
        cfg_0 = utils.produce_require_dict(
            utils.OrderedSet("https://api.baidu.com/test.min"),
            "https://example.com",
        )
        self.assertEqual(cfg_0["libraries"], ["'https://api.baidu.com/test.min'"])

    def test_js_code(self):
        fn = "function() { console.log('test_js_code') }"
        js_code = utils.JsCode(fn)
        self.assertEqual(js_code.js_code, "--x_x--0_0--{}--x_x--0_0--".format(fn))

    def test_replace_placeholder_keeps_surrounding_text(self):
        first = utils.JsCode("formatLabel").js_code
        second = utils.JsCode("formatValue").js_code
        text = f'["说明", "{first}", "{second}", "tail"]'
        self.assertEqual(
            utils.replace_placeholder(text),
            '["说明", formatLabel, formatValue, "tail"]',
        )
        self.assertEqual(
            utils.replace_placeholder_with_quotes(text),
            '["说明", "formatLabel", "formatValue", "tail"]',
        )

    def test_replace_placeholder_with_data_between_or_after_functions(self):
        first = utils.JsCode("formatX").js_code
        last = utils.JsCode("formatY").js_code
        data = "1,2,3," * 1000
        for middle, tail in ((data, ""), ("", data)):
            text = f'["图例","{first}",{middle}"{last}",{tail}0]'
            self.assertEqual(
                utils.replace_placeholder(text),
                f'["图例",formatX,{middle}formatY,{tail}0]',
            )

    def test_replace_placeholder_at_boundaries(self):
        code = utils.JsCode("fn").js_code
        self.assertEqual(utils.replace_placeholder(code), "fn")
        self.assertEqual(utils.replace_placeholder(f'"{code}"{code}"'), "fnfn")
        self.assertEqual(utils.replace_placeholder('"plain text"'), '"plain text"')
        self.assertEqual(utils.replace_placeholder(""), "")

    def test_replace_placeholder_returns_plain_text_for_str_subclasses(self):
        class TemplateText(str):
            pass

        text = TemplateText("plain text")
        self.assertIs(type(utils.replace_placeholder(text)), str)
        self.assertIs(type(utils.replace_placeholder_with_quotes(text)), str)

    def test_ordered_set(self):
        s = utils.OrderedSet()
        s.add("a", "b", "c")
        self.assertEqual(s.items, ["a", "b", "c"])

    def test_utils_remove_key_with_none_value(self):
        mock_data = [1, 2, 3]
        list_res = utils.remove_key_with_none_value(mock_data)
        assert list_res == mock_data

        mock_data_none = None
        none_res = utils.remove_key_with_none_value(mock_data_none)
        assert none_res == mock_data_none

    def test_dump_geo_json_unwraps_user_containers(self):
        nested = UserDict(
            a=UserList([1, UserDict(b=UserString("</script>"))]), c=(UserList(), None)
        )
        for geo_json in ({"properties": nested}, UserDict(properties=nested)):
            with self.subTest(geo_json=type(geo_json)):
                content = utils.dump_geo_json(geo_json)

                self.assertNotIn("</script>", content)
                self.assertEqual(
                    json.loads(content),
                    {
                        "properties": {
                            "a": [1, {"b": "</script>"}],
                            "c": [[], None],
                        }
                    },
                )

    def test_dump_geo_json_refuses_other_objects(self):
        for value in (Decimal("1.5"), date(2025, 1, 1)):
            with self.subTest(value=value), self.assertRaises(TypeError):
                utils.dump_geo_json({"properties": {"a": value}})

    def test_dump_geo_json_refuses_other_numpy_values(self):
        import numpy as np

        for value in (
            np.complex128(1.5),
            np.clongdouble(1.5),
            # .item() of these two is an int
            np.datetime64("2025-01-01", "ns"),
            np.timedelta64(5, "ns"),
            np.array(5),
            np.array([1, 2]),
        ):
            with self.subTest(value=repr(value)), self.assertRaises(TypeError):
                utils.dump_geo_json({"properties": {"a": value}})

    def test_utils_remove_key_with_none_value_raise_value_error(self):
        import numpy as np
        import pandas as pd

        for value in (np.array([1, 2]), pd.Series([1, 2])):
            with self.subTest(value=type(value)):
                with self.assertRaisesRegex(ValueError, "non-native data structures"):
                    utils.remove_key_with_none_value({"series": [{"data": value}]})
                # Array entries are positional and are passed through unchanged.
                cleaned = utils.remove_key_with_none_value({"data": [value]})
                self.assertIs(cleaned["data"][0], value)

    def test_clean_nested_options_preserves_positions_and_order(self):
        source = {
            "none": None,
            "empty": "",
            "zero": 0,
            "disabled": False,
            "series": (
                {"name": "", "value": [None, "", 0], "itemStyle": {"color": None}},
                {"name": "second", "tags": {"a", "b"}},
            ),
            "data": [],
        }
        cleaned = utils.remove_key_with_none_value(source)
        self.assertEqual(list(cleaned), ["zero", "disabled", "series", "data"])
        self.assertIs(cleaned["disabled"], False)
        self.assertEqual(
            cleaned["series"],
            [
                {"value": [None, "", 0], "itemStyle": {}},
                {"name": "second", "tags": list(source["series"][1]["tags"])},
            ],
        )
        self.assertEqual(cleaned["data"], [])

    def test_clean_nested_options_detaches_repeated_rows(self):
        point = {"value": [1, 2], "name": None}
        source = {"series": [{"data": [point, point]}]}
        cleaned = utils.remove_key_with_none_value(source)
        rows = cleaned["series"][0]["data"]
        rows[0]["value"][0] = 42
        self.assertEqual(rows[1], {"value": [1, 2]})
        self.assertEqual(point, {"value": [1, 2], "name": None})

    def test_clean_nested_options_respects_container_iteration(self):
        class ReversedDict(dict):
            def items(self):
                return reversed(list(super().items()))

        class ReversedList(list):
            def __iter__(self):
                return reversed(self)

        source = ReversedDict(first=None, values=ReversedList([0, 1]), last=True)
        cleaned = utils.remove_key_with_none_value(source)
        self.assertEqual(list(cleaned), ["last", "values"])
        self.assertEqual(cleaned["values"], [1, 0])
