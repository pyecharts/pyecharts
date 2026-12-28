from copy import deepcopy

from ... import options as opts
from ... import types
from ...charts.chart import RectChart
from ...commons.utils import JsCode
from ...globals import ChartType


def _pair_data(x_axis: types.Sequence, y_axis: types.Sequence) -> types.Sequence:
    if len(x_axis) == 0:
        return y_axis
    return [
        (
            [x, *y]
            if isinstance(y, types.Sequence) and not isinstance(y, str)
            else [x, y]
        )
        for x, y in zip(x_axis, y_axis)
    ]


def _same_data(left, right) -> bool:
    # Python treats e.g. 1 and True as equal, but ECharts receives different types.
    if left is right:
        return True
    if isinstance(left, list) and isinstance(right, list):
        return len(left) == len(right) and all(map(_same_data, left, right))
    if type(left) is not type(right):
        return False
    if isinstance(left, JsCode):
        return left.js_code == right.js_code
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(
            _same_data(left[key], right[key]) for key in left
        )
    return left == right


class _IndexedScatterData(list):
    """Keep untruncated Y values with the series across overlap and Grid copies."""

    def __init__(
        self,
        x_axis: types.Sequence,
        y_axis: types.Sequence,
        pair_fn=_pair_data,
    ):
        self._pair_fn = pair_fn
        super().__init__(pair_fn(x_axis, y_axis))
        # Attributes are not part of the list serialized to ECharts.
        self._y_axis = list(y_axis)
        # Point rows can also be edited in place through chart.options.
        self._original_data = deepcopy(list(self))

    def for_grid(self, axes: list, index: int) -> types.Sequence:
        if not _same_data(self, self._original_data):
            return self
        if (
            isinstance(index, int)
            and not isinstance(index, bool)
            and 0 <= index < len(axes)
        ):
            values = axes[index].get("data")
            if values is not None:
                return self._pair_fn(values, self._y_axis)
        return self


class Scatter(RectChart):
    """
    <<< Scatter >>>

    The scatter diagram on the rectangular coordinate system can be used to
    show the relationship between x and y of the data. If the data item has
    multiple dimensions, it can be represented by color, and the
    visualmap component can be used.
    """

    def _parse_data(
        self,
        y_axis: types.Sequence[types.Union[opts.ScatterItem, dict]],
        xaxis_index: types.Optional[types.Numeric] = None,
        xaxis_id: types.Optional[types.Numeric] = None,
    ) -> types.Optional[types.Sequence]:
        if self.options.get("dataset") is not None:
            return None
        if len(y_axis) == 0 or isinstance(y_axis[0], (opts.ScatterItem, dict)):
            return y_axis

        x_axis = getattr(self, "_xaxis_data", [])
        # With an empty base axis, complete point rows already include X.
        first = y_axis[0]
        if len(x_axis) == 0 and isinstance(first, (list, tuple)) and len(first) >= 2:
            return y_axis

        # Fall back to the chart's own data for an external axis.
        axes = self.options["xAxis"]
        if xaxis_index is None and xaxis_id is not None:
            xaxis_index = next(
                (i for i, axis in enumerate(axes) if axis.get("id") == xaxis_id), None
            )
        indexed = isinstance(xaxis_index, int) and xaxis_index > 0
        if isinstance(xaxis_index, int) and 0 <= xaxis_index < len(axes):
            data = axes[xaxis_index].get("data")
            if data is not None:
                x_axis = data
        if indexed and (len(x_axis) > 0 or len(axes) > 1):
            return _IndexedScatterData(x_axis, y_axis)
        return _pair_data(x_axis, y_axis)

    def add_yaxis(
        self,
        series_name: str,
        y_axis: types.Sequence[types.Union[opts.ScatterItem, dict]],
        *,
        color_by: types.Optional[str] = None,
        coordinate_system: types.Optional[str] = None,
        coordinate_system_usage: types.Optional[str] = None,
        coord: types.Union[types.Sequence, types.Numeric, str] = None,
        xaxis_index: types.Optional[types.Numeric] = None,
        xaxis_id: types.Optional[types.Numeric] = None,
        yaxis_index: types.Optional[types.Numeric] = None,
        yaxis_id: types.Optional[types.Numeric] = None,
        polar_index: types.Optional[types.Numeric] = None,
        polar_id: types.Optional[types.Numeric] = None,
        single_axis_index: types.Optional[types.Numeric] = None,
        single_axis_id: types.Optional[types.Numeric] = None,
        geo_index: types.Optional[types.Numeric] = None,
        geo_id: types.Optional[types.Numeric] = None,
        calendar_index: types.Optional[types.Numeric] = None,
        calendar_id: types.Optional[types.Numeric] = None,
        matrix_index: types.Optional[types.Numeric] = None,
        matrix_id: types.Optional[types.Numeric] = None,
        color: types.Optional[str] = None,
        symbol: types.Optional[str] = None,
        symbol_size: types.Union[types.Numeric, types.Sequence] = 10,
        symbol_rotate: types.Optional[types.Numeric] = None,
        label_opts: types.Label = opts.LabelOpts(position="right"),
        is_silent: bool = False,
        markpoint_opts: types.MarkPoint = None,
        markline_opts: types.MarkLine = None,
        markarea_opts: types.MarkArea = None,
        tooltip_opts: types.Tooltip = None,
        itemstyle_opts: types.ItemStyle = None,
        emphasis_opts: types.Emphasis = None,
        encode: types.Union[types.JSFunc, dict, None] = None,
    ):
        self._append_color(color)
        self._append_legend(series_name)

        data = self._parse_data(y_axis, xaxis_index, xaxis_id)

        self.options.get("series").append(
            {
                "type": ChartType.SCATTER,
                "name": series_name,
                "colorBy": color_by,
                "coordinateSystem": coordinate_system,
                "coordinateSystemUsage": coordinate_system_usage,
                "coord": coord,
                "xAxisIndex": xaxis_index,
                "xAxisId": xaxis_id,
                "yAxisIndex": yaxis_index,
                "yAxisId": yaxis_id,
                "polarIndex": polar_index,
                "polarId": polar_id,
                "singleAxisIndex": single_axis_index,
                "singleAxisId": single_axis_id,
                "geoIndex": geo_index,
                "geoId": geo_id,
                "calendarIndex": calendar_index,
                "calendarId": calendar_id,
                "matrixIndex": matrix_index,
                "matrixId": matrix_id,
                "symbol": symbol,
                "symbolSize": symbol_size,
                "symbolRotate": symbol_rotate,
                "data": data,
                "label": label_opts,
                "silent": is_silent,
                "markPoint": markpoint_opts,
                "markLine": markline_opts,
                "markArea": markarea_opts,
                "tooltip": tooltip_opts,
                "itemStyle": itemstyle_opts,
                "emphasis": emphasis_opts,
                "encode": encode,
            }
        )
        return self
