import re
import sys
from collections import UserDict, UserList, UserString
from numbers import Real

from jinja2.utils import htmlsafe_json_dumps

from ..datasets import EXTRA, FILENAMES


class JsCode:
    def __init__(self, js_code: str):
        self.js_code = "--x_x--0_0--" + js_code + "--x_x--0_0--"

    def replace(self, pattern: str, repl: str):
        self.js_code = re.sub(pattern, repl, self.js_code)
        return self


def unescape_js_code(text: str) -> str:
    """Replace the JSON strings that hold JsCode with the code itself."""
    return re.sub(
        '"--x_x--0_0--(.*?)--x_x--0_0--"',
        lambda match: re.sub(r'\\(["\\])', r"\1", match.group(1)),
        text,
    )


class OrderedSet:
    def __init__(self, *args):
        self._values = dict()
        self.items = []
        for a in args:
            self.add(a)

    def add(self, *items):
        for item in items:
            if not self._values.get(item, False):
                self._values.update({item: True})
                self.items.append(item)


def produce_require_dict(js_dependencies, js_host) -> dict:
    confs, libraries = [], []
    for name in js_dependencies.items:
        if name.startswith("https://api.map.baidu.com"):
            confs.append("'baidu_map_api{}':'{}'".format(len(name), name))
            libraries.append("'baidu_map_api{}'".format(len(name)))
        if name.startswith("https://webapi.amap.com"):
            confs.append("'amap_map_api{}':'{}'".format(len(name), name))
            libraries.append("'amap_map_api{}'".format(len(name)))
        if name in FILENAMES:
            f, _ = FILENAMES[name]
            confs.append("'{}':'{}{}'".format(name, js_host, f))
            libraries.append("'{}'".format(name))
        else:
            for url, files in EXTRA.items():
                if name in files:
                    f, _ = files[name]
                    confs.append("'{}':'{}{}'".format(name, url, f))
                    libraries.append("'{}'".format(name))
                    break
    return dict(config_items=confs, libraries=libraries)


def replace_placeholder(html: str) -> str:
    return re.sub('"?--x_x--0_0--"?', "", html)


def replace_placeholder_with_quotes(html: str) -> str:
    return re.sub("--x_x--0_0--", "", html)


# def _flat(obj):
#     if hasattr(obj, "js_dependencies"):
#         return list(obj.js_dependencies)
#
#     if isinstance(obj, (list, tuple, set)):
#         return obj
#
#     return (obj,)  # tuple


# The kinds of NumPy scalars that are ordinary JSON numbers or booleans
_NUMPY_KINDS = {"b": bool, "i": int, "u": int, "f": float}


def _unwrap(value):
    if isinstance(value, (UserDict, UserList, UserString)):
        return value.data
    # Not .item(): it returns a long double as a long double again. Whoever
    # passes a NumPy scalar has imported NumPy, so it is not a dependency.
    numpy = sys.modules.get("numpy")
    if numpy is not None and isinstance(value, numpy.generic):
        convert = _NUMPY_KINDS.get(value.dtype.kind)
        if convert is not None:
            return convert(value)
    raise TypeError(f"Object of type {type(value).__name__} is not JSON serializable")


def dump_geo_json(geo_json) -> str:
    """Dump a custom map as JSON that is safe inside a script tag."""
    return htmlsafe_json_dumps(geo_json, default=_unwrap)


def _expand(dict_generator):
    return dict(list(dict_generator))


def _clean_dict(mydict):
    for key, value in mydict.items():
        if value is not None:
            if isinstance(value, dict):
                value = _expand(_clean_dict(value))

            elif isinstance(value, (list, tuple, set)):
                value = list(_clean_array(value))

            # Not elegant, but effective and less code-intrusive.
            elif type(value).__name__ in ["ndarray", "Series"]:
                raise ValueError(
                    "Can't use non-native data structures "
                    "as axis data to render chart"
                )

            elif isinstance(value, str) and not value:
                # delete key with empty string
                continue

            yield key, value


def _clean_array(myarray):
    for value in myarray:
        if isinstance(value, dict):
            yield _expand(_clean_dict(value))

        elif isinstance(value, (list, tuple, set)):
            yield list(_clean_array(value))

        else:
            yield value


def _axis_id_key(axis_id) -> str:
    # JavaScript has one number type, so 7.0 becomes "7". Strings stay as they are.
    if isinstance(axis_id, Real) and axis_id == axis_id // 1:
        return str(int(axis_id))
    return str(axis_id)


def find_axis_index(axes, axis_id):
    """Index of the axis with this ID. ECharts compares IDs as strings, so 7 is "7"."""
    if axis_id is None:
        return None
    key = _axis_id_key(axis_id)
    for index, axis in enumerate(axes):
        if not isinstance(axis, dict) or axis.get("id") is None:
            continue
        if _axis_id_key(axis["id"]) == key:
            return index
    return None


def remove_key_with_none_value(incoming_dict):
    if isinstance(incoming_dict, dict):
        return _expand(_clean_dict(incoming_dict))
    elif incoming_dict:
        return incoming_dict
    else:
        return None
