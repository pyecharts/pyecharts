from ... import options as opts
from ... import types
from ...charts.chart import RectChart
from ...globals import ChartType


class HeatMap(RectChart):
    """
    <<< HeatMap >>>

    The heat map is mainly used to represent the size of the value by color,
    which must be used in conjunction with the visualMap component.
    Two categories of axes must be used in rectangular coordinates.
    """

    def __init__(
        self,
        init_opts: types.Init = opts.InitOpts(),
        render_opts: types.RenderInit = opts.RenderOpts(),
    ):
        super().__init__(init_opts=init_opts, render_opts=render_opts)
        self._yaxis_bindings = []
        self._original_yaxis_data = {}
        self.set_global_opts(visualmap_opts=opts.VisualMapOpts(orient="horizontal"))

    @staticmethod
    def _local_yaxis_index(axes, index, axis_id, offset=0):
        if axis_id is not None:
            for pos, axis in enumerate(axes):
                if axis.get("id") == axis_id:
                    return pos
        elif isinstance(index, int) and offset <= index < offset + len(axes):
            return index - offset
        return 0 if offset == 0 else None

    def _bind_grid_yaxes(self, axes, offset):
        # Undo standalone assignments on the copies before resolving global indices.
        for pos, original in self._original_yaxis_data.items():
            if "data" in original:
                axes[pos]["data"] = original["data"]
            else:
                axes[pos].pop("data", None)
        for index, axis_id, data in self._yaxis_bindings:
            pos = self._local_yaxis_index(axes, index, axis_id, offset)
            if pos is not None:
                axes[pos]["data"] = data

    def add_yaxis(
        self,
        series_name: str,
        yaxis_data: types.Sequence[types.Union[dict]],
        value: types.Sequence[types.Union[dict]],
        *,
        coordinate_system: str = "cartesian2d",
        coordinate_system_usage: types.Optional[str] = None,
        coord: types.Union[types.Sequence, types.Numeric, str] = None,
        xaxis_index: types.Optional[types.Numeric] = None,
        xaxis_id: types.Optional[types.Numeric] = None,
        yaxis_index: types.Optional[types.Numeric] = None,
        yaxis_id: types.Optional[types.Numeric] = None,
        geo_index: types.Optional[types.Numeric] = None,
        geo_id: types.Optional[types.Numeric] = None,
        calendar_index: types.Optional[types.Numeric] = None,
        calendar_id: types.Optional[types.Numeric] = None,
        matrix_index: types.Optional[types.Numeric] = None,
        matrix_id: types.Optional[types.Numeric] = None,
        dataset_index: types.Optional[types.Numeric] = None,
        point_size: types.Optional[types.Numeric] = None,
        blur_size: types.Optional[types.Numeric] = None,
        min_opacity: types.Optional[types.Numeric] = None,
        max_opacity: types.Optional[types.Numeric] = None,
        label_opts: types.Label = opts.LabelOpts(),
        markpoint_opts: types.MarkPoint = None,
        markline_opts: types.MarkLine = None,
        markarea_opts: types.MarkArea = None,
        tooltip_opts: types.Tooltip = None,
        itemstyle_opts: types.ItemStyle = None,
        emphasis_opts: types.Emphasis = None,
        selected_mode: types.Union[bool, str] = False,
        z_level: types.Numeric = 0,
        z: types.Numeric = 2,
        encode: types.Union[types.JSFunc, dict, None] = None,
    ):
        self._append_legend(series_name)
        # Grid can resolve global axis indices only after earlier charts are added.
        axes = self.options["yAxis"]
        pos = self._local_yaxis_index(axes, yaxis_index, yaxis_id)
        if pos not in self._original_yaxis_data:
            self._original_yaxis_data[pos] = (
                {"data": axes[pos]["data"]} if "data" in axes[pos] else {}
            )
        self._yaxis_bindings.append((yaxis_index, yaxis_id, yaxis_data))
        axes[pos]["data"] = yaxis_data
        self.options.get("series").append(
            {
                "type": ChartType.HEATMAP,
                "name": series_name,
                "coordinateSystem": coordinate_system,
                "coordinateSystemUsage": coordinate_system_usage,
                "coord": coord,
                "xAxisIndex": xaxis_index,
                "xAxisId": xaxis_id,
                "yAxisIndex": yaxis_index,
                "yAxisId": yaxis_id,
                "geoIndex": geo_index,
                "geoId": geo_id,
                "calendarIndex": calendar_index,
                "calendarId": calendar_id,
                "matrixIndex": matrix_index,
                "matrixId": matrix_id,
                "datasetIndex": dataset_index,
                "pointSize": point_size,
                "blurSize": blur_size,
                "minOpacity": min_opacity,
                "maxOpacity": max_opacity,
                "data": value,
                "label": label_opts,
                "markLine": markline_opts,
                "markPoint": markpoint_opts,
                "markArea": markarea_opts,
                "tooltip": tooltip_opts,
                "itemStyle": itemstyle_opts,
                "emphasis": emphasis_opts,
                "selectedMode": selected_mode,
                "zlevel": z_level,
                "z": z,
                "encode": encode,
            }
        )
        return self
