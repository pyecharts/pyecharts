from copy import deepcopy
from functools import wraps
from numbers import Real

from ... import options as opts
from ... import types
from ...charts.chart import RectChart
from ...globals import ChartType
from .scatter import _same_data


class HeatMap(RectChart):
    """
    <<< HeatMap >>>

    The heat map is mainly used to represent the size of the value by color,
    which must be used in conjunction with the visualMap component.
    Two categories of axes must be used in rectangular coordinates.
    """

    def __init__(
        self,
        init_opts: types.Optional[types.Init] = None,
        render_opts: types.RenderInit = opts.RenderOpts(),
    ):
        super().__init__(init_opts=init_opts, render_opts=render_opts)
        self._yaxis_bindings = []
        self._original_yaxis_data = {}
        self._automatic_yaxis_data = {}
        self.set_global_opts(visualmap_opts=opts.VisualMapOpts(orient="horizontal"))

    @wraps(RectChart.set_global_opts)
    def set_global_opts(self, *args, **kwargs):
        # ECharts throws an error for a heatmap without a visualMap, so keep the
        # one the chart has when no other is given.
        visualmap_opts = self.options.get("visualMap")
        super().set_global_opts(*args, **kwargs)
        if self.options.get("visualMap") is None:
            self.options.update(visualMap=visualmap_opts)
        return self

    @staticmethod
    def _local_yaxis_index(axes, index, axis_id, offset=0):
        if axis_id is not None:
            for pos, axis in enumerate(axes):
                if axis.get("id") == axis_id:
                    return pos
        elif isinstance(index, Real) and not isinstance(index, bool):
            if offset <= index < offset + len(axes) and index == int(index):
                return int(index) - offset
        return 0 if offset == 0 else None

    def _bind_grid_yaxes(self, axes, offset):
        # Only undo automatic assignments. Explicit edits to axis options win,
        # including in-place edits to individual labels.
        edited = {
            pos
            for pos, data in self._automatic_yaxis_data.items()
            if pos >= len(axes) or not _same_data(axes[pos].get("data"), data)
        }
        for pos, original in self._original_yaxis_data.items():
            if pos in edited:
                continue
            if "data" in original:
                axes[pos]["data"] = original["data"]
            else:
                axes[pos].pop("data", None)

        # Read the series as it stands now, even after reordering or removal.
        labels = {id(series): data for series, data in self._yaxis_bindings}
        for series in self.options["series"]:
            if id(series) not in labels:
                continue
            pos = self._local_yaxis_index(
                axes, series.get("yAxisIndex"), series.get("yAxisId"), offset
            )
            if pos is not None and pos not in edited:
                axes[pos]["data"] = labels[id(series)]

        # Grid axes are shallow copies. Keep edits local to this Grid, including
        # nested labels restored from an original axis or a series snapshot.
        for axis in axes:
            if "data" in axis:
                axis["data"] = deepcopy(axis["data"])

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
        for index, axis in enumerate(axes):
            if index == pos or index not in self._automatic_yaxis_data:
                data = yaxis_data if index == pos else axis.get("data")
                self._automatic_yaxis_data[index] = deepcopy(data)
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
        self._yaxis_bindings.append(
            (self.options["series"][-1], self._automatic_yaxis_data[pos])
        )
        return self
