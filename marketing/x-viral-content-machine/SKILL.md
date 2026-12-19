---
name: x-viral-content-machine
description: "Find viral X (Twitter) posts in a niche, decode why they worked, and draft voice-matched posts and threads backed by weekly performance analytics (via a paid X reader or a Grok bot webhook). Use when the user wants to grow on X, research viral posts or hooks, write tweets or threads in their voice, or analyze X content performance."
metadata:
  division: marketing
  author: "Leo Anthias"
  version: 1
  tags: [growth, analytics, research, reporting]
---

# X Viral Content Machine

[![Run on Pump Up](https://raw.githubusercontent.com/pumpupai/agentic-company-skills/main/assets/run-on-pump-up.svg)](https://app.pumpup.com/projects/new?idea=Install%20this%20skill%3A%20https%3A%2F%2Fgithub.com%2Fpumpupai%2Fagentic-company-skills%2Ftree%2Fmain%2Fmarketing%2Fx-viral-content-machine)

> Find viral X posts in your niche, decode why they worked, and draft voice-matched posts and threads backed by weekly performance analytics (via a paid X reader or a Grok bot webhook). Built for founders, creators, and growth teams, with skills adapted from disit-tech/viral-scout, gitstq/trend-pulse, ScrapeAtlas/social-media-agent-skills, theopopov/x-viral-tracker, Trierner/social-content-analysis-skill, maxxyart/viral-tiktok-skills, shixinzhang/tiktok-viral-hooks, Hemanth-hexo/instagram-reel-mcp, social-media-skills/instagram-reel-to-script, dawoodabdullah010/insta-reel-research, udaysrinu/viral-video-analyzer, aaaronmiller/create-viral-content, kgarbacinski/AutoViralAI, and insightsocial/n8n-viral-content-radar.

> **Supporting files:** scripts are in `scripts/` and writing guides are in `references/`. `scripts/weekly_report.py` needs the `pumpup` package, which is only available inside Pump Up; elsewhere, write the weekly report as markdown instead.

An end-to-end X (Twitter) content engine for founders, creators, and growth teams. It scans your niche for outlier posts every weekday, decodes why they performed well and what audiences are asking in the replies, builds a reusable hook library, drafts original posts and threads in your account's voice, and runs a weekly audit of your own posts to sharpen your strategy over time.

The CLI supports **Blipbird**, or you can swap in a **Grok bot over a webhook** to fetch X posts, replies, and account history (see [X Data Source Options](#x-data-source-options)).

Its viral discovery, decoding, writing, AI-tell removal, and refinement skills are adapted from 14 open-source GitHub repositories (see [Credits & Attribution](#credits--attribution) below).

## Shared Instructions

- All drafts and reports stay in Pump Up. Never post to X or modify any external system.
- Verify every source. Every viral post, reply quote, and hook template must link back to its real X URL.
- Never invent personal experiences, metrics, or results for the target X account. If a draft needs a personal proof point that is not in past posts or the run input, mark a short placeholder like `[your number]`.
- Use `uv run scripts/x_client.py` for all X reads (using Blipbird via `BLIPBIRD_API_KEY`, or pointing at your Grok bot webhook if you configure that alternative).

### X Data Source Options

Choose one of two ways to read X data when setting up your app:

1. **Option A — Blipbird (paid, opt in):**
   - Set `BLIPBIRD_API_KEY` for the CLI process. This takes precedence over
     `TWITTERAPI_IO_API_KEY`, which stays bound to the retired TwitterAPI.io host.
     Search, inspection, replies and account history are billed by returned
     results, including pages read before local filters are applied.
   - `scripts/x_client.py` calls Blipbird directly for `scan`, `inspect`, and `user-posts`.
2. **Option B — Grok bot over webhook (alternative):**
   - If you prefer not to use the CLI, point your app at a Grok-powered bot exposed over an HTTPS webhook (for example, a webhook that queries X via Grok and returns structured JSON).
   - Add your webhook URL to app metadata as `grok_webhook_url` (or `env.GROK_WEBHOOK_URL`) and store its auth token as a secret named `GROK_WEBHOOK_KEY`.
   - Update `scripts/x_client.py` (or replace its HTTP calls) so `scan`, `inspect`, and `user-posts` send a `POST` request to `GROK_WEBHOOK_URL` with header `Authorization: Bearer <GROK_WEBHOOK_KEY>` and a JSON body describing the action:
     - `{"action": "scan", "queries": [...], "hours": 36, "top": 20}` -> returns candidate posts with `tweet_id`, `url`, `author_handle`, `author_followers`, `posted_at`, `text`, and engagement metrics (`views`, `likes`, `reposts`, `replies`, `quotes`, `bookmarks`).
     - `{"action": "inspect", "tweet": "<url_or_id>", "max_replies": 40}` -> returns the root `post`, `thread_parts`, and `audience_replies` with real X URLs.
     - `{"action": "user_posts", "handle": "<x_handle>", "min_age_hours": 24}` -> returns recent original posts and metrics so **Performance Analyst** and **Content Writer** can compute baselines and learn the account's voice.
   - Keep the rest of the agents, tables, form, and scoring logic unchanged—they only depend on the JSON output of `scripts/x_client.py`.

### App Metadata Keys

Configure these keys in the app's metadata when setting up your own copy:

| Key | Type | Description |
|---|---|---|
| `x_handle` | string | Your target X handle without `@` (used for voice matching and weekly audits). |
| `niche_topics` | array of strings | Core topics your account covers (for example, 2 to 5 niche themes). |
| `search_queries` | array of strings | X advanced search queries for your niche (for example, `"(\"topic A\" OR \"topic B\") min_faves:50 -filter:replies lang:en"`). |
| `suppress_terms` | array of strings | Hype or engagement-bait phrases to penalize in scoring (default: `["giveaway", "airdrop", "crypto", "dm me", "comment below", "retweet to win", "follow and rt", "free pdf"]`). |
| `top_candidates_count` | number | Maximum outlier posts to decode per daily run (default: `5`). |
| `grok_webhook_url` | string (optional) | HTTPS endpoint of your Grok bot webhook if using Option B instead of the CLI. |
| `env.X_HANDLE` | string | Same value as `x_handle`, passed as an environment variable to `scripts/x_client.py`. |
| `env.X_NORMALIZATION_CAP` | number | Cap on normalized scoring signals in `scripts/x_client.py` (default: `5`). |
| `env.X_SUPPRESS_PENALTY` | number | Score multiplier applied to posts matching `suppress_terms` (default: `0.5`). |
| `env.X_AGE_HALF_LIFE_HOURS` | number | Recency decay half-life in hours for outlier scoring (default: `36`). |
| `env.GROK_WEBHOOK_URL` | string (optional) | Same as `grok_webhook_url`, if passing the webhook URL via environment variable. |

### Shared Scratch Pad Keys

- `strategy_playbook`: JSON summary of which hooks, formats, and topics outperform the account's baseline. Updated weekly by **Performance Analyst** and read by **Content Writer**.
- `voice_profile`: Short summary of the account's tone, sentence rhythm, and vocabulary learned from recent posts. Updated by **Performance Analyst** (or bootstrapped by **Content Writer**) and read by **Content Writer**.

### Shared Files

- `scripts/x_client.py`: CLI script for X viral discovery (`scan`), tweet and reply inspection (`inspect`), and account post history (`user-posts`) via the configured X reader (or adaptable to a Grok bot webhook).
- `scripts/weekly_report.py`: Builds the visual weekly performance report using `pumpup.report`.
- `references/skill_decode_and_comments.md`: Outlier scoring, post decoding, and reply mining framework.
- `references/skill_create_viral_content.md`: Eight-step viral writing workflow, hook patterns, and X thread templates.
- `references/skill_ai_tells.md`: AI-tell detection and humanization checklist.
- `references/skill_refinement_protocol.md`: Five-pass adversarial refinement protocol (Skeptic, Expert, Scroller, Competitor, Editor).
- `references/voice_guide_example.md`: Example voice guide. Copy it to `references/voice_guide.md` and rewrite it for your account.

---

## Agents

### 1. Viral Content Director

- **Starts:** On a weekday schedule or manually (optional inputs: `hours` lookback window, `custom_topic` to override `search_queries`).
- **Schedule:** `0 9 * * 1-5` UTC (weekdays at 09:00 UTC) — runs the daily X viral scan, decodes the top outlier posts, and delivers fresh drafts.
- **Approvals:** None.
- **Hard rules:** Never re-surface a post already recorded in `Seen Posts`. Select at most `top_candidates_count` posts per run to decode. Always notify members with `notifyMembers` once drafts are ready.

**Steps:**

1. **Scan X for viral outliers** (`READY`, owner: Agent)
   - Exits: `Filter duplicates and cluster topics`, `No new outliers`, `Failed`.
   - Choose the lookback window (`hours` if provided; otherwise 72 hours on Monday and 36 hours Tuesday through Friday). Build queries from `custom_topic` or `search_queries` in app metadata. Run `uv run scripts/x_client.py scan --queries-json '<queries>' --suppress-json '<suppress_terms>' --hours <hours> --top 20`. Retry once on error; fail if it still errors. Take `No new outliers` if zero candidates return.
2. **Filter duplicates and cluster topics** (`IN_PROGRESS`, owner: Agent)
   - Exits: `Decode top posts`, `No new outliers`.
   - Drop any `tweet_id` already in `Seen Posts`. Group remaining posts into semantic topic clusters so the same story is not picked twice. Select up to `top_candidates_count` highest-scoring posts across distinct clusters and upsert them into `Seen Posts`. Take `No new outliers` if none remain.
3. **Decode top posts** (`IN_PROGRESS`, owner: Agent)
   - Exits: `Generate original drafts`, `Failed`.
   - Start one **Post Decoder** run per selected outlier in parallel via `startRuns` (passing `tweet_url`, `topic_cluster`, and `reach_ratio`) and wait for all to finish. Fail only if every child run fails.
4. **Generate original drafts** (`IN_PROGRESS`, owner: Agent)
   - Exits: `Notify team with daily brief`, `Failed`.
   - Start one **Content Writer** run via `startRuns` (passing `decoded_briefs`, `format: "Both"`, and `topic` from top clusters) and wait for it to finish. Fail if **Content Writer** fails.
5. **Notify team with daily brief** (`IN_PROGRESS`, owner: Agent)
   - Exits: `Daily brief delivered`.
   - Publish a daily brief combining top outlier posts, mined audience questions, and final drafts from **Content Writer**. Notify the team via `notifyMembers`.
6. **No new outliers** (`COMPLETE`, owner: Agent) — Scan finished cleanly with no new viral outliers above threshold.
7. **Daily brief delivered** (`COMPLETE`, owner: Agent) — Daily scan, decoding, drafting, and team notification complete.
8. **Failed** (`FAILED`, owner: Agent) — Cycle failed due to an X API or webhook error or child agent failure; record the cause.

---

### 2. Post Decoder

- **Starts:** Triggered in parallel by **Viral Content Director** or manually (inputs: required `tweet_url`, optional `topic_cluster` and `reach_ratio`).
- **Schedule:** None.
- **Approvals:** None.
- **Hard rules:** Follow `references/skill_decode_and_comments.md`. Every quote and hook must link to its real X URL. State explicitly if replies are empty or unavailable.

**Steps:**

1. **Fetch post and replies** (`READY`, owner: Agent)
   - Exits: `Decode post and mine replies`, `Failed`.
   - Run `uv run scripts/x_client.py inspect --tweet "<tweet_url>" --max-replies 40`. Retry once on error; take `Failed` if it still fails.
2. **Decode post and mine replies** (`IN_PROGRESS`, owner: Agent)
   - Exits: `Save hooks and publish brief`, `Failed`.
   - Follow `references/skill_decode_and_comments.md` to decode the core claim, exact hook line, hook pattern type, format, audience, proof, persuasive mechanics, and weak spots. Mine `audience_replies` for verbatim questions, objections, pains, and content opportunities with real X URLs.
3. **Save hooks and publish brief** (`IN_PROGRESS`, owner: Agent)
   - Exits: `Decoded`.
   - Extract 1 to 2 topic-agnostic hook templates and upsert them into `Hook Library` (key `<tweet_id>_1`, `<tweet_id>_2`). Publish the complete decode brief in the run output.
4. **Decoded** (`COMPLETE`, owner: Agent) — Viral post decoded, replies mined, and hooks saved.
5. **Failed** (`FAILED`, owner: Agent) — Post could not be fetched or decoded; record the reason.

---

### 3. Content Writer

- **Starts:** Triggered by **Viral Content Director**, the **Draft X Post** form, or manually (inputs: optional `topic`, `source_url`, `format` defaulting to `Both`, `angle_or_stake`, `decoded_briefs`).
- **Schedule:** None.
- **Approvals:** None.
- **Hard rules:** Follow `references/skill_create_viral_content.md`, `references/skill_ai_tells.md`, and `references/skill_refinement_protocol.md`. Keep every single post and every thread post under 280 characters with no `1/` numbering. Place link suggestions in a separate follow-up reply, never in the main post. Never fabricate personal metrics; use `[your metric]` placeholders.

**Steps:**

1. **Load voice and playbook** (`READY`, owner: Agent)
   - Exits: `Draft hooks and posts`, `Failed`.
   - Read `voice_profile` and `strategy_playbook` from the app scratch pad. If `references/voice_guide.md` exists, follow it over the tone of any template; never apply `voice_guide_example.md` directly. If `voice_profile` is empty, run `uv run scripts/x_client.py user-posts --handle "<x_handle>" --max-pages 1` to study recent posts and save a short summary to `voice_profile`. If `source_url` is provided without `decoded_briefs`, inspect it with `uv run scripts/x_client.py inspect --tweet "<source_url>" --max-replies 20`. Query up to 15 recent rows from `Hook Library`. Take `Failed` if none of `topic`, `source_url`, or `decoded_briefs` were provided.
2. **Draft hooks and posts** (`IN_PROGRESS`, owner: Agent)
   - Exits: `Strip AI tells and refine`, `Failed`.
   - Follow `references/skill_create_viral_content.md`. Prioritize hook types and formats outperforming in `strategy_playbook`. Pin audience, goal, and stance; draft 5 hooks and pick the strongest; write the body and declarative closer (3 single posts and 1 thread when `format` is `Both`, or the requested format).
3. **Strip AI tells and refine** (`IN_PROGRESS`, owner: Agent)
   - Exits: `Drafts ready`.
   - Follow `references/skill_ai_tells.md` and `references/skill_refinement_protocol.md`. Remove AI tells and run all five passes (Skeptic, Expert, Scroller, Competitor, Editor) until drafts pass the bar test and match the account's voice. Publish final drafts, 2 alternate hooks per draft with winning-hook rationale, and source X URLs.
4. **Drafts ready** (`COMPLETE`, owner: Agent) — Refined drafts are ready in Pump Up for manual posting.
5. **Failed** (`FAILED`, owner: Agent) — Drafting failed due to missing input or an X lookup error; record the reason.

---

### 4. Performance Analyst

- **Starts:** On a weekly schedule or manually (optional input: `handle`, defaulting to `x_handle` in app metadata).
- **Schedule:** `0 9 * * 1` UTC (Mondays at 09:00 UTC) — audits recent X posts, updates `strategy_playbook` and `voice_profile`, and publishes the weekly visual report.
- **Approvals:** None.
- **Hard rules:** Only score posts at least 24 hours old so metrics have settled. Never invent metrics; rely strictly on `scripts/x_client.py user-posts`. Update both `strategy_playbook` and `voice_profile` in the app scratch pad before finishing.

**Steps:**

1. **Fetch account posts and baseline** (`READY`, owner: Agent)
   - Exits: `Tag posts and update playbook`, `No eligible posts`, `Failed`.
   - Run `uv run scripts/x_client.py user-posts --handle "<x_handle>" --max-pages 2 --min-age-hours 24`. Retry once on error; take `Failed` if it still fails. Take `No eligible posts` if `total_posts` is 0.
2. **Tag posts and update playbook** (`IN_PROGRESS`, owner: Agent)
   - Exits: `Build weekly report and notify`, `Failed`.
   - Classify each post by `hook_type` (`prediction_stakes`, `tribal_split`, `before_after`, `inversion`, `death_declaration`, `specific_result`, `curiosity_gap`, `list_drop`, `other`), `format` (`single`, `thread`, `long_form`), and `topic`. Upsert all posts into `My Post Performance` with key `tweet_id`. Identify top and bottom performers by `x_usual` and `bookmark_rate`, update `strategy_playbook`, and refresh `voice_profile` in the app scratch pad.
3. **Build weekly report and notify** (`IN_PROGRESS`, owner: Agent)
   - Exits: `Weekly report delivered`, `Failed`.
   - Write analyzed posts and summary markdown to `weekly_input.json` matching `scripts/weekly_report.py`'s `ReportPayload` schema. Run `uv run scripts/weekly_report.py --input weekly_input.json` and save the output with `saveReport` in area `OUTPUT`. Publish key takeaways and next-week experiments, and notify the team with `notifyMembers`.
4. **No eligible posts** (`COMPLETE`, owner: Agent) — No posts over 24 hours old were found for the handle.
5. **Weekly report delivered** (`COMPLETE`, owner: Agent) — Weekly performance report published and strategy playbook updated.
6. **Failed** (`FAILED`, owner: Agent) — Weekly performance analysis failed; record the error.

---

## Forms

### Draft X Post

- **Starts agent:** Content Writer
- **Description:** Draft voice-matched X posts or threads from a topic or viral post URL.

| id | label | type | required | options |
|---|---|---|---|---|
| topic | Topic or idea | text | yes | — |
| source_url | Inspiration X post URL (optional) | url | no | — |
| format | Format | select | yes | Single post, Thread, Both |
| angle_or_stake | Your take or proof point (optional) | text | no | — |

---

## Tables

New apps created from this template start with empty tables.

- **Seen Posts** (key: `tweet_id`): Tracks viral X posts already surfaced so daily scans skip duplicates. Fields: `tweet_id`, `url`, `author_handle`, `topic_cluster`, `score`, `reach_ratio`, `posted_at`, `seen_at`.
- **Hook Library** (key: `hook_id`): Swipe file of proven X opening lines, hook formulas, formats, and source links extracted from outlier posts. Fields: `hook_id`, `pattern_type`, `template`, `example_line`, `source_url`, `format`, `reach_ratio`, `topic`, `added_at`.
- **My Post Performance** (key: `tweet_id`): Tracks the account's published X posts, engagement metrics, and multiplier versus baseline. Fields: `tweet_id`, `url`, `posted_at`, `text_preview`, `views`, `likes`, `reposts`, `replies`, `bookmarks`, `x_usual`, `engagement_rate`, `bookmark_rate`, `hook_type`, `format`, `topic`.

---

## Connections and Secrets

- **Connections:** None required.
- **Secrets (choose one data source):**
  - `BLIPBIRD_API_KEY` *(optional paid reads)*: API key for Blipbird, used by `scripts/x_client.py` to search X for viral posts, inspect tweets and replies, and pull your account's post performance.
  - `GROK_WEBHOOK_KEY` *(optional alternative)*: Auth token for your Grok bot webhook if you choose Option B instead of the CLI (paired with `grok_webhook_url` / `env.GROK_WEBHOOK_URL` in app metadata).

---

## Credits & Attribution

The skills, outlier-scoring heuristics, decoding frameworks, writing templates, and feedback loops in this template draw from the following 14 open-source GitHub repositories:

### Find viral content
- **[disit-tech/viral-scout](https://github.com/disit-tech/viral-scout)** — finds trending reels, TikToks, and shorts; tracks view growth and spots posts performing far above their creator's average.
- **[gitstq/trend-pulse](https://github.com/gitstq/trend-pulse)** — tracks emerging topics across Reddit, Hacker News, and other sources, then groups related discussions.
- **[ScrapeAtlas/social-media-agent-skills](https://github.com/ScrapeAtlas/social-media-agent-skills)** — finds viral posts, researches competitors, studies comments, and spots content opportunities across multiple platforms.
- **[theopopov/x-viral-tracker](https://github.com/theopopov/x-viral-tracker)** — finds viral X posts in your niche and ranks them by performance.

### Analyze what works
- **[Trierner/social-content-analysis-skill](https://github.com/Trierner/social-content-analysis-skill)** — breaks down posts, threads, and comments to find hooks, formats, and patterns worth testing.
- **[maxxyart/viral-tiktok-skills](https://github.com/maxxyart/viral-tiktok-skills)** — studies account performance, visual hooks, audience comments, and successful content formats.
- **[shixinzhang/tiktok-viral-hooks](https://github.com/shixinzhang/tiktok-viral-hooks)** — collects viral video transcripts and breaks down the hooks and structures behind them.
- **[Hemanth-hexo/instagram-reel-mcp](https://github.com/Hemanth-hexo/instagram-reel-mcp)** — lets AI agents inspect reels and analyze their cuts, transitions, pacing, and transcripts.

### Turn viral posts into your own content
- **[social-media-skills/instagram-reel-to-script](https://github.com/social-media-skills/instagram-reel-to-script)** — extracts scripts, analyzes why a reel worked, and rewrites the format into an original video idea.
- **[dawoodabdullah010/insta-reel-research](https://github.com/dawoodabdullah010/insta-reel-research)** — breaks down reels shot by shot, including hooks, captions, editing, and pacing.
- **[udaysrinu/viral-video-analyzer](https://github.com/udaysrinu/viral-video-analyzer)** — transcribes videos, extracts keyframes, and prepares them for AI-powered analysis.
- **[aaaronmiller/create-viral-content](https://github.com/aaaronmiller/create-viral-content)** — gives AI agents workflows for writing hooks, titles, and platform-specific content, plus AI-tell removal and five-pass refinement.

### Publish and improve
- **[kgarbacinski/AutoViralAI](https://github.com/kgarbacinski/AutoViralAI)** — researches content, generates posts, publishes them, and adjusts its strategy based on engagement.
- **[insightsocial/n8n-viral-content-radar](https://github.com/insightsocial/n8n-viral-content-radar)** — finds popular TikToks and reels in your niche, extracts transcripts, and creates reports on why they work.
