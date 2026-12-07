---
name: community-mention-monitor
description: "Monitor HackerNews and Reddit for posts matching an ideal customer profile, deduplicate threads in a shared table, and draft tailored replies for human approval and manual posting. Use when the user wants to find relevant community conversations, do social listening on HN or Reddit, spot buying-intent threads, or draft helpful non-spammy community replies."
metadata:
  division: marketing
  author: "Leo Anthias"
  version: 1
  tags: [growth, outreach, research, sales]
---

# Community Mention Monitor

[![Run on Pump Up](https://raw.githubusercontent.com/pumpupai/agentic-company-skills/main/assets/run-on-pump-up.svg)](https://app.pumpup.com/projects/new?idea=Install%20this%20skill%3A%20https%3A%2F%2Fgithub.com%2Fpumpupai%2Fagentic-company-skills%2Ftree%2Fmain%2Fmarketing%2Fcommunity-mention-monitor)

> Monitors HackerNews and Reddit for posts matching your ideal customer profile, deduplicates threads in a shared table, and drafts tailored replies for human approval and manual posting.

> **Supporting files:** this skill references `hn_client.py`, `reply_guide.md`, not included here. Recreate what you need from the descriptions below.

Monitors HackerNews and Reddit for relevant posts and comments matching your ideal customer profile (ICP), deduplicates seen threads in a shared table, notifies your team, and drafts tailored replies for human review and manual posting. Built for founders, growth, marketing, and community teams.

---

## Project Setup & Shared Instructions

Customize these sections in the project instructions for your organization before enabling schedules:

### ICP and relevance criteria
Define when a post or comment is relevant to your organization. For example:
- The author matches your target persona (e.g., role, company stage, or team function).
- The author is asking for a tool, workflow, or advice related to the problem your product solves.
- The author is open to solutions in your category.

### Exclusions
Define what agents should skip. For example:
- Topics outside your product scope or target use case.
- Posts that are critical, sarcastic, or hostile toward your category.
- Self-promotion, launch announcements, or vendor posts selling a competing product.
- Off-topic discussions without a clear question, need, or interest.

### Shared deduplication rule
- All agents share the `Seen Mentions` table, keyed by `mention_key` (`hn:<objectID>` for HackerNews, `reddit:<id>` for Reddit).
- Always check `Seen Mentions` before queueing a thread so the same post or comment is never flagged twice.

### Reply voice and product context
- Read `project/reply_guide.md` before drafting any reply. Customize `project/reply_guide.md` with your product positioning and voice rules.

### Project Metadata Keys
Configure these keys in project metadata:

| Key | Description | Example / Default |
| --- | --- | --- |
| `search_terms` | Default keywords and pain-point phrases to search on Reddit (and HackerNews unless overridden) | `["<keyword 1>", "<keyword 2>", "<pain point>"]` |
| `hn_max_results_per_query` | Max HackerNews items fetched per query | `25` |
| `reddit_max_posts_per_query` | Max Reddit posts fetched per query | `25` |
| `reddit_max_comments_per_query` | Max Reddit comments fetched per query | `50` |
| `reddit_actor` | Apify actor identifier used to scrape Reddit | `harshmaur/reddit-scraper` |
| `env.HN_API_BASE` | Base URL for the HackerNews Algolia API | `https://hn.algolia.com/api/v1` |

---

## Agents

### 1. HackerNews Scout
Scans recent HackerNews stories and comments and starts a `Reply Drafter` run for each unseen ICP match.

- **How it starts:** Scheduled hourly on weekdays (`0 8-19 * * 1-5`, UTC) or manual run with optional input `since_hours` (number).
- **Agent metadata:** Optional `search_terms` list to override project-level queries with HackerNews-specific terms.
- **Output:** `since_hours`, `scanned_count`, `queued_count`, `skipped_count`, and the list of queued `mention_key` values.
- **Hard rules:**
  - Read `search_terms` and `hn_max_results_per_query` from metadata.
  - Never start `Reply Drafter` for an item already present in `Seen Mentions`.
  - Never send notifications directly; `Reply Drafter` notifies the team after verifying full context.
- **Approvals:** None.

**Steps:**
1. **Search HackerNews** (Owner: Agent | Group: Ready | Exits: `Filter and hand off`, `Scan failed`)
   - Determine `since_hours`: use input if provided; otherwise Monday 08:00 UTC = `62`, Tuesday–Friday 08:00 UTC = `14`, other weekday scheduled runs = `1.5`, other manual runs with no input = `24`.
   - Run `uv run project/hn_client.py search --since-hours <hours> --limit <hn_max_results_per_query>` with `--query "<term>"` for each term in `search_terms`.
   - Retry once on failure; if it still fails, exit to `Scan failed`.
   - Checklist: HackerNews API queried.
2. **Filter and hand off** (Owner: Agent | Group: In Progress | Exits: `Scan complete`, `Scan failed`)
   - For each item: skip if `mention_key` already exists in `Seen Mentions`.
   - Evaluate against the project ICP and exclusions rules.
   - If it does not fit, upsert `Seen Mentions` with `status: "skipped"` and item metadata.
   - If it fits, upsert `Seen Mentions` with `status: "queued"` and start `Reply Drafter` (fire-and-forget) passing `mention_key`, `platform: "hackernews"`, `item_type`, `url`, `title`, `author`, `excerpt`, and `why_relevant`.
   - Checklist: Seen mentions filtered; Reply Drafter started for matches.
3. **Scan complete** (Owner: Agent | Group: Complete)
   - Scan finished and matching threads were queued.
4. **Scan failed** (Owner: Agent | Group: Failed)
   - HackerNews API search could not be completed.

---

### 2. Reddit Scout
Scans recent Reddit posts and comments via Apify and starts a `Reply Drafter` run for each unseen ICP match.

- **How it starts:** Scheduled 3 times per weekday (`0 9,13,17 * * 1-5`, UTC) or manual run with optional input `posted_after` (string, e.g., `"1 day"` or `"6 hours"`).
- **Tools required:** Apify (`apify_call_actor`, `apify_get_actor_run`, `apify_get_dataset_items`).
- **Output:** `posted_after`, `scanned_count`, `queued_count`, `skipped_count`, and the list of queued `mention_key` values.
- **Hard rules:**
  - Read `search_terms`, `reddit_actor`, `reddit_max_posts_per_query`, and `reddit_max_comments_per_query` from metadata.
  - Never start `Reply Drafter` for an item already present in `Seen Mentions`.
  - Never send notifications directly; `Reply Drafter` notifies the team after verifying full context.
- **Approvals:** None.

**Steps:**
1. **Search Reddit** (Owner: Agent | Group: Ready | Exits: `Filter and hand off`, `Scan failed`)
   - Determine `posted_after`: use input if provided; otherwise Monday 09:00 UTC = `"3 days"`, Tuesday–Friday 09:00 UTC = `"1 day"`, weekday 13:00/17:00 UTC = `"1 day"` (then keep only items from the last 5 hours), other manual runs = `"1 day"`.
   - Call `apify_call_actor` with `reddit_actor`, `searchTerms` from `search_terms`, `searchPosts: true`, `searchComments: true`, `searchSort: "new"`, `postedAfter`, `commentedAfter`, `maxPostsCount`, and `maxCommentsCount`.
   - Retry once on failure; if it still fails, exit to `Scan failed`.
   - Checklist: Reddit searched via Apify.
2. **Filter and hand off** (Owner: Agent | Group: In Progress | Exits: `Scan complete`, `Scan failed`)
   - For each post or comment: build `mention_key` as `reddit:<parsedId>` (falling back to `reddit:<id>`) and skip if already in `Seen Mentions`.
   - Evaluate against the project ICP and exclusions rules.
   - If it does not fit, upsert `Seen Mentions` with `status: "skipped"` and item metadata.
   - If it fits, upsert `Seen Mentions` with `status: "queued"` and start `Reply Drafter` (fire-and-forget) passing `mention_key`, `platform: "reddit"`, `item_type`, `url`, `title`, `author`, `excerpt`, and `why_relevant`.
   - Checklist: Seen mentions filtered; Reply Drafter started for matches.
3. **Scan complete** (Owner: Agent | Group: Complete)
   - Scan finished and matching threads were queued.
4. **Scan failed** (Owner: Agent | Group: Failed)
   - Apify Reddit search could not be completed.

---

### 3. Reply Drafter
Handles a single Reddit or HackerNews post or comment, verifies full thread context, drafts a tailored reply, notifies the team, and waits for human approval and manual posting.

- **How it starts:** Triggered by `HackerNews Scout` or `Reddit Scout`, or submitted via the `Draft a reply for a thread` form.
- **Case input:** `url` (required); optional `mention_key`, `platform`, `item_type`, `title`, `author`, `excerpt`, `why_relevant`.
- **Tools required:** Apify (`apify_apify__web_fetch`, `apify_call_actor`, `apify_get_dataset_items`).
- **Output:** `mention_key`, `platform`, `url`, `title`, `draft_reply`, `decision` (`approved_posted`, `rejected`, or `skipped`), and `final_note`.
- **Hard rules:**
  - Never post anything to Reddit or HackerNews automatically; a person always posts the reply manually.
  - Notify the team using Pump Up notifications (`notifyMembers`).
  - Follow `project/reply_guide.md` for voice and structure.
- **Approvals:** Human approval required in `Await approval and action` before marking a reply as posted (supports up to 3 revision rounds).

**Steps:**
1. **Read thread** (Owner: Agent | Group: Ready | Exits: `Draft and notify`, `Skipped or failed`)
   - Derive `platform` and `mention_key` from `url` when omitted. Skip and exit to `Skipped or failed` if `Seen Mentions` already has `approved_posted` or `rejected`.
   - Fetch full context: run `uv run project/hn_client.py item --id <id>` for HackerNews, or call `apify_apify__web_fetch` (falling back to `apify_call_actor` with `reddit_actor` and up to 15 comments) for Reddit.
   - Re-check full context against ICP and exclusions rules; if it fails, upsert `status: "skipped"` and exit to `Skipped or failed`. If fetching fails after one retry and `excerpt` is empty, exit to `Skipped or failed`.
   - Checklist: Thread context fetched; ICP fit verified.
2. **Draft and notify** (Owner: Agent | Group: In Progress | Exits: `Await approval and action`, `Skipped or failed`)
   - Read `project/reply_guide.md` and write a tailored draft reply.
   - Upsert `Seen Mentions` with `status: "queued"`, current UTC timestamp in `found_at`, and a one-sentence `summary`.
   - Call `notifyMembers` with platform, thread title, direct `url`, why it fits the ICP, and the draft reply, noting it is waiting in the approvals inbox.
   - Checklist: Reply drafted; Team notified.
3. **Await approval and action** (Owner: Agent | Group: In Progress | Exits: `Posted`, `Rejected`, `Skipped or failed`)
   - Open an approval request including `Platform`, `Thread URL`, `Author`, `Draft Reply`, and why it fits the ICP. Ask the reviewer to approve once posted manually, reject to skip, or request edits.
   - `APPROVE`: upsert `Seen Mentions` with `status: "approved_posted"`, verify the write, and exit to `Posted`.
   - `EDIT_AND_APPROVE` or `REQUEST_MORE_INFO`: revise the draft using the reviewer's feedback and open a new approval request (up to 3 revisions; exit to `Skipped or failed` if unresolved).
   - `REJECT`: upsert `Seen Mentions` with `status: "rejected"` and exit to `Rejected`.
   - `ESCALATE` or timeout: record the note and exit to `Skipped or failed`.
   - Checklist: Approval decision recorded; Seen Mentions updated.
4. **Posted** (Owner: Agent | Group: Complete)
   - Reviewer approved and manually posted the reply.
5. **Rejected** (Owner: Agent | Group: Complete)
   - Reviewer chose not to reply.
6. **Skipped or failed** (Owner: Agent | Group: Failed)
   - Thread was out of ICP, already handled, timed out, or could not be fetched.

---

## Forms

### Draft a reply for a thread
- **Starts agent:** `Reply Drafter`
- **Description:** Paste a Reddit or HackerNews thread or comment link to draft a reply and add it to your approvals inbox.
- **Public link:** Off

| Field ID | Label | Type | Required | Options |
| --- | --- | --- | --- | --- |
| `url` | Thread or comment URL | URL | Yes | — |
| `why_relevant` | Why it is relevant | Text | No | — |

---

## Tables

### Seen Mentions
- **Key field:** `mention_key` (`hn:<id>` or `reddit:<id>`)
- **What it holds:** One row per evaluated Reddit or HackerNews post or comment so scouts skip already-seen items and `Reply Drafter` tracks outcomes. Fields: `mention_key`, `platform`, `item_type`, `url`, `title`, `author`, `status` (`queued`, `approved_posted`, `rejected`, or `skipped`), `found_at`, `summary`.
- **Initial state:** Starts empty in each new project.

---

## Files

- `project/hn_client.py` — Standalone Python CLI for querying the public HackerNews Algolia API (`search` and `item` commands) and excluding hiring threads. Ready to use as-is.
- `project/reply_guide.md` — Customizable reply voice, positioning, and community etiquette guide read by `Reply Drafter`.

---

## Connections & Secrets

### Connections
| Name | Used for |
| --- | --- |
| `apify` | Searching Reddit posts and comments (`Reddit Scout`) and fetching full Reddit thread context (`Reply Drafter`). |

### Secrets
None required. The HackerNews Algolia API is public and requires no API key.
