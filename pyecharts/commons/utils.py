import re
from numbers import Real

from ..datasets import EXTRA, FILENAMES

_JS_CODE_MARKER = "--x_x--0_0--"
_JS_CODE_PATTERN = re.compile(f'"?{_JS_CODE_MARKER}"?')


class JsCode:
    def __init__(self, js_code: str):
        self.js_code = _JS_CODE_MARKER + js_code + _JS_CODE_MARKER

    def replace(self, pattern: str, repl: str):
        self.js_code = re.sub(pattern, repl, self.js_code)
        return self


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
    # Keep re.sub's return type for str subclasses such as Jinja's Markup.
    if type(html) is not str:
        return _JS_CODE_PATTERN.sub("", html)

    first = html.find(_JS_CODE_MARKER)
    if first == -1:
        return html

    # Include the optional quotes, but keep large data arrays outside the regex.
    start = max(0, first - 1)
    end = html.rfind(_JS_CODE_MARKER) + len(_JS_CODE_MARKER) + 1
    # A slice, the unmatched pieces and their joined result can coexist.
    # For wide spans this costs more than two full strings in a direct sub().
    if 3 * (end - start) > 2 * len(html):
        return _JS_CODE_PATTERN.sub("", html)

    code = _JS_CODE_PATTERN.sub("", html[start:end])
    return "".join((html[:start], code, html[end:]))


def replace_placeholder_with_quotes(html: str) -> str:
    return re.sub(_JS_CODE_MARKER, "", html)


# def _flat(obj):
#     if hasattr(obj, "js_dependencies"):
#         return list(obj.js_dependencies)
#
#     if isinstance(obj, (list, tuple, set)):
#         return obj
#
#     return (obj,)  # tuple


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
