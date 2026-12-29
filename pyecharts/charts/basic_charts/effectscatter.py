from ... import options as opts
from ... import types
from ...charts.chart import RectChart
from ...globals import ChartType
from .scatter import _IndexedScatterData


def _pair_effectscatter_data(
    x_axis: types.Sequence, y_axis: types.Sequence
) -> types.Sequence:
    if len(x_axis) == 0:
        return y_axis
    return [list(z) for z in zip(x_axis, y_axis)]


class EffectScatter(RectChart):
    """
    <<< Scatter plots with ripple effects animation >>>

    Use animation effects to visually highlight designated data set.
    """

    def add_yaxis(
        self,
        series_name: str,
        y_axis: types.Sequence[types.Union[opts.EffectScatterItem, dict]],
        *,
        xaxis_index: types.Optional[types.Numeric] = None,
        xaxis_id: types.Optional[types.Numeric] = None,
        yaxis_index: types.Optional[types.Numeric] = None,
        yaxis_id: types.Optional[types.Numeric] = None,
        polar_index: types.Optional[types.Numeric] = None,
        polar_id: types.Optional[types.Numeric] = None,
        geo_index: types.Optional[types.Numeric] = None,
        geo_id: types.Optional[types.Numeric] = None,
        calendar_index: types.Optional[types.Numeric] = None,
        calendar_id: types.Optional[types.Numeric] = None,
        matrix_index: types.Optional[types.Numeric] = None,
        matrix_id: types.Optional[types.Numeric] = None,
        dataset_index: types.Optional[types.Numeric] = None,
        color: types.Optional[str] = None,
        color_by: types.Optional[str] = None,
        is_legend_hover_link: bool = True,
        show_effect_on: str = "render",
        coordinate_system: str = "cartesian2d",
        coordinate_system_usage: types.Optional[str] = None,
        coord: types.Union[types.Sequence, types.Numeric, str] = None,
        symbol: types.Optional[str] = None,
        symbol_size: types.Numeric = 10,
        symbol_rotate: types.Optional[types.Numeric] = None,
        selected_mode: types.Union[bool, str] = False,
        label_opts: types.Label = opts.LabelOpts(),
        effect_opts: types.Effect = opts.EffectOpts(),
        tooltip_opts: types.Tooltip = None,
        itemstyle_opts: types.ItemStyle = None,
        emphasis_opts: types.Emphasis = None,
        markpoint_opts: types.MarkPoint = None,
        markline_opts: types.MarkLine = None,
        markarea_opts: types.MarkArea = None,
        z_level: types.Numeric = 0,
        z: types.Numeric = 2,
        encode: types.Union[types.JSFunc, dict, None] = None,
    ):
        self._append_color(color)
        self._append_legend(series_name)

        x_axis = getattr(self, "_xaxis_data", [])
        first_item = y_axis[0] if len(y_axis) > 0 else None
        has_full_rows = isinstance(first_item, (list, tuple)) and len(first_item) >= 2
        if len(y_axis) == 0 or all(
            isinstance(d, (opts.EffectScatterItem, dict)) for d in y_axis
        ):
            y_axis = y_axis
        elif not (len(x_axis) == 0 and has_full_rows):
            axes = self.options.get("xAxis") or []
            resolved_xaxis_index = xaxis_index
            if resolved_xaxis_index is None and xaxis_id is not None:
                resolved_xaxis_index = next(
                    (
                        i
                        for i, axis in enumerate(axes)
                        if axis is not None and axis.get("id") == xaxis_id
                    ),
                    None,
                )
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
                y_axis = _IndexedScatterData(
                    x_axis, y_axis, pair_fn=_pair_effectscatter_data
                )
            else:
                y_axis = _pair_effectscatter_data(x_axis, y_axis)

        self.options.get("series").append(
            {
                "type": ChartType.EFFECT_SCATTER,
                "name": series_name,
                "xAxisIndex": xaxis_index,
                "xAxisId": xaxis_id,
                "yAxisIndex": yaxis_index,
                "yAxisId": yaxis_id,
                "polarIndex": polar_index,
                "polarId": polar_id,
                "geoIndex": geo_index,
                "geoId": geo_id,
                "calendarIndex": calendar_index,
                "calendarId": calendar_id,
                "matrixIndex": matrix_index,
                "matrixId": matrix_id,
                "colorBy": color_by,
                "legendHoverLink": is_legend_hover_link,
                "showEffectOn": show_effect_on,
                "rippleEffect": effect_opts,
                "coordinateSystem": coordinate_system,
                "coordinateSystemUsage": coordinate_system_usage,
                "coord": coord,
                "datasetIndex": dataset_index,
                "symbol": symbol,
                "symbolSize": symbol_size,
                "symbolRotate": symbol_rotate,
                "selectedMode": selected_mode,
                "data": y_axis,
                "label": label_opts,
                "tooltip": tooltip_opts,
                "itemStyle": itemstyle_opts,
                "emphasis": emphasis_opts,
                "markPoint": markpoint_opts,
                "markLine": markline_opts,
                "markArea": markarea_opts,
                "zlevel": z_level,
                "z": z,
                "encode": encode,
            }
        )
        return self
