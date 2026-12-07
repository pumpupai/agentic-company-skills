from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Literal

import altair as alt
import msgspec
import polars as pl
from pumpup import report


class MetricSpec(msgspec.Struct):
    label: str
    value: str
    id: str
    change: str | None = None
    intent: Literal["positive", "negative", "neutral"] | None = None


class TableSpec(msgspec.Struct):
    id: str
    title: str
    rows: list[dict[str, Any]]
    collapsed: bool = False


class ChartSpec(msgspec.Struct):
    id: str
    title: str
    dataset: str
    x: str
    y: str
    color: str | None = None
    mark: Literal["bar", "line", "point"] = "bar"


class SectionSpec(msgspec.Struct):
    id: str
    title: str
    markdown: str
    collapsed: bool = False


class ReportPayload(msgspec.Struct):
    report_name: str
    title: str
    summary_markdown: str
    metrics: list[MetricSpec] = []
    tables: list[TableSpec] = []
    charts: list[ChartSpec] = []
    sections: list[SectionSpec] = []


def _build_chart(spec: ChartSpec, df: pl.DataFrame) -> alt.TopLevelMixin:
    base = alt.Chart(df)
    match spec.mark:
        case "line":
            chart = base.mark_line(point=True)
        case "point":
            chart = base.mark_point()
        case _:
            chart = base.mark_bar()

    enc: dict[str, Any] = {"x": spec.x, "y": spec.y}
    if spec.color and spec.color in df.columns:
        enc["color"] = spec.color
    return chart.encode(**enc).properties(width="container", height=280)


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: uv run scripts/build_seo_report.py <payload.json>", file=sys.stderr)
        return 2

    payload_path = Path(sys.argv[1])
    if not payload_path.is_file():
        print(f"Payload file not found: {payload_path}", file=sys.stderr)
        return 1

    try:
        payload = msgspec.json.decode(payload_path.read_bytes(), type=ReportPayload)
    except Exception as exc:
        print(f"Invalid report payload JSON: {exc}", file=sys.stderr)
        return 1

    blocks: list[Any] = []

    if payload.metrics:
        metric_blocks = [
            report.metric(
                m.label,
                m.value,
                id=m.id,
                change=m.change,
                intent=m.intent,
            )
            for m in payload.metrics
        ]
        cols = min(len(metric_blocks), 4)
        blocks.append(report.group(*metric_blocks, id="headline_metrics", columns=cols))

    blocks.append(report.markdown(payload.summary_markdown, id="summary", title="Executive Summary"))

    datasets: dict[str, pl.DataFrame] = {}
    for tbl in payload.tables:
        if not tbl.rows:
            continue
        df = pl.DataFrame(tbl.rows)
        datasets[tbl.id] = df
        dt_block = report.datatable(df, id=tbl.id, dataset=tbl.id, title=tbl.title)
        if tbl.collapsed:
            blocks.append(report.toggle(dt_block, id=f"{tbl.id}_toggle", title=tbl.title))
        else:
            blocks.append(dt_block)

    for ch in payload.charts:
        df = datasets.get(ch.dataset)
        if df is None or df.is_empty():
            continue
        if ch.x not in df.columns or ch.y not in df.columns:
            continue
        alt_chart = _build_chart(ch, df)
        blocks.append(report.chart(alt_chart, id=ch.id, dataset=ch.dataset, title=ch.title))

    for sec in payload.sections:
        md_block = report.markdown(sec.markdown, id=sec.id, title=sec.title)
        if sec.collapsed:
            blocks.append(report.toggle(md_block, id=f"{sec.id}_toggle", title=sec.title))
        else:
            blocks.append(md_block)

    out_path = report.save(payload.report_name, *blocks, title=payload.title)
    print(json.dumps({"report_path": str(out_path)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
