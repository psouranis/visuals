"""Statistical charts built on line_chart and heatmap."""

from __future__ import annotations

import math

from .charts import line_chart
from .components import heatmap
from .core import ACCENT, MUTED, SERIES_COLORS, TEXT


def _linear_fit(x, y):
    n = len(x)
    if n < 2:
        raise ValueError("A linear fit needs at least two points.")
    mx = sum(x) / n
    my = sum(y) / n
    sxx = sum((v - mx) ** 2 for v in x)
    if sxx == 0:
        raise ValueError("x values have zero variance; cannot fit a line.")
    sxy = sum((xv - mx) * (yv - my) for xv, yv in zip(x, y))
    slope = sxy / sxx
    intercept = my - slope * mx
    pred = [intercept + slope * xv for xv in x]
    if n > 2:
        s2 = sum((yv - pv) ** 2 for yv, pv in zip(y, pred)) / (n - 2)
    else:
        s2 = 0.0
    return slope, intercept, mx, sxx, s2


def scatter_chart(
    x=None,
    y=None,
    *,
    series=None,
    name=None,
    color=None,
    yerr=None,
    xerr=None,
    fit: bool = True,
    fit_label: str = "Linear fit",
    fit_color=None,
    show_ci: bool = True,
    confidence: float = 1.96,
    band_opacity: float = 0.16,
    **chart_kwargs,
) -> str:
    """Scatter plot with optional linear regression line and confidence band.

    Pass `x` and `y` for one series, or `series=[{"name", "x", "y", "yerr",
    "xerr", "color", "markers"}, ...]`. Any remaining keyword arguments go to
    `line_chart`.
    """

    if series is None:
        if x is None or y is None:
            raise ValueError("scatter_chart needs x and y, or series=.")
        raw_series = [
            {
                "name": name,
                "x": list(x),
                "y": list(y),
                "color": color,
                "yerr": yerr,
                "xerr": xerr,
            }
        ]
    elif isinstance(series, dict):
        raw_series = [series]
    else:
        raw_series = list(series)
    if not raw_series:
        raise ValueError("scatter_chart needs at least one series.")

    multiple = len(raw_series) > 1
    built = []
    fits = []
    for index, item in enumerate(raw_series):
        if "x" not in item or "y" not in item:
            raise ValueError("Each scatter series needs x and y.")
        xs = [float(v) for v in item["x"]]
        ys = [float(v) for v in item["y"]]
        if len(xs) != len(ys):
            raise ValueError("scatter series x and y must have equal length.")
        entry = dict(item)
        entry["x"] = xs
        entry["y"] = ys
        entry.setdefault("line", False)
        entry.setdefault("markers", True)
        entry.setdefault("marker_size", 5.0)
        color = entry.get("color")
        if color is None:
            if multiple:
                color = SERIES_COLORS[index % len(SERIES_COLORS)]
            elif fit:
                color = TEXT
            else:
                color = ACCENT
            entry["color"] = color
        built.append(entry)
        if fit and len(xs) >= 2:
            slope, intercept, mx, sxx, s2 = _linear_fit(xs, ys)
            xmin, xmax = min(xs), max(xs)
            if xmax <= xmin:
                xmin, xmax = xmin - 0.5, xmax + 0.5
            n_line = 40
            line_x = [xmin + (xmax - xmin) * i / (n_line - 1) for i in range(n_line)]
            line_y = [intercept + slope * xv for xv in line_x]
            fit_series = {
                "name": item.get("fit_name")
                or (
                    f"{item['name']} {fit_label.lower()}"
                    if multiple and item.get("name")
                    else fit_label
                ),
                "x": line_x,
                "y": line_y,
                "color": fit_color or (ACCENT if not multiple else color),
                "line": True,
                "markers": False,
                "width": 2.0,
            }
            if show_ci and len(xs) > 2:
                n = len(xs)
                low, high = [], []
                for xv in line_x:
                    yhat = intercept + slope * xv
                    se = math.sqrt(max(s2 * (1.0 / n + (xv - mx) ** 2 / sxx), 0.0))
                    low.append(yhat - confidence * se)
                    high.append(yhat + confidence * se)
                fit_series["band"] = (low, high)
                fit_series["band_opacity"] = band_opacity
            fits.append(fit_series)

    chart_kwargs = dict(chart_kwargs)
    if (
        "show_legend" not in chart_kwargs
        and not multiple
        and not any(s.get("name") for s in built)
        and len(fits) == 1
    ):
        # A single unnamed scatter still benefits from the fit legend.
        pass
    return line_chart(built + fits, **chart_kwargs)


def residual_plot(
    x,
    y,
    y_pred=None,
    *,
    yerr=None,
    x_label: str | None = None,
    y_label: str = "residual",
    name: str = "Residuals",
    color: str = ACCENT,
    **chart_kwargs,
) -> str:
    """Residual scatter against a zero reference line.

    If `y_pred` is omitted, a linear fit on `x` and `y` produces the
    predictions. Otherwise `y_pred` supplies them directly.
    """

    xs = [float(v) for v in x]
    ys = [float(v) for v in y]
    if len(xs) != len(ys):
        raise ValueError("x and y must have the same length.")
    if y_pred is None:
        slope, intercept, _, _, _ = _linear_fit(xs, ys)
        pred = [intercept + slope * xv for xv in xs]
    else:
        pred = [float(v) for v in y_pred]
        if len(pred) != len(ys):
            raise ValueError("y_pred must match y length.")
    residuals = [yv - pv for yv, pv in zip(ys, pred)]
    xmin, xmax = min(xs), max(xs)
    if xmax <= xmin:
        xmin, xmax = xmin - 0.5, xmax + 0.5
    zero_series = {
        "x": [xmin, xmax],
        "y": [0.0, 0.0],
        "color": MUTED,
        "dash": "5 5",
        "width": 1.4,
        "markers": False,
    }
    points = {
        "name": name,
        "x": xs,
        "y": residuals,
        "yerr": yerr,
        "line": False,
        "markers": True,
        "color": color,
        "marker_size": 5.0,
    }
    chart_kwargs = dict(chart_kwargs)
    chart_kwargs.setdefault("y_label", y_label)
    if x_label:
        chart_kwargs.setdefault("x_label", x_label)
    return line_chart([zero_series, points], **chart_kwargs)


def predicted_vs_actual(
    y_true,
    y_pred,
    *,
    name: str = "Predictions",
    color: str = ACCENT,
    **chart_kwargs,
) -> str:
    """Predicted-vs-actual scatter with an ideal y = x line."""

    actual = [float(v) for v in y_true]
    pred = [float(v) for v in y_pred]
    if len(actual) != len(pred):
        raise ValueError("y_true and y_pred must have the same length.")
    low = min(actual + pred)
    high = max(actual + pred)
    if high <= low:
        low, high = low - 0.5, high + 0.5
    pad = (high - low) * 0.05
    lo, hi = low - pad, high + pad
    chart_kwargs = dict(chart_kwargs)
    chart_kwargs.setdefault("x_range", (lo, hi))
    chart_kwargs.setdefault("y_range", (lo, hi))
    chart_kwargs.setdefault("x_label", "actual")
    chart_kwargs.setdefault("y_label", "predicted")
    ideal = {
        "x": [lo, hi],
        "y": [lo, hi],
        "color": MUTED,
        "dash": "6 5",
        "width": 1.4,
        "markers": False,
    }
    points = {
        "name": name,
        "x": actual,
        "y": pred,
        "line": False,
        "markers": True,
        "color": color,
        "marker_size": 5.0,
    }
    return line_chart([ideal, points], **chart_kwargs)


def _normalize_classifier_series(y_true=None, scores=None, series=None):
    if series is None:
        if y_true is None or scores is None:
            raise ValueError("Provide y_true and scores, or series=.")
        series = [{"name": None, "y_true": y_true, "scores": scores}]
    elif isinstance(series, dict):
        series = [series]
    out = []
    for index, item in enumerate(series):
        if "y_true" not in item or "scores" not in item:
            raise ValueError("Each classifier series needs y_true and scores.")
        yt = [int(v) for v in item["y_true"]]
        sc = [float(v) for v in item["scores"]]
        if len(yt) != len(sc):
            raise ValueError("y_true and scores must have the same length.")
        if set(yt) - {0, 1}:
            raise ValueError("y_true must contain binary 0/1 labels.")
        color = item.get("color")
        if color is None:
            color = SERIES_COLORS[index % len(SERIES_COLORS)]
        out.append(
            {"name": item.get("name"), "y_true": yt, "scores": sc, "color": color}
        )
    return out


def _roc_points(y_true, scores):
    pairs = sorted(zip(scores, y_true), key=lambda p: p[0], reverse=True)
    positives = sum(y_true)
    negatives = len(y_true) - positives
    if positives == 0 or negatives == 0:
        raise ValueError("ROC needs both positive and negative examples.")
    tps = 0
    fps = 0
    fpr = [0.0]
    tpr = [0.0]
    prev_score = None
    for score, label in pairs:
        if prev_score is not None and score != prev_score:
            fpr.append(fps / negatives)
            tpr.append(tps / positives)
        if label == 1:
            tps += 1
        else:
            fps += 1
        prev_score = score
    fpr.append(fps / negatives)
    tpr.append(tps / positives)
    auc = sum(
        (fpr[i] - fpr[i - 1]) * (tpr[i] + tpr[i - 1]) / 2.0 for i in range(1, len(fpr))
    )
    return fpr, tpr, auc


def roc_curve(
    y_true=None,
    scores=None,
    *,
    series=None,
    width: int = 1120,
    height: int = 440,
    x_label: str = "False positive rate",
    y_label: str = "True positive rate",
    show_legend: bool = True,
    **chart_kwargs,
) -> str:
    """Receiver operating characteristic curve with AUC in the legend."""

    items = _normalize_classifier_series(y_true, scores, series)
    chart_series = [
        {
            "name": "Chance",
            "x": [0.0, 1.0],
            "y": [0.0, 1.0],
            "color": MUTED,
            "dash": "5 5",
            "width": 1.3,
            "markers": False,
        }
    ]
    for item in items:
        fpr, tpr, auc = _roc_points(item["y_true"], item["scores"])
        label = item["name"] or "Model"
        chart_series.append(
            {
                "name": f"{label} (AUC = {auc:.3f})",
                "x": fpr,
                "y": tpr,
                "color": item["color"],
                "width": 2.4,
                "markers": False,
            }
        )
    chart_kwargs = dict(chart_kwargs)
    chart_kwargs.setdefault("width", width)
    chart_kwargs.setdefault("height", height)
    chart_kwargs.setdefault("x_range", (0.0, 1.0))
    chart_kwargs.setdefault("y_range", (0.0, 1.02))
    chart_kwargs.setdefault("x_ticks", [0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    chart_kwargs.setdefault("y_ticks", [0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    chart_kwargs.setdefault("x_format", ".1f")
    chart_kwargs.setdefault("y_format", ".1f")
    chart_kwargs.setdefault("x_label", x_label)
    chart_kwargs.setdefault("y_label", y_label)
    chart_kwargs.setdefault("show_legend", show_legend)
    return line_chart(chart_series, **chart_kwargs)


def _pr_points(y_true, scores):
    pairs = sorted(zip(scores, y_true), key=lambda p: p[0], reverse=True)
    positives = sum(y_true)
    if positives == 0:
        raise ValueError("Precision-recall needs at least one positive example.")
    tp = 0
    fp = 0
    recall = [0.0]
    precision = [1.0]
    prev_score = None
    for score, label in pairs:
        if prev_score is not None and score != prev_score:
            recall.append(tp / positives)
            precision.append(tp / (tp + fp) if tp + fp else 1.0)
        if label == 1:
            tp += 1
        else:
            fp += 1
        prev_score = score
    recall.append(tp / positives)
    precision.append(tp / (tp + fp) if tp + fp else 1.0)
    # Collapse duplicate recall values (keep highest precision).
    condensed_r, condensed_p = [], []
    for r, p in sorted(zip(recall, precision)):
        if condensed_r and abs(r - condensed_r[-1]) < 1e-12:
            condensed_p[-1] = max(condensed_p[-1], p)
        else:
            condensed_r.append(r)
            condensed_p.append(p)
    area = sum(
        (condensed_r[i] - condensed_r[i - 1]) * condensed_p[i]
        for i in range(1, len(condensed_r))
    )
    return condensed_r, condensed_p, area


def precision_recall_curve(
    y_true=None,
    scores=None,
    *,
    series=None,
    width: int = 1120,
    height: int = 440,
    x_label: str = "Recall",
    y_label: str = "Precision",
    show_legend: bool = True,
    **chart_kwargs,
) -> str:
    """Precision-recall curve with average precision in the legend."""

    items = _normalize_classifier_series(y_true, scores, series)
    chart_series = []
    if len(items) == 1:
        positives = sum(items[0]["y_true"])
        base = positives / len(items[0]["y_true"])
        chart_series.append(
            {
                "name": f"Baseline ({base:.2f})",
                "x": [0.0, 1.0],
                "y": [base, base],
                "color": MUTED,
                "dash": "5 5",
                "width": 1.3,
                "markers": False,
            }
        )
    for item in items:
        recall, precision, area = _pr_points(item["y_true"], item["scores"])
        label = item["name"] or "Model"
        chart_series.append(
            {
                "name": f"{label} (AP = {area:.3f})",
                "x": recall,
                "y": precision,
                "color": item["color"],
                "width": 2.4,
                "markers": False,
            }
        )
    chart_kwargs = dict(chart_kwargs)
    chart_kwargs.setdefault("width", width)
    chart_kwargs.setdefault("height", height)
    chart_kwargs.setdefault("x_range", (0.0, 1.0))
    chart_kwargs.setdefault("y_range", (0.0, 1.02))
    chart_kwargs.setdefault("x_ticks", [0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    chart_kwargs.setdefault("y_ticks", [0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    chart_kwargs.setdefault("x_format", ".1f")
    chart_kwargs.setdefault("y_format", ".1f")
    chart_kwargs.setdefault("x_label", x_label)
    chart_kwargs.setdefault("y_label", y_label)
    chart_kwargs.setdefault("show_legend", show_legend)
    return line_chart(chart_series, **chart_kwargs)


def calibration_curve(
    y_true=None,
    probs=None,
    *,
    series=None,
    bins: int = 10,
    width: int = 1120,
    height: int = 440,
    x_label: str = "Mean predicted probability",
    y_label: str = "Fraction positive",
    show_legend: bool = True,
    **chart_kwargs,
) -> str:
    """Calibration curves with ECE in the legend."""

    items = _normalize_classifier_series(y_true, probs, series)
    if bins < 1:
        raise ValueError("bins must be positive.")
    chart_series = [
        {
            "name": "Perfectly calibrated",
            "x": [0.0, 1.0],
            "y": [0.0, 1.0],
            "color": MUTED,
            "dash": "5 5",
            "width": 1.3,
            "markers": False,
        }
    ]
    for item in items:
        yt = item["y_true"]
        sc = item["scores"]
        total = len(yt)
        bin_stats = []
        ece = 0.0
        for b in range(bins):
            lo = b / bins
            hi = (b + 1) / bins
            if b == bins - 1:
                idx = [i for i, p in enumerate(sc) if lo <= p <= hi]
            else:
                idx = [i for i, p in enumerate(sc) if lo <= p < hi]
            if not idx:
                continue
            mean_pred = sum(sc[i] for i in idx) / len(idx)
            mean_true = sum(yt[i] for i in idx) / len(idx)
            bin_stats.append((mean_pred, mean_true))
            ece += len(idx) / total * abs(mean_true - mean_pred)
        label = item["name"] or "Model"
        chart_series.append(
            {
                "name": f"{label} (ECE = {ece:.3f})",
                "x": [p[0] for p in bin_stats],
                "y": [p[1] for p in bin_stats],
                "color": item["color"],
                "width": 2.3,
                "markers": True,
                "marker_size": 4.6,
            }
        )
    chart_kwargs = dict(chart_kwargs)
    chart_kwargs.setdefault("width", width)
    chart_kwargs.setdefault("height", height)
    chart_kwargs.setdefault("x_range", (0.0, 1.0))
    chart_kwargs.setdefault("y_range", (0.0, 1.02))
    chart_kwargs.setdefault("x_ticks", [0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    chart_kwargs.setdefault("y_ticks", [0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    chart_kwargs.setdefault("x_format", ".1f")
    chart_kwargs.setdefault("y_format", ".1f")
    chart_kwargs.setdefault("x_label", x_label)
    chart_kwargs.setdefault("y_label", y_label)
    chart_kwargs.setdefault("show_legend", show_legend)
    return line_chart(chart_series, **chart_kwargs)


def confusion_matrix(
    y_true=None,
    y_pred=None,
    *,
    labels=None,
    matrix=None,
    normalize: bool = False,
    cell_w: int = 74,
    cell_h: int = 44,
    fmt=None,
    caption: str | None = "Rows: actual class, columns: predicted class",
    **heatmap_kwargs,
) -> str:
    """Confusion matrix rendered with the heatmap component."""

    if matrix is None:
        if y_true is None or y_pred is None:
            raise ValueError("Provide y_true and y_pred, or matrix=.")
        yt = list(y_true)
        yp = list(y_pred)
        if len(yt) != len(yp):
            raise ValueError("y_true and y_pred must have the same length.")
        if labels is None:
            label_set = sorted(set(yt) | set(yp), key=lambda v: str(v))
        else:
            label_set = list(labels)
        index = {label: i for i, label in enumerate(label_set)}
        counts = [[0 for _ in label_set] for _ in label_set]
        for actual, predicted in zip(yt, yp):
            if actual not in index or predicted not in index:
                raise ValueError("Found a class outside labels.")
            counts[index[actual]][index[predicted]] += 1
        data = counts
        labels = label_set
    else:
        data = [list(row) for row in matrix]
        if labels is None:
            labels = [str(i) for i in range(len(data))]

    if normalize:
        normalized = []
        for row in data:
            row_sum = sum(row) or 1
            normalized.append([v / row_sum for v in row])
        data = normalized
        if fmt is None:
            fmt = "{:.0%}"
    elif fmt is None:
        fmt = "{:.0f}"

    max_value = max(max(row) for row in data) or 1
    heatmap_kwargs.setdefault("min_value", 0)
    heatmap_kwargs.setdefault("max_value", max_value)
    return heatmap(
        data,
        row_labels=labels,
        col_labels=labels,
        cell_w=cell_w,
        cell_h=cell_h,
        fmt=fmt,
        caption=caption,
        **heatmap_kwargs,
    )
