import copy
import datetime
import uuid
from math import isfinite

import simplejson as json
from jinja2 import Environment

from ..commons import utils
from ..datasets import EXTRA, FILENAMES, NO_MAPS
from ..globals import CurrentConfig, Locale, RenderType, ThemeType, DefaultLocale
from ..options import InitOpts, RenderOpts
from ..options.series_options import BasicOpts, AnimationOpts
from ..render import engine
from ..types import Numeric, Optional, Sequence, Union
from .mixins import ChartMixin


def _is_same_json(first: str, second: str) -> bool:
    # Neither the order of the keys nor 1 instead of 1.0 makes a difference.
    # NaN isn't equal to itself, so it is compared as text.
    return first == second or json.loads(first, parse_constant=str) == json.loads(
        second, parse_constant=str
    )


def _has_map_file(name: str) -> bool:
    # .get() instead of [name] or `in`, which also find similar names
    is_registered = FILENAMES.get(name) not in (None, NO_MAPS.get(name))
    return is_registered or any(name in files for files in EXTRA.values())


class Base(ChartMixin):
    """
    `Base` is the root class for all graphical class, it provides
    part of the initialization parameters and common methods
    """

    def __init__(
        self,
        init_opts: Union[InitOpts, dict] = InitOpts(),
        render_opts: Union[RenderOpts, dict] = RenderOpts(),
    ):
        _opts = init_opts
        if isinstance(init_opts, InitOpts):
            _opts = init_opts.opts

        _render_opts = render_opts
        if isinstance(render_opts, RenderOpts):
            _render_opts = render_opts.opts

        self.width = _opts.get("width", "900px")
        self.height = _opts.get("height", "500px")
        self.horizontal_center = (
            "text-align:center; margin: auto"
            if _opts.get("is_horizontal_center", False)
            else ""
        )
        self.renderer = _opts.get("renderer", RenderType.CANVAS)
        self.locale = (
            CurrentConfig.LOCALE if
            getattr(Locale, CurrentConfig.LOCALE, False)
            else DefaultLocale
        )
        self.page_title = _opts.get("page_title", CurrentConfig.PAGE_TITLE)
        self.theme = _opts.get("theme", ThemeType.WHITE)
        self.chart_id = _opts.get("chart_id") or uuid.uuid4().hex
        self.fill_bg = _opts.get("fill_bg", False)
        self.bg_color = _opts.get("bg_color")

        self.options: dict = {}
        self.render_options: dict = {}
        self.js_host: str = _opts.get("js_host") or CurrentConfig.ONLINE_HOST
        self.js_functions: utils.OrderedSet = utils.OrderedSet()
        self.js_dependencies: utils.OrderedSet = utils.OrderedSet("echarts")
        self.js_events: utils.OrderedSet = utils.OrderedSet()
        self.options.update(backgroundColor=self.bg_color)
        if isinstance(_opts.get("animationOpts", AnimationOpts()), dict):
            self.options.update(_opts.get("animationOpts", AnimationOpts().opts))
        else:
            self.options.update(_opts.get("animationOpts", AnimationOpts()).opts)
        self.options.update(aria=_opts.get("ariaOpts"))

        self._is_geo_chart: bool = False
        self._geo_json_name: Optional[str] = None
        self._geo_json: Optional[dict] = None
        # The custom maps of the charts in a Grid or Timeline as JSON, by name
        self._inner_custom_maps: dict = {}
        # The names of the maps that these charts drew when they were added
        self._inner_map_names: set = set()

        self.render_options.update(embed_js=bool(_render_opts.get("embed_js")))
        self._render_cache: dict = dict()

    def use_echarts_stat(self):
        self.js_dependencies.add("echarts-stat")
        return self

    def get_chart_id(self) -> str:
        return self.chart_id

    def get_options(self) -> dict:
        return _fit_funnel_max(
            _bind_lines_to_xaxis(utils.remove_key_with_none_value(self.options))
        )

    def dump_options(self) -> str:
        contents = json.dumps(
            self.get_options(), indent=4, default=default, ignore_nan=True
        )
        return utils.replace_placeholder(utils.unescape_js_code(contents))

    def dump_options_with_quotes(self) -> str:
        return utils.replace_placeholder_with_quotes(
            json.dumps(self.get_options(), indent=4, default=default, ignore_nan=True)
        )

    def render(
        self,
        path: str = "render.html",
        template_name: str = "simple_chart.html",
        env: Optional[Environment] = None,
        **kwargs,
    ) -> str:
        self._prepare_render()
        return engine.render(self, path, template_name, env, **kwargs)

    def render_embed(
        self,
        template_name: str = "simple_chart.html",
        env: Optional[Environment] = None,
        **kwargs,
    ) -> str:
        self._prepare_render()
        return engine.render_embed(self, template_name, env, **kwargs)

    def render_notebook(self):
        self.chart_id = uuid.uuid4().hex
        self._prepare_render()
        return engine.render_notebook(
            self, "nb_jupyter_notebook.html", "nb_jupyter_lab.html"
        )

    def _get_map_names(self) -> set:
        """The names of the maps that this chart draws, custom ones included"""
        names = set(self._inner_map_names)
        for key in ("geo", "geo3D", "series"):
            items = (self.options or {}).get(key) or []
            for item in items if isinstance(items, list) else [items]:
                names.add(item.get("map"))
        return names

    def _get_custom_maps(self) -> dict:
        """The custom maps of this chart as JSON, by name"""
        maps = dict(self._inner_custom_maps)
        if self._geo_json_name and self._geo_json:
            maps[self._geo_json_name] = utils.dump_geo_json(self._geo_json)
        return maps

    def _add_custom_maps(self, chart: "Base"):
        """
        Take over the custom maps of a chart that becomes a part of this one.
        They are kept as JSON, so later changes of the caller's data don't count.
        """
        known, maps = self._inner_custom_maps, chart._get_custom_maps()
        for name in known.keys() & maps.keys():
            if not _is_same_json(known[name], maps[name]):
                raise ValueError(
                    f"There are two different custom maps with the name {name!r}. "
                    "ECharts has one map per name, please rename one of them"
                )
        drawn, new = self._get_map_names(), chart._get_map_names()
        for name in {**known, **maps}:
            # A chart that uses the name without a GeoJSON of its own
            is_used_elsewhere = (name in drawn and name not in known) or (
                name in new and name not in maps
            )
            if is_used_elsewhere and _has_map_file(name):
                raise ValueError(
                    f"The custom map {name!r} has the same name as a built-in or "
                    "registered map that is used here too. ECharts has one map per "
                    "name, please rename the custom map"
                )
        known.update(maps)
        self._inner_map_names |= new

    @property
    def _custom_map_contents(self) -> list:
        return list(self._get_custom_maps().items())

    def _use_theme(self):
        if self.theme not in ThemeType.BUILTIN_THEMES:
            self.js_dependencies.add(self.theme)

    def _prepare_render(self):
        self.json_contents = self.dump_options()
        self._use_theme()

        self._render_cache.clear()
        if self.render_options.get("embed_js"):
            self._render_cache[
                "javascript"
            ] = self.load_javascript().load_javascript_contents()


def _bind_lines_to_xaxis(options: dict) -> dict:
    """
    Write the axis index of lines that only have an `xAxisId`. ECharts fails to
    draw an unknown ID, which gets the first axis. In a Timeline, the index of
    another frame would take precedence over the ID. The options of the chart keep
    only the ID, as Overlap or Grid can still add the axis later.
    """
    if not isinstance(options, dict):
        return options
    result = dict(options)
    # Timeline keeps the options of its charts one level deeper.
    if isinstance(options.get("baseOption"), dict):
        result["baseOption"] = _bind_lines_to_xaxis(options["baseOption"])
        result["options"] = [
            _bind_lines_to_xaxis(frame) for frame in options.get("options") or []
        ]
        return result
    axes, series = options.get("xAxis"), options.get("series")
    if not axes or not isinstance(series, list):
        return result
    axes = axes if isinstance(axes, list) else [axes]

    def bind(item):
        if not isinstance(item, dict) or item.get("type") != "line":
            return item
        if item.get("xAxisId") is None or item.get("xAxisIndex") is not None:
            return item
        index = utils.find_axis_index(axes, item["xAxisId"])
        return {**item, "xAxisIndex": index or 0}

    result["series"] = [bind(item) for item in series]
    return result


class _DefaultFunnelMax(int):
    """The maximum of a funnel without `max_`, which can still grow with the data."""


def _fit_funnel_max(options: dict) -> dict:
    """
    Raise the default maximum of funnels to their largest value, in place. ECharts
    draws every value from the maximum up at full width, so they would look the same.
    The options of the chart keep the default, as the data can still change.
    """
    if not isinstance(options, dict):
        return options
    # Timeline keeps the options of its charts one level deeper.
    for part in [options, options.get("baseOption"), *options.get("options", [])]:
        series = part.get("series") if isinstance(part, dict) else None
        for item in series if isinstance(series, list) else []:
            if isinstance(item, dict) and isinstance(
                item.get("max"), _DefaultFunnelMax
            ):
                item["max"] = max([int(item["max"]), *_get_funnel_values(item)])
    return options


def _get_funnel_values(series: dict) -> Sequence[Numeric]:
    """
    The values that ECharts draws, or none if `encode` doesn't tell which they are.
    """
    data = series.get("data")
    if not isinstance(data, list) or not data:
        return []
    values = [
        item.get("value") if isinstance(item, (BasicOpts, dict)) else item
        for item in data
    ]

    # Which element of a list is the value
    index, encode = 0, series.get("encode")
    if encode:
        index = encode.get("value") if isinstance(encode, dict) else None
        if isinstance(index, list) and len(index) == 1:
            index = index[0]
        # ECharts ignores an index that the first item doesn't have
        size = len(values[0]) if isinstance(values[0], (list, tuple)) else 1
        if type(index) is not int or index not in range(size):
            return []

    result = []
    for value in values:
        if isinstance(value, (list, tuple)):
            value = value[index] if index < len(value) else None
        try:
            value = float(value)
        except (TypeError, ValueError):
            continue
        if isfinite(value):
            result.append(value)
    return result


def default(o):
    if isinstance(o, (datetime.date, datetime.datetime)):
        return o.isoformat()
    if isinstance(o, utils.JsCode):
        # Work on a copy: the same JsCode can be dumped more than once (a chart
        # rendered twice, or one formatter shared by several charts). Mutating
        # it would turn "\\n" into a real newline that the next dump strips.
        return (
            copy.copy(o)
            .replace("\\n|\\t", "")
            .replace(r"\\n", "\n")
            .replace(r"\\t", "\t")
            .js_code
        )
    if isinstance(o, BasicOpts):
        if isinstance(o.opts, Sequence):
            return [utils.remove_key_with_none_value(item) for item in o.opts]
        else:
            return utils.remove_key_with_none_value(o.opts)
