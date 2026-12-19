#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["msgspec", "requests"]
# ///
"""Typed CLI for X viral discovery, post inspection, and account performance via compatible X reads."""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from typing import Any

import msgspec
import requests

BASE_URL = "https://api.twitterapi.io"
TIMEOUT_SECONDS = 30
TWEET_ID_RE = re.compile(r"(?:status/|statuses/)(\d+)|^(\d{10,25})$")


class Author(msgspec.Struct, omit_defaults=True):
    id: str | None = None
    userName: str | None = None
    name: str | None = None
    followers: int | None = None
    isBlueVerified: bool | None = None


class Tweet(msgspec.Struct, omit_defaults=True):
    id: str | None = None
    url: str | None = None
    text: str | None = None
    createdAt: str | None = None
    likeCount: int | None = None
    retweetCount: int | None = None
    replyCount: int | None = None
    quoteCount: int | None = None
    viewCount: int | None = None
    bookmarkCount: int | None = None
    isReply: bool | None = None
    isRetweet: bool | None = None
    isQuote: bool | None = None
    conversationId: str | None = None
    inReplyToId: str | None = None
    inReplyToUsername: str | None = None
    author: Author | None = None


class SearchResponse(msgspec.Struct, omit_defaults=True):
    tweets: list[Tweet] | None = None
    has_next_page: bool | None = None
    next_cursor: str | None = None


class UserTweetsData(msgspec.Struct, omit_defaults=True):
    tweets: list[Tweet] | None = None


class UserTweetsResponse(msgspec.Struct, omit_defaults=True):
    tweets: list[Tweet] | None = None
    data: UserTweetsData | None = None
    has_next_page: bool | None = None
    next_cursor: str | None = None


def s(val: str | None) -> str:
    return val or ""


def n(val: int | None) -> int:
    return val or 0


def auth(t: Tweet) -> Author:
    return t.author if t.author is not None else Author()


def api_credentials() -> tuple[str, str]:
    key = os.environ.get("BLIPBIRD_API_KEY", "").strip()
    if key:
        return "https://api.blipbird.com", key
    key = os.environ.get("TWITTERAPI_IO_API_KEY", "").strip()
    if not key:
        print("Set BLIPBIRD_API_KEY to enable paid X reads.", file=sys.stderr)
        sys.exit(1)
    return BASE_URL, key


def api_get(path: str, params: dict[str, Any]) -> bytes:
    base, key = api_credentials()
    url = f"{base}{path}"
    headers = {"X-API-Key": key}
    for attempt in range(4):
        try:
            resp = requests.get(url, headers=headers, params=params, timeout=TIMEOUT_SECONDS, allow_redirects=False)
        except requests.RequestException as exc:
            if attempt == 3:
                print(f"Network error calling {path}: {exc}", file=sys.stderr)
                sys.exit(1)
            time.sleep(2**attempt)
            continue
        if resp.status_code in (429, 500, 502, 503) and attempt < 3:
            time.sleep(2 ** (attempt + 1))
            continue
        if resp.status_code == 410 and base == BASE_URL:
            sys.exit("TwitterAPI.io has shut down. Set BLIPBIRD_API_KEY to switch X reads.")
        if resp.status_code != 200:
            sys.exit(f"HTTP {resp.status_code} on {path}")
        try:
            payload = msgspec.json.decode(resp.content)
        except msgspec.DecodeError:
            sys.exit(f"Invalid JSON on {path}")
        if not isinstance(payload, dict) or payload.get("error") or payload.get("status") in ("error", "failed"):
            sys.exit(f"API error on {path}")
        return resp.content
    print(f"Failed calling {path} after retries.", file=sys.stderr)
    sys.exit(1)


def parse_created(raw: str | None) -> datetime | None:
    if not raw:
        return None
    for fmt in ("%a %b %d %H:%M:%S %z %Y", "%Y-%m-%dT%H:%M:%S%z"):
        try:
            return datetime.strptime(raw, fmt)
        except ValueError:
            continue
    try:
        return datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        return None


def calc_median(values: list[float]) -> float:
    clean = sorted(v for v in values if v is not None)
    if not clean:
        return 0.0
    mid = len(clean) // 2
    return clean[mid] if len(clean) % 2 else (clean[mid - 1] + clean[mid]) / 2.0


def outlier_label(ratio: float) -> str:
    if ratio >= 10.0:
        return "fire_10x"
    if ratio >= 3.0:
        return "bolt_3x"
    if ratio >= 1.5:
        return "up_1.5x"
    return "normal"


def tweet_url(t: Tweet) -> str:
    if t.url:
        return t.url
    handle = s(auth(t).userName)
    tid = s(t.id)
    if handle and tid:
        return f"https://x.com/{handle}/status/{tid}"
    return f"https://x.com/i/web/status/{tid}"


def extract_tweet_id(value: str) -> str:
    match = TWEET_ID_RE.search(value.strip())
    if not match:
        print(f"Error: could not extract tweet ID from '{value}'.", file=sys.stderr)
        sys.exit(1)
    return match.group(1) or match.group(2)


def cmd_scan(args: argparse.Namespace) -> None:
    queries: list[str] = json.loads(args.queries_json)
    suppress_terms: list[str] = [term.lower() for term in json.loads(args.suppress_json)]
    half_life = float(os.environ.get("X_AGE_HALF_LIFE_HOURS", "36"))
    suppress_penalty = float(os.environ.get("X_SUPPRESS_PENALTY", "0.5"))
    norm_cap = float(os.environ.get("X_NORMALIZATION_CAP", "5.0"))

    now = datetime.now(timezone.utc)
    until_ts = int(now.timestamp())
    since_ts = int((now - timedelta(hours=args.hours)).timestamp())

    raw_by_id: dict[str, Tweet] = {}
    for base_query in queries:
        full_query = f"{base_query} since_time:{since_ts} until_time:{until_ts}"
        if len(full_query) > 512:
            full_query = full_query[:512]
        cursor = ""
        for _ in range(args.max_pages):
            params: dict[str, Any] = {"query": full_query, "queryType": args.query_type}
            if cursor:
                params["cursor"] = cursor
            payload = msgspec.json.decode(api_get("/twitter/tweet/advanced_search", params), type=SearchResponse)
            for t in payload.tweets or []:
                tid = s(t.id)
                text = s(t.text)
                if not tid or t.isRetweet or t.isReply or text.startswith("RT @"):
                    continue
                raw_by_id[tid] = t
            if not payload.has_next_page or not payload.next_cursor or payload.next_cursor == cursor:
                break
            cursor = payload.next_cursor

    tweets = list(raw_by_id.values())
    if not tweets:
        print(json.dumps({"generated_at": now.isoformat(), "window_hours": args.hours, "total_fetched": 0, "candidates": []}))
        return

    scored: list[dict[str, Any]] = []
    for t in tweets:
        created = parse_created(t.createdAt)
        age_h = max(0.5, (now - created).total_seconds() / 3600.0) if created else 999.0
        views = max(n(t.viewCount), 0)
        followers = max(n(auth(t).followers), 0)
        likes = n(t.likeCount)
        reposts = n(t.retweetCount)
        replies = n(t.replyCount)
        quotes = n(t.quoteCount)
        bookmarks = n(t.bookmarkCount)
        eng = likes + reposts + replies + quotes
        reach_ratio = (views / followers) if followers > 0 else 0.0
        eng_rate = (eng / views) if views > 0 else 0.0
        bookmark_rate = (bookmarks / views) if views > 0 else 0.0
        velocity = eng / age_h
        reply_like_ratio = replies / max(likes, 1)
        spread = reposts + quotes
        views_per_day = views / max(age_h / 24.0, 0.25)
        outlier_rank = (
            math.log(max(reach_ratio, 1.0)) * math.log(max(followers, 10))
            if reach_ratio > 1.0 and followers > 0
            else 0.0
        )
        lower_text = s(t.text).lower()
        flags = [term for term in suppress_terms if term in lower_text]
        scored.append(
            {
                "tweet": t,
                "age_hours": round(age_h, 1),
                "reach_ratio": reach_ratio,
                "engagement_rate": eng_rate,
                "bookmark_rate": bookmark_rate,
                "velocity": velocity,
                "reply_like_ratio": reply_like_ratio,
                "spread": spread,
                "views_per_day": round(views_per_day, 1),
                "outlier_rank": round(outlier_rank, 3),
                "flags": flags,
            }
        )

    medians = {
        field: calc_median([row[field] for row in scored]) or 1e-9
        for field in ("velocity", "bookmark_rate", "reach_ratio", "spread", "engagement_rate")
    }
    weights = {
        "velocity": 0.25,
        "bookmark_rate": 0.22,
        "reach_ratio": 0.23,
        "spread": 0.15,
        "engagement_rate": 0.10,
        "reply_quality": 0.05,
    }

    results: list[dict[str, Any]] = []
    for row in scored:
        t: Tweet = row["tweet"]
        a = auth(t)
        norm = {k: min(norm_cap, row[k] / medians[k]) for k in medians}
        reply_q = min(norm_cap, row["reply_like_ratio"] / 0.15)
        raw_score = (
            weights["velocity"] * norm["velocity"]
            + weights["bookmark_rate"] * norm["bookmark_rate"]
            + weights["reach_ratio"] * norm["reach_ratio"]
            + weights["spread"] * norm["spread"]
            + weights["engagement_rate"] * norm["engagement_rate"]
            + weights["reply_quality"] * reply_q
        )
        decay = 0.5 ** (row["age_hours"] / half_life)
        final_score = raw_score * decay * (suppress_penalty if row["flags"] else 1.0)
        top_drivers = [k for k, _ in sorted(norm.items(), key=lambda kv: -kv[1])[:2]]
        results.append(
            {
                "tweet_id": s(t.id),
                "url": tweet_url(t),
                "author_handle": s(a.userName),
                "author_name": s(a.name),
                "author_followers": n(a.followers),
                "posted_at": s(t.createdAt),
                "age_hours": row["age_hours"],
                "text": s(t.text).strip(),
                "score": round(final_score, 4),
                "outlier_label": outlier_label(row["reach_ratio"]),
                "outlier_rank": row["outlier_rank"],
                "top_drivers": top_drivers,
                "suppress_flags": row["flags"],
                "metrics": {
                    "views": n(t.viewCount),
                    "likes": n(t.likeCount),
                    "reposts": n(t.retweetCount),
                    "replies": n(t.replyCount),
                    "quotes": n(t.quoteCount),
                    "bookmarks": n(t.bookmarkCount),
                },
                "signals": {
                    "reach_ratio": round(row["reach_ratio"], 3),
                    "engagement_rate": round(row["engagement_rate"], 4),
                    "bookmark_rate": round(row["bookmark_rate"], 4),
                    "velocity_per_hour": round(row["velocity"], 2),
                    "views_per_day": row["views_per_day"],
                    "reply_like_ratio": round(row["reply_like_ratio"], 3),
                },
            }
        )

    results.sort(key=lambda r: -r["score"])
    out = {
        "generated_at": now.isoformat(),
        "window_hours": args.hours,
        "total_fetched": len(tweets),
        "candidates": results[: args.top],
    }
    print(json.dumps(out, indent=2))


def cmd_inspect(args: argparse.Namespace) -> None:
    tid = extract_tweet_id(args.tweet)
    root_payload = msgspec.json.decode(
        api_get("/twitter/tweets", {"tweet_ids": tid}),
        type=SearchResponse,
    )
    root_tweets = root_payload.tweets or []
    if not root_tweets:
        print(f"Error: tweet {tid} not found.", file=sys.stderr)
        sys.exit(1)
    root = root_tweets[0]

    replies: list[Tweet] = []
    cursor = ""
    pages = max(1, math.ceil(args.max_replies / 20))
    for _ in range(pages):
        params: dict[str, Any] = {"tweetId": tid}
        if cursor:
            params["cursor"] = cursor
        page = msgspec.json.decode(api_get("/twitter/tweet/replies", params), type=SearchResponse)
        page_tweets = page.tweets or []
        if not page_tweets:
            break
        replies.extend(page_tweets)
        if not page.has_next_page or not page.next_cursor or page.next_cursor == cursor or len(replies) >= args.max_replies:
            break
        cursor = page.next_cursor

    root_author = auth(root)
    author_lower = s(root_author.userName).lower()
    thread_parts = [
        {
            "tweet_id": s(r.id),
            "url": tweet_url(r),
            "posted_at": s(r.createdAt),
            "text": s(r.text).strip(),
            "likes": n(r.likeCount),
        }
        for r in replies
        if s(auth(r).userName).lower() == author_lower and s(r.id) != s(root.id)
    ]
    audience = [
        {
            "tweet_id": s(r.id),
            "url": tweet_url(r),
            "author_handle": s(auth(r).userName),
            "likes": n(r.likeCount),
            "replies": n(r.replyCount),
            "text": s(r.text).strip(),
        }
        for r in replies
        if s(auth(r).userName).lower() != author_lower
    ]
    audience.sort(key=lambda r: (-r["likes"], -r["replies"]))

    followers = n(root_author.followers)
    views = n(root.viewCount)
    out = {
        "post": {
            "tweet_id": s(root.id),
            "url": tweet_url(root),
            "author_handle": s(root_author.userName),
            "author_followers": followers,
            "posted_at": s(root.createdAt),
            "text": s(root.text).strip(),
            "metrics": {
                "views": views,
                "likes": n(root.likeCount),
                "reposts": n(root.retweetCount),
                "replies": n(root.replyCount),
                "quotes": n(root.quoteCount),
                "bookmarks": n(root.bookmarkCount),
            },
            "reach_ratio": round(views / followers, 3) if followers > 0 else 0.0,
        },
        "thread_parts": thread_parts,
        "audience_replies": audience[: args.max_replies],
    }
    print(json.dumps(out, indent=2))


def cmd_user_posts(args: argparse.Namespace) -> None:
    handle = args.handle.lstrip("@")
    now = datetime.now(timezone.utc)
    collected: list[Tweet] = []
    cursor = ""
    for _ in range(args.max_pages):
        params: dict[str, Any] = {"userName": handle, "includeReplies": "false"}
        if cursor:
            params["cursor"] = cursor
        page = msgspec.json.decode(api_get("/twitter/user/last_tweets", params), type=UserTweetsResponse)
        batch = (page.data.tweets if (page.data and page.data.tweets) else page.tweets) or []
        if not batch:
            break
        for t in batch:
            text = s(t.text)
            if not s(t.id) or t.isRetweet or t.isReply or text.startswith("RT @"):
                continue
            created = parse_created(t.createdAt)
            age_h = (now - created).total_seconds() / 3600.0 if created else 999.0
            if age_h < args.min_age_hours:
                continue
            collected.append(t)
        if not page.has_next_page or not page.next_cursor or page.next_cursor == cursor:
            break
        cursor = page.next_cursor

    if not collected:
        print(json.dumps({"handle": handle, "total_posts": 0, "baselines": {}, "posts": []}))
        return

    median_views = calc_median([float(n(t.viewCount)) for t in collected]) or 1.0
    eng_rates = [
        ((n(t.likeCount) + n(t.retweetCount) + n(t.replyCount) + n(t.quoteCount)) / n(t.viewCount))
        if n(t.viewCount) > 0
        else 0.0
        for t in collected
    ]
    bm_rates = [(n(t.bookmarkCount) / n(t.viewCount)) if n(t.viewCount) > 0 else 0.0 for t in collected]
    median_eng = calc_median(eng_rates)
    median_bm = calc_median(bm_rates)

    posts = []
    for t, er, br in zip(collected, eng_rates, bm_rates):
        views = n(t.viewCount)
        x_usual = round(views / median_views, 2) if median_views > 0 else 0.0
        posts.append(
            {
                "tweet_id": s(t.id),
                "url": tweet_url(t),
                "posted_at": s(t.createdAt),
                "text": s(t.text).strip(),
                "views": views,
                "likes": n(t.likeCount),
                "reposts": n(t.retweetCount),
                "replies": n(t.replyCount),
                "quotes": n(t.quoteCount),
                "bookmarks": n(t.bookmarkCount),
                "x_usual": x_usual,
                "outlier_label": outlier_label(x_usual),
                "engagement_rate": round(er, 4),
                "bookmark_rate": round(br, 4),
            }
        )

    out = {
        "handle": handle,
        "total_posts": len(posts),
        "baselines": {
            "median_views": round(median_views, 1),
            "median_engagement_rate": round(median_eng, 4),
            "median_bookmark_rate": round(median_bm, 4),
        },
        "posts": posts,
    }
    print(json.dumps(out, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description="X viral content client for TwitterAPI.io")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_scan = sub.add_parser("scan", help="Search X and rank viral outlier posts")
    p_scan.add_argument("--queries-json", required=True, help="JSON list of X search queries")
    p_scan.add_argument("--suppress-json", default="[]", help="JSON list of hype terms to penalize")
    p_scan.add_argument("--hours", type=int, default=36, help="Lookback window in hours")
    p_scan.add_argument("--max-pages", type=int, default=2, help="Max pages per query")
    p_scan.add_argument("--query-type", default="Top", choices=("Top", "Latest"))
    p_scan.add_argument("--top", type=int, default=15, help="Max candidates to return")

    p_inspect = sub.add_parser("inspect", help="Fetch a tweet, its thread, and top audience replies")
    p_inspect.add_argument("--tweet", required=True, help="Tweet ID or X post URL")
    p_inspect.add_argument("--max-replies", type=int, default=40, help="Max audience replies to return")

    p_user = sub.add_parser("user-posts", help="Fetch a user's recent original posts and baseline")
    p_user.add_argument("--handle", default=os.environ.get("X_HANDLE"), required=not os.environ.get("X_HANDLE"))
    p_user.add_argument("--max-pages", type=int, default=2)
    p_user.add_argument("--min-age-hours", type=float, default=0.0)

    args = parser.parse_args()
    match args.cmd:
        case "scan":
            cmd_scan(args)
        case "inspect":
            cmd_inspect(args)
        case "user-posts":
            cmd_user_posts(args)


if __name__ == "__main__":
    main()
