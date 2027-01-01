from math import isfinite

from ... import options as opts
from ... import types
from ...charts.chart import Chart, _name_value_items
from ...globals import ChartType

# Tells a maximum that was left out from an explicit 100
_DEFAULT_MAX = object()


def _get_default_max(data: types.Sequence) -> types.Numeric:
    """
    100, or the largest value if it is higher. ECharts draws every value from the
    maximum up at full width, so a lower maximum would make them look the same.
    """
    result = 100
    for item in data:
        value = item.get("value")
        if isinstance(value, (list, tuple)) and value:
            # ECharts uses the first element of a list
            value = value[0]
        try:
            value = float(value)
        except (TypeError, ValueError):
            continue
        if isfinite(value):
            result = max(result, value)
    return result


class Funnel(Chart):
    """
    <<< Funnel >>>

    Funnel diagram is suitable for one-way analysis of single process
    with standardized business process, long cycle and multiple links.
    Through comparison of business data of each link in the funnel,
    the link where the potential problems can be found intuitively,
    and then decisions can be made.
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
        max_: types.Optional[types.Numeric] = _DEFAULT_MAX,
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
        if max_ is _DEFAULT_MAX:
            max_ = _get_default_max(data)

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
                "max": max_,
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
        return self
