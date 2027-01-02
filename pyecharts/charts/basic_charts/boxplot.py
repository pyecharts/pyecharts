import numbers
from decimal import Decimal
from math import isfinite

from ... import options as opts
from ... import types
from ...charts.chart import RectChart
from ...globals import ChartType


def _is_missing(value):
    # Fast paths for the common native types; the ABC checks below are slow.
    value_type = type(value)
    if value_type is float:
        return not isfinite(value)
    if value_type is int or value_type is bool:
        return False
    if value is None:
        return True
    if isinstance(value, Decimal):
        return not value.is_finite()
    if isinstance(value, numbers.Real) and not isinstance(value, numbers.Integral):
        # Covers float and NumPy floating scalars (float16/32/64, longdouble)
        # without importing NumPy or converting to float, which could overflow
        # a finite longdouble or lose precision.
        return value != value or value in (float("inf"), float("-inf"))
    return False


class Boxplot(RectChart):
    """
    <<< Boxplot >>>

    A box-plot is a statistical chart used to show a set of data dispersion data.
    It displays the maximum, minimum, median, lower quartile, and upper quartile
    of a set of data.
    """

    def add_yaxis(
        self,
        series_name: str,
        y_axis: types.Optional[
            types.Sequence[types.Union[opts.BoxplotItem, dict]]
        ] = None,
        *,
        chart_type: str = ChartType.BOXPLOT,
        coordinate_system: types.Optional[str] = None,
        coordinate_system_usage: types.Optional[str] = None,
        coord: types.Union[types.Sequence, types.Numeric, str] = None,
        xaxis_index: types.Optional[types.Numeric] = None,
        xaxis_id: types.Optional[types.Numeric] = None,
        yaxis_index: types.Optional[types.Numeric] = None,
        yaxis_id: types.Optional[types.Numeric] = None,
        dataset_index: types.Optional[types.Numeric] = None,
        color_by: types.Optional[str] = None,
        is_legend_hover_link: bool = True,
        is_hover_animation: bool = True,
        layout: types.Optional[str] = None,
        box_width: types.Optional[types.Sequence] = None,
        selected_mode: types.Union[bool, str] = False,
        dimensions: types.Union[types.Sequence, None] = None,
        label_opts: types.Label = opts.LabelOpts(),
        markpoint_opts: types.MarkPoint = opts.MarkPointOpts(),
        markline_opts: types.MarkLine = opts.MarkLineOpts(),
        markarea_opts: types.MarkArea = None,
        z_level: types.Numeric = 0,
        z: types.Numeric = 2,
        tooltip_opts: types.Tooltip = None,
        itemstyle_opts: types.ItemStyle = None,
        emphasis_opts: types.Emphasis = None,
        blur_opts: types.Blur = None,
        select_opts: types.Select = None,
        encode: types.Union[types.JSFunc, dict, None] = None,
    ):
        if box_width is None:
            box_width = [7, 50]

        self._append_legend(series_name)
        self.options.get("series").append(
            {
                "type": chart_type,
                "name": series_name,
                "coordinateSystem": coordinate_system,
                "coordinateSystemUsage": coordinate_system_usage,
                "coord": coord,
                "xAxisIndex": xaxis_index,
                "xAxisId": xaxis_id,
                "yAxisIndex": yaxis_index,
                "yAxisId": yaxis_id,
                "datasetIndex": dataset_index,
                "colorBy": color_by,
                "legendHoverLink": is_legend_hover_link,
                "hoverAnimation": is_hover_animation,
                "layout": layout,
                "boxWidth": box_width,
                "selectedMode": selected_mode,
                "dimensions": dimensions,
                "data": y_axis,
                "label": label_opts,
                "markPoint": markpoint_opts,
                "markLine": markline_opts,
                "markArea": markarea_opts,
                "zlevel": z_level,
                "z": z,
                "tooltip": tooltip_opts,
                "itemStyle": itemstyle_opts,
                "emphasis": emphasis_opts,
                "blur": blur_opts,
                "select": select_opts,
                "encode": encode,
            }
        )
        return self

    @staticmethod
    def prepare_data(items):
        data = []
        for item in items:
            try:
                d, res = list(item), []
                # Decimal NaNs can raise during sorting, before interpolation.
                if not d or any(_is_missing(x) for x in d):
                    data.append([])
                    continue
                d.sort()
                for i in range(1, 4):
                    n = i * (len(d) + 1) / 4
                    # For one or two values, the outer ranks exceed the sample.
                    n = max(1, min(n, len(d)))
                    k = int(n)
                    m = n - k
                    if m == 0:
                        res.append(d[k - 1])
                    else:
                        if isinstance(d[k - 1], Decimal) or isinstance(d[k], Decimal):
                            m = Decimal.from_float(m)
                        res.append(d[k - 1] * (1 - m) + d[k] * m)
                data.append([d[0]] + res + [d[-1]])
            except TypeError:
                # The group is missing or contains incompatible values.
                data.append([])
        return data
