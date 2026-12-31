from ... import options as opts
from ... import types
from ...charts.chart import RectChart
from ...commons.utils import find_axis_index
from ...globals import ChartType
from .scatter import _IndexedScatterData


def _has_line_coordinates(point) -> bool:
    if isinstance(point, opts.LineItem):
        point = point.opts
    return isinstance(point, dict) and isinstance(point.get("value"), (list, tuple))


def _pair_line_data(x_axis: types.Sequence, y_axis: types.Sequence) -> types.Sequence:
    if x_axis is None or len(x_axis) == 0:
        return y_axis
    data = []
    points = iter(y_axis)
    for x, y in zip(x_axis, points):
        if _has_line_coordinates(y):
            data.append(y)
        elif isinstance(y, (dict, opts.LineItem)):
            # ECharts reads coordinates from value, alongside the item's metadata.
            item = y.opts if isinstance(y, opts.LineItem) else y
            data.append({**item, "value": [x, item.get("value")]})
        else:
            data.append([x, y])
    # Only points with their own X and Y can outlast the supplied X values.
    for point in points:
        if _has_line_coordinates(point) and len(point.get("value")) >= 2:
            data.append(point)
    return data


class Line(RectChart):
    """
    <<< Line Chart >>>

    Line chart is a graph that connects all data points
    with single line to show the change trend of data.
    """

    def add_yaxis(
        self,
        series_name: str,
        y_axis: types.Union[
            types.Sequence[types.Union[opts.LineItem, dict]], None,
        ] = None,
        *,
        is_connect_nones: bool = False,
        xaxis_index: types.Optional[types.Numeric] = None,
        xaxis_id: types.Optional[types.Numeric] = None,
        yaxis_index: types.Optional[types.Numeric] = None,
        yaxis_id: types.Optional[types.Numeric] = None,
        polar_index: types.Optional[types.Numeric] = None,
        polar_id: types.Optional[types.Numeric] = None,
        dataset_index: types.Optional[types.Numeric] = None,
        coordinate_system: types.Optional[str] = None,
        coordinate_system_usage: types.Optional[str] = None,
        coord: types.Union[types.Sequence, types.Numeric, str] = None,
        color_by: types.Optional[str] = None,
        color: types.Optional[str] = None,
        is_symbol_show: bool = True,
        symbol: types.Optional[str] = None,
        symbol_size: types.Union[types.Numeric, types.Sequence] = 4,
        stack: types.Optional[str] = None,
        stack_strategy: types.Optional[str] = "samesign",
        stack_order: types.Optional[str] = None,
        is_smooth: bool = False,
        is_clip: bool = True,
        is_step: bool = False,
        is_hover_animation: bool = True,
        z_level: types.Numeric = 0,
        z: types.Numeric = 0,
        log_base: types.Numeric = 10,
        sampling: types.Optional[str] = None,
        dimensions: types.Union[types.Sequence, None] = None,
        series_layout_by: str = "column",
        markpoint_opts: types.MarkPoint = None,
        markline_opts: types.MarkLine = None,
        markarea_opts: types.MarkArea = None,
        tooltip_opts: types.Tooltip = None,
        itemstyle_opts: types.ItemStyle = None,
        label_opts: types.Label = opts.LabelOpts(),
        end_label_opts: types.Label = None,
        linestyle_opts: types.LineStyle = opts.LineStyleOpts(),
        areastyle_opts: types.AreaStyle = opts.AreaStyleOpts(),
        emphasis_opts: types.Emphasis = None,
        encode: types.Union[types.JSFunc, dict, None] = None,
    ):
        self._append_color(color)
        self._append_legend(series_name)

        if y_axis is None:
            # 显式传入 None：表示使用外部 dataset（chart 级或 Grid 级均可）
            data = None
        elif not y_axis:
            # 空列表：当 chart 自身设置了 dataset 时走 dataset 路径，否则保持空列表
            data = None if self.options.get("dataset") is not None else []
        elif all(isinstance(d, opts.LineItem) for d in y_axis):
            # 保留纯 LineItem 的用法，数字类目名不能当作类目索引。
            data = y_axis
        elif xaxis_index is None and xaxis_id is not None:
            # 通过 ID 指定 X 轴：Grid 重新分配轴索引时会按最终的轴重新配对
            axes = self.options.get("xAxis") or []
            index = find_axis_index(axes, xaxis_id)
            x_axis = None if index is None else axes[index].get("data")
            if x_axis is None:
                x_axis = getattr(self, "_xaxis_data", [])
            data = _IndexedScatterData(x_axis, y_axis, pair_fn=_pair_line_data)
        elif all(_has_line_coordinates(d) for d in y_axis):
            data = y_axis
        else:
            # 合并 x 和 y 轴数据，避免当 X 轴的类型设置为 'value' 的时候，
            # X、Y 轴均显示 Y 轴数据
            try:
                xaxis_index = xaxis_index or 0
                data = _pair_line_data(
                    self.options["xAxis"][xaxis_index].get("data"), y_axis
                )
            except IndexError:
                data = _pair_line_data(self._xaxis_data, y_axis)

        self.options.get("series").append(
            {
                "type": ChartType.LINE,
                "name": series_name,
                "connectNulls": is_connect_nones,
                "xAxisIndex": xaxis_index,
                "xAxisId": xaxis_id,
                "yAxisIndex": yaxis_index,
                "yAxisId": yaxis_id,
                "polarIndex": polar_index,
                "polarId": polar_id,
                "datasetIndex": dataset_index,
                "coordinateSystem": coordinate_system,
                "coordinateSystemUsage": coordinate_system_usage,
                "coord": coord,
                "colorBy": color_by,
                "symbol": symbol,
                "symbolSize": symbol_size,
                "showSymbol": is_symbol_show,
                "smooth": is_smooth,
                "clip": is_clip,
                "step": is_step,
                "stack": stack,
                "stackStrategy": stack_strategy,
                "stackOrder": stack_order,
                "data": data,
                "hoverAnimation": is_hover_animation,
                "label": label_opts,
                "endLabel": end_label_opts,
                "logBase": log_base,
                "sampling": sampling,
                "dimensions": dimensions,
                "encode": encode,
                "seriesLayoutBy": series_layout_by,
                "lineStyle": linestyle_opts,
                "areaStyle": areastyle_opts,
                "emphasis": emphasis_opts,
                "markPoint": markpoint_opts,
                "markLine": markline_opts,
                "markArea": markarea_opts,
                "tooltip": tooltip_opts,
                "itemStyle": itemstyle_opts,
                "zlevel": z_level,
                "z": z,
            }
        )
        return self
