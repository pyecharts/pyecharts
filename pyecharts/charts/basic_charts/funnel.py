from decimal import Decimal
from math import isfinite

from ... import options as opts
from ... import types
from ...charts.chart import Chart, _name_value_items
from ...commons import utils
from ...globals import ChartType
from ...options.series_options import BasicOpts

_DEFAULT_MAX = 100
# Tells a maximum that was left out from an explicit 100
_LEFT_OUT = object()

# If `encode` has no other keys than these, ECharts draws the first element of a list
_VISUAL_KEYS = {
    "tooltip",
    "label",
    "itemName",
    "itemId",
    "itemGroupId",
    "itemChildGroupId",
    "seriesName",
}


class _FunnelSeries(dict):
    """
    The options of a series that know whether `max_` was left out.

    `max` is an ordinary 100 then, but the chart is rendered with the largest value if
    that is higher, because ECharts draws every value from the maximum up at full width.
    Setting `max` ends this, also if it is set to 100.
    """

    def __init__(self, options=(), has_default_max: bool = False):
        super().__init__(options)
        self._has_default_max = has_default_max

    def __setitem__(self, key, value):
        super().__setitem__(key, value)
        if key == "max":
            self._has_default_max = False

    def update(self, *args, **kwargs):
        for key, value in dict(*args, **kwargs).items():
            self[key] = value

    def __ior__(self, other):
        self.update(other)
        return self

    def copy(self):
        # Grid and overlap() use this
        return type(self)(self, self._has_default_max)

    def __reduce__(self):
        # The copy module would set `max` again without this
        return type(self), (dict(self), self._has_default_max)

    def rendered(self) -> dict:
        options = dict(self)
        if self._has_default_max and self.get("max") == _DEFAULT_MAX:
            options["max"] = max([_DEFAULT_MAX, *_get_drawn_values(self)])
        return options


def _get_value_index(encode, first_value) -> types.Optional[int]:
    """
    Get which element of a list ECharts draws, or None if `encode` doesn't tell.
    """
    if encode is None:
        return 0
    if not isinstance(encode, dict):
        return None
    encode = utils.remove_key_with_none_value(encode)
    index = encode.get("value")
    if isinstance(index, list) and len(index) < 2:
        index = index[0] if index else None
    if index is None:
        # The value was left out
        return 0 if _VISUAL_KEYS.issuperset(encode.keys() - {"value"}) else None
    # ECharts ignores an index that the first item doesn't have
    size = len(first_value) if isinstance(first_value, (list, tuple)) else 1
    return index if type(index) is int and index in range(size) else None


def _get_drawn_values(series: dict) -> types.Sequence[types.Numeric]:
    """
    Get the values that ECharts draws, or none if it isn't clear which they are.
    """
    data = series.get("data")
    if not isinstance(data, types.Sequence) or not data:
        return []
    values = [
        item.get("value") if isinstance(item, (BasicOpts, dict)) else item
        for item in data
    ]
    index = _get_value_index(series.get("encode"), values[0])
    if index is None:
        return []

    result = []
    for value in values:
        if isinstance(value, (list, tuple)):
            value = value[index] if index < len(value) else None
        if not isinstance(value, (int, float, Decimal, str)):
            # The integers of NumPy, for example, are sent as null
            continue
        try:
            value = float(value)
        except (ValueError, OverflowError):
            continue
        if isfinite(value):
            result.append(value)
    return result


class Funnel(Chart):
    """
    <<< Funnel >>>

    Funnel diagram is suitable for one-way analysis of single process
    with standardized business process, long cycle and multiple links.
    Through comparison of business data of each link in the funnel,
    the link where the potential problems can be found intuitively,
    and then decisions can be made.

    Without `max_`, the maximum is 100 or the largest value, whichever is higher.
    """

    def add(
        self,
        series_name: str,
        data_pair: types.Sequence[types.Union[types.Sequence, opts.FunnelItem, dict]],
        *,
        color: types.Optional[str] = None,
        color_by: types.Optional[str] = None,
        coordinate_system: types.Optional[str] = None,
        coordinate_system_usage: types.Optional[str] = None,
        coord: types.Union[types.Sequence, types.Numeric, str] = None,
        calendar_index: types.Optional[types.Numeric] = None,
        calendar_id: types.Optional[types.Numeric] = None,
        matrix_index: types.Optional[types.Numeric] = None,
        matrix_id: types.Optional[types.Numeric] = None,
        min_: types.Numeric = 0,
        max_: types.Optional[types.Numeric] = _LEFT_OUT,
        min_size: types.Union[str, types.Numeric] = "0%",
        max_size: types.Union[str, types.Numeric] = "100%",
        orient: str = "vertical",
        sort_: str = "descending",
        gap: types.Numeric = 0,
        is_legend_hover_link: bool = True,
        funnel_align: str = "center",
        label_opts: types.Label = opts.LabelOpts(),
        tooltip_opts: types.Tooltip = None,
        itemstyle_opts: types.ItemStyle = None,
        emphasis_opts: types.Emphasis = None,
        selected_mode: types.Union[bool, str] = False,
        z_level: types.Numeric = 0,
        z: types.Numeric = 2,
        pos_top: types.Union[str, types.Numeric, None] = None,
        pos_left: types.Union[str, types.Numeric, None] = None,
        pos_bottom: types.Union[str, types.Numeric, None] = None,
        pos_right: types.Union[str, types.Numeric, None] = None,
        width: types.Union[str, types.Numeric, None] = None,
        height: types.Union[str, types.Numeric, None] = None,
        dataset_index: types.Optional[types.Numeric] = None,
        encode: types.Union[types.JSFunc, dict, None] = None,
        markpoint_opts: types.MarkPoint = None,
        markline_opts: types.MarkLine = None,
        markarea_opts: types.MarkArea = None,
    ):
        self._append_color(color)
        # An empty sequence is kept as well, items can be added to it later
        data = _name_value_items(data_pair) or data_pair
        names = [item.get("name") for item in data]
        self._extend_unique_legend(name for name in names if name is not None)

        self.options.get("series").append(
            {
                "type": ChartType.FUNNEL,
                "name": series_name,
                "data": data,
                "colorBy": color_by,
                "coordinateSystem": coordinate_system,
                "coordinateSystemUsage": coordinate_system_usage,
                "coord": coord,
                "calendarIndex": calendar_index,
                "calendarId": calendar_id,
                "matrixIndex": matrix_index,
                "matrixId": matrix_id,
                "min": min_,
                "max": _DEFAULT_MAX if max_ is _LEFT_OUT else max_,
                "minSize": min_size,
                "maxSize": max_size,
                "orient": orient,
                "sort": sort_,
                "gap": gap,
                "legendHoverLink": is_legend_hover_link,
                "funnelAlign": funnel_align,
                "label": label_opts,
                "tooltip": tooltip_opts,
                "itemStyle": itemstyle_opts,
                "emphasis": emphasis_opts,
                "selectedMode": selected_mode,
                "zlevel": z_level,
                "z": z,
                "left": pos_left,
                "right": pos_right,
                "top": pos_top,
                "bottom": pos_bottom,
                "width": width,
                "height": height,
                "datasetIndex": dataset_index,
                "encode": encode,
                "markPoint": markpoint_opts,
                "markLine": markline_opts,
                "markArea": markarea_opts,
            }
        )
        if max_ is _LEFT_OUT:
            series = self.options["series"]
            series[-1] = _FunnelSeries(series[-1], has_default_max=True)
        return self
