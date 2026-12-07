#!/usr/bin/env python3
"""Build the weekly X performance report with pumpup.report."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import altair as alt
import msgspec
import polars as pl
from pumpup import report


class TaggedPost(msgspec.Struct, omit_defaults=True):
    tweet_id: str
    url: str
    posted_at: str
    text_preview: str
    views: int
    likes: int
    reposts: int
    replies: int
    bookmarks: int
    x_usual: float
    engagement_rate: float
    bookmark_rate: float
    hook_type: str = "other"
    format: str = "single"
    topic: str = "general"


class ReportPayload(msgspec.Struct):
    handle: str
    median_views: float
    median_engagement_rate: float
    median_bookmark_rate: float
    summary_markdown: str
    posts: list[TaggedPost]


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate weekly X performance report")
    parser.add_argument("--input", required=True, help="Path to JSON payload")
    args = parser.parse_args()

    raw = Path(args.input).read_bytes()
    payload = msgspec.json.decode(raw, type=ReportPayload)
    if not payload.posts:
        print("Error: no posts provided for report.", file=sys.stderr)
        sys.exit(1)

    df = pl.DataFrame(
        [
            {
                "posted_at": p.posted_at,
                "hook_type": p.hook_type,
                "format": p.format,
                "topic": p.topic,
                "views": p.views,
                "x_usual": p.x_usual,
                "engagement_pct": round(p.engagement_rate * 100.0, 2),
                "bookmark_pct": round(p.bookmark_rate * 100.0, 2),
                "likes": p.likes,
                "bookmarks": p.bookmarks,
                "text_preview": p.text_preview,
                "url": p.url,
            }
            for p in payload.posts
        ]
    )

    by_hook = (
        df.group_by("hook_type")
        .agg(pl.col("x_usual").mean().round(2).alias("avg_x_usual"), pl.len().alias("posts"))
        .sort("avg_x_usual", descending=True)
    )
    hook_chart = (
        alt.Chart(by_hook)
        .mark_bar()
        .encode(
            x=alt.X("avg_x_usual:Q", title="Average views vs median (x usual)"),
            y=alt.Y("hook_type:N", sort="-x", title="Hook type"),
            tooltip=["hook_type", "avg_x_usual", "posts"],
        )
    )

    top_post = max(payload.posts, key=lambda p: p.x_usual)
    outliers = sum(1 for p in payload.posts if p.x_usual >= 1.5)

    out_path = report.save(
        "weekly_x_performance",
        report.group(
            report.metric("Posts analyzed", str(len(payload.posts)), id="m_posts"),
            report.metric("Median views", f"{int(payload.median_views):,}", id="m_views"),
            report.metric("Outliers (1.5x+)", str(outliers), id="m_outliers", intent="positive" if outliers else "neutral"),
            report.metric("Top post multiple", f"{top_post.x_usual:.1f}x", id="m_top", intent="positive"),
            id="headline_metrics",
            columns=4,
            title=f"@{payload.handle} baseline",
        ),
        report.markdown(payload.summary_markdown, id="summary", title="What worked and what to test next"),
        report.chart(hook_chart, id="hook_perf", dataset="hook_perf_data", title="Performance by hook type"),
        report.toggle(
            report.datatable(df, id="posts_table", dataset="posts_data"),
            id="all_posts_toggle",
            title="All analyzed posts",
        ),
        title=f"Weekly X Performance — @{payload.handle}",
    )
    print(json.dumps({"report_path": str(out_path)}))


if __name__ == "__main__":
    main()
