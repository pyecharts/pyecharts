from copy import deepcopy

from ... import options as opts
from ... import types
from ...charts.chart import RectChart
from ...commons.utils import JsCode, find_axis_index
from ...globals import ChartType
from ...options.series_options import BasicOpts

_EXACT_SCALAR_TYPES = (str, int, float, bool, type(None))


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


def _same_data(left, right, same_nan: bool = False) -> bool:
    """With `same_nan`, a copied NaN counts as the same value."""
    # Python treats e.g. 1 and True as equal, but ECharts receives different types.
    if left is right:
        return True
    if any(isinstance(left, t) and isinstance(right, t) for t in (list, tuple)):
        return len(left) == len(right) and all(
            _same_data(a, b, same_nan) for a, b in zip(left, right)
        )
    if type(left) is not type(right):
        return False
    if isinstance(left, BasicOpts):
        return _same_data(left.opts, right.opts, same_nan)
    if isinstance(left, JsCode):
        return left.js_code == right.js_code
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(
            _same_data(left[key], right[key], same_nan) for key in left
        )
    if getattr(left, "ndim", 0) and hasattr(left, "tolist"):
        if left.dtype != right.dtype or left.shape != right.shape:
            return False
        return _same_data(left.tolist(), right.tolist(), same_nan)
    try:
        if left == right:
            return True
        return same_nan and bool(left != left and right != right)
    except (TypeError, ValueError):
        # Values that can't be compared count as edited, so they are kept as is.
        return False


class _IndexedScatterData(list):
    """Keep untruncated Y values with the series across overlap and Grid copies."""

    def __init__(
        self,
        x_axis: types.Sequence,
        y_axis: types.Sequence,
        pair_fn=_pair_data,
    ):
        self._pair_fn = pair_fn
        # Attributes are not part of the list serialized to ECharts.
        self._y_axis = deepcopy(list(y_axis))
        super().__init__(pair_fn(x_axis, deepcopy(self._y_axis)))
        # Point rows can also be edited in place through chart.options.
        self._original_data = deepcopy(list(self))

    def _resolve_axis_data(
        self,
        axes: list,
        index: types.Optional[types.Numeric],
        axis_id: types.Optional[types.Numeric] = None,
    ):
        if index is None and axis_id is not None:
            index = find_axis_index(axes, axis_id)
        is_valid_index = isinstance(index, int) and not isinstance(index, bool)
        if is_valid_index and 0 <= index < len(axes):
            axis = axes[index]
            if axis is not None:
                return axis.get("data")
        return None

    def _has_compatible_x_labels(self, values: types.Sequence) -> bool:
        if len(self) == 0 or len(self) != len(self._y_axis) or len(values) == 0:
            return False
        scalar_candidates = set()
        fallback_candidates = []
        for candidate in values:
            candidate_type = type(candidate)
            if candidate_type in _EXACT_SCALAR_TYPES and candidate == candidate:
                scalar_candidates.add((candidate_type, candidate))
            else:
                fallback_candidates.append(candidate)
        for row, source in zip(self, self._y_axis):
            if isinstance(row, (dict, opts.LineItem)):
                # Explicit coordinates should not rebind other points.
                if isinstance(source.get("value"), (list, tuple)):
                    continue
                row = row.get("value")
            if not isinstance(row, list) or len(row) < 2:
                return False
            label = row[0]
            label_type = type(label)
            if label_type in _EXACT_SCALAR_TYPES and label == label:
                if (label_type, label) not in scalar_candidates:
                    return False
            elif not any(_same_data(label, c) for c in fallback_candidates):
                return False
        return True

    def for_axes(
        self,
        axes: list,
        index: types.Optional[types.Numeric],
        axis_id: types.Optional[types.Numeric] = None,
    ) -> types.Sequence:
        if not _same_data(self, self._original_data, same_nan=True):
            return deepcopy(self)
        values = self._resolve_axis_data(axes, index, axis_id)
        if values is not None and not self._has_compatible_x_labels(values):
            return _IndexedScatterData(values, self._y_axis, pair_fn=self._pair_fn)
        return deepcopy(self)

    def for_grid(
        self,
        axes: list,
        index: types.Optional[types.Numeric],
        axis_id: types.Optional[types.Numeric] = None,
    ) -> types.Sequence:
        if not _same_data(self, self._original_data, same_nan=True):
            return deepcopy(self)
        values = self._resolve_axis_data(axes, index, axis_id)
        if values is not None and not self._has_compatible_x_labels(values):
            return self._pair_fn(values, deepcopy(self._y_axis))
        return deepcopy(self)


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
        axes = self.options.get("xAxis") or []
        resolved_xaxis_index = xaxis_index
        if resolved_xaxis_index is None and xaxis_id is not None:
            resolved_xaxis_index = find_axis_index(axes, xaxis_id)
        is_valid_index = isinstance(resolved_xaxis_index, int) and not isinstance(
            resolved_xaxis_index, bool
        )
        indexed = is_valid_index and resolved_xaxis_index > 0
        if is_valid_index and 0 <= resolved_xaxis_index < len(axes):
            axis = axes[resolved_xaxis_index]
            if axis is not None:
                data = axis.get("data")
                if data is not None:
                    x_axis = data
        if indexed or (xaxis_index is None and xaxis_id is not None):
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
