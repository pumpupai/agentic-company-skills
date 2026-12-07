---
name: seo-and-geo-growth-engine
description: "Run SEO and GEO (AI search visibility) for a marketing site hosted in GitHub: weekday site audits, on-demand teardowns, SERP-backed MDX articles and comparison pages, and weekly AI-search gap and backlink outreach, with approval before any pull request or email goes out. Use when the user wants an SEO audit or site teardown, better titles or internal links, SEO blog posts or competitor comparison pages, visibility in AI answers, or backlink outreach."
metadata:
  division: marketing
  author: "Leo Anthias"
  version: 2
  tags: [growth, outreach, reporting, research, seo]
---

# SEO & GEO Growth Engine

[![Run on Pump Up](https://raw.githubusercontent.com/pumpupai/agentic-company-skills/main/assets/run-on-pump-up.svg)](https://app.pumpup.com/projects/new?idea=Install%20this%20skill%3A%20https%3A%2F%2Fgithub.com%2Fpumpupai%2Fagentic-company-skills%2Ftree%2Fmain%2Fmarketing%2Fseo-and-geo-growth-engine)

An end-to-end SEO, GEO (AI search visibility), content, and link-outreach workspace for marketing and growth teams whose website lives in a GitHub repository. It audits live pages and recent commits every weekday, runs on-demand site teardowns and sprints, drafts proof-backed MDX articles and comparison pages, discovers AI search gaps and backlink opportunities every week, and executes approved code fixes and outreach emails with human-in-the-loop inbox approvals.

## Pick a workflow

| To do this | Follow |
| --- | --- |
| Audit the site and recent commits | [SEO Autopilot](#1-seo-autopilot) |
| Tear down the site or a page, plan a 30-day sprint, or fix titles and internal links | [SEO Teardown Specialist](#2-seo-teardown-specialist) |
| Turn one fix into a pull request | [SEO Fix Executor](#3-seo-fix-executor) |
| Write or refresh a post, comparison page, or landing copy | [SEO Content Writer](#4-seo-content-writer) |
| Find AI search gaps, Reddit threads, directories, and backlink targets | [GEO & Backlink Scout](#5-geo--backlink-scout) |
| Pitch one site for a link or mention | [Outreach Sender](#6-outreach-sender) |

The [shared instructions](#shared-instructions) apply to every workflow.

## Setup & Metadata

Configure these project metadata keys before running the agents:

| Key | Purpose | Example |
| --- | --- | --- |
| `brand_name` | Your product or company name | `Acme` |
| `product_category` | Your product category for GEO, directory, and Reddit searches | `workflow automation platform` |
| `site_url` | Live marketing site URL | `https://example.com` |
| `repo_owner` | GitHub organization or user owning the site repo | `acme-org` |
| `repo_name` | GitHub repository name for the marketing site | `marketing-site` |
| `pages_path` | Repo path to site pages or routes | `site/src/pages` |
| `posts_path` | Repo path to blog posts (MDX/Markdown) | `site/src/content/posts` |
| `layouts_path` | Repo path to shared page layouts | `site/src/layouts` |
| `sitemap_path` | Repo path to the sitemap file or generator | `site/src/pages/sitemap.xml.ts` |

## Shared Instructions

These rules apply across all agents in the project:

### GitHub pull request rule
- Read files and commits from `repo_owner`/`repo_name` to ground every audit and draft in real code.
- Never push directly to `main` (or the default branch) or delete files in GitHub.
- Every approved code or MDX change must open a pull request on a new branch (`seo/<slug-or-task-id>`) after explicit user approval in the inbox.

### Outreach rule (`honest-link-outreach`)
- Never pitch competitor-owned vendor blogs; cover those gaps by publishing pages on `site_url` instead.
- Pitch only independent third-party roundups, integration partners, and customers.
- Target a specific ranking `/blog`, `/guides`, or `/docs` URL.
- State the **ask first** (naming the exact URL and section) and the **reward second** (partner case study, editorial update fee, or a complimentary paid account/workspace — never a direct A-to-B link swap).
- Never send an email before explicit user approval in the inbox.

### Proof and editorial rules
- Ground every product claim in `repo_owner`/`repo_name`, live `site_url`, or `Proof KB`. Never invent benchmarks, customer quotes, or pricing.
- Structure drafted content with **`[CONSENSUS] + [PROOF]`**: give a direct answer in the first 60 words for search and AI answer engines, then back it with verifiable product proof, concrete examples, or code/workflow details.
- **De-slop every draft**: cut generic AI filler ("in today's fast-paced world", "game-changer", "delve into", "seamless"). Use concrete nouns, active voice, and scannable headings and tables.
- **Title rule**: keep `<title>` tags between 45 and 60 characters with the primary intent term near the front and a clear differentiator.

### Publishing reports
- Write a JSON payload file in the working directory and run `uv run scripts/build_seo_report.py <payload.json>`.
- Read `report_path` from stdout JSON and save it as a report in area `OUTPUT`.

---

## Agents

### 1. SEO Autopilot

Runs a daily weekday SEO audit of `site_url` and `repo_owner`/`repo_name`.

- **Starts**: Scheduled weekdays at `09:00 UTC` (`0 9 * * 1-5`), or manually with optional `focus` (text: specific page path or check to emphasize).
- **Output**: Updated rows in `SEO Backlog` and `Proof KB`; started `SEO Fix Executor` runs for top `P0`/`P1` fixes; a published daily report (`area: OUTPUT`) summarizing site health, recent commit SEO checks, and top priority fixes.
- **Scratch pad**: `autopilot_last_run_at` — ISO-8601 UTC timestamp of the previous completed audit.
- **Hard rules**:
  - Check the full gap since `autopilot_last_run_at`: read the last 28 hours of commits on Tuesday through Friday, and since Friday 09:00 UTC on Monday (or the last 72 hours if `autopilot_last_run_at` is unset).
  - Reuse existing `task_id` keys in `SEO Backlog` so duplicate tasks are never created.
  - Keep team notifications brief and send them only when at least one new `P0` blocker is found.
- **MCP tools**: GitHub (`github_list_commits`, `github_get_file_contents`).

| Step | Owner | Exits |
| --- | --- | --- |
| 1. Audit site and commits | Agent | Log backlog and proof; Failed |
| 2. Log backlog and proof | Agent | Build daily report; Failed |
| 3. Build daily report | Agent | Published; Failed |
| 4. Published | Agent | — (Complete) |
| 5. Failed | Agent | — (Failed) |

**Step details:**
1. **Audit site and commits**
   - Check `autopilot_last_run_at` in the scratch pad and list recent commits on `repo_owner`/`repo_name` covering the window since the last run.
   - Read key files under `pages_path`, `posts_path`, `layouts_path`, and `sitemap_path`.
   - Fetch `site_url` and `site_url`/sitemap.xml to check `<title>` tags, `<h1>` tags, meta descriptions, canonical tags, broken links, and crawlability.
   - Check existing rows in `SEO Backlog`. If GitHub cannot be read, take the `Failed` exit.
   - *Checklist*: Recent commits checked; Core pages and sitemap audited.
2. **Log backlog and proof**
   - Upsert every new or changed technical, title, on-page, or internal-link issue into `SEO Backlog` with a stable `task_id` (for example `tech-sitemap-missing-blog`), `priority` (`P0`, `P1`, or `P2`), and concrete `recommended_fix` (including ready-to-apply code or frontmatter diffs).
   - If recent commits shipped verifiable product features or metrics, upsert atomic proof cards into `Proof KB`.
   - For each newly logged `P0` or `P1` issue with a concrete `page_path` and `recommended_fix` (up to 5 per run), start `SEO Fix Executor` (start and forget, do not wait) so each fix raises its own inbox approval and GitHub PR.
   - Update `autopilot_last_run_at` in the scratch pad to the current UTC time.
   - *Checklist*: SEO Backlog updated; New product proof logged; SEO Fix Executor started for P0 and P1 fixes.
3. **Build daily report**
   - Write `daily_seo_payload.json` with:
     - Headline metrics: open P0s, open P1s, commits reviewed, pages checked.
     - Executive summary of today's highest-leverage fix with ready-to-merge diffs.
     - Table of open `SEO Backlog` items.
     - Chart of open tasks by category.
   - Run `uv run scripts/build_seo_report.py daily_seo_payload.json` and save the returned `report_path` (`area: OUTPUT`).
   - If any new `P0` issue was found, notify team members with a short summary.
   - If the script fails, fix the JSON once and retry; if it still fails, take the `Failed` exit.
   - *Checklist*: Daily report published; P0 alert sent if needed.

---

### 2. SEO Teardown Specialist

Runs a focused on-demand SEO teardown, 30-day blitz sprint plan, title CTR audit, or internal link audit for `site_url`.

- **Starts**: Via the **Run SEO Teardown** form, or manually with:
  - `mode` (required): `Full Site Roast`, `Single Page Blitz (30-Day Sprint)`, `Title & CTR Audit`, or `Internal Link Audit`.
  - `target_path` (optional): path on `site_url` such as `/`, `/about`, or `/blog/your-post-slug`.
  - `target_keyword` (optional): primary money keyword to benchmark against live SERPs.
- **Output**: Updated priority items in `SEO Backlog`; started `SEO Fix Executor` runs for new `P0`/`P1` fixes; a published teardown report (`area: OUTPUT`) containing revenue-ordered fixes, SERP comparison tables, and exact code or title diffs.
- **Hard rules**:
  - Every fix must tie to revenue impact, crawlability, CTR, or internal equity flow to money pages.
  - For `Title & CTR Audit`, apply the project's 45–60 character title rule to every audited page and show current vs. proposed `<title>` and `<h1>`.
  - For `Internal Link Audit`, map links from high-traffic blog posts in `posts_path` to commercial routes in `pages_path` and flag orphan pages.

| Step | Owner | Exits |
| --- | --- | --- |
| 1. Inspect repo and live SERP | Agent | Run teardown and prioritize; Failed |
| 2. Run teardown and prioritize | Agent | Publish teardown report; Failed |
| 3. Publish teardown report | Agent | Published; Failed |
| 4. Published | Agent | — (Complete) |
| 5. Failed | Agent | — (Failed) |

**Step details:**
1. **Inspect repo and live SERP**
   - Read the relevant site pages in `pages_path`, layouts in `layouts_path`, and posts in `posts_path` from `repo_owner`/`repo_name`, plus `sitemap_path`.
   - If `target_path` is given, also fetch the live page at `site_url` + `target_path`.
   - Search live SERPs for `target_keyword` (or the page's primary commercial term) to inspect Top-5 competitor titles, H1s, structure, and intent.
   - If the repo or target page cannot be found, take the `Failed` exit.
   - *Checklist*: Repo pages and layouts read; Live SERP benchmark gathered.
2. **Run teardown and prioritize**
   - Execute the requested `mode`:
     - **`Full Site Roast`**: diagnose fatal crawl, layout, above-the-fold, AI-visibility, and schema blockers in revenue order.
     - **`Single Page Blitz (30-Day Sprint)`**: build a week-by-week 30-day plan for `target_path` and `target_keyword` covering intent lock-in, proof upgrades, internal links, and authority targets.
     - **`Title & CTR Audit`**: audit `<title>` and `<h1>` tags against live SERP winners and propose exact replacements.
     - **`Internal Link Audit`**: map the repo's link graph, flag orphan pages, and propose upper-40% contextual links from blog posts to money pages.
   - Upsert each concrete action item into `SEO Backlog` with `source_agent` set to `SEO Teardown Specialist`.
   - For each new `P0` or `P1` code or title fix with a concrete `page_path` (up to 5 per run), start `SEO Fix Executor` (start and forget, do not wait) so each fix raises an inbox approval and GitHub PR.
   - *Checklist*: Teardown analysis completed; SEO Backlog updated; SEO Fix Executor started for P0 and P1 fixes.
3. **Publish teardown report**
   - Write `teardown_payload.json` with:
     - Headline metrics: pages audited, P0 blockers, P1 wins, proposed diffs.
     - Executive teardown summary.
     - Table of prioritized fixes or title rewrites.
     - Chart by priority or category.
     - Collapsible sections with exact page/MDX code diffs.
   - Run `uv run scripts/build_seo_report.py teardown_payload.json` and save the returned `report_path` (`area: OUTPUT`).
   - If the script fails, fix the JSON once and retry; if it still fails, take the `Failed` exit.
   - *Checklist*: Teardown report published.

---

### 3. SEO Fix Executor

Takes one `P0` or `P1` item from `SEO Backlog`, asks for approval in the inbox, and opens a GitHub pull request on `repo_owner`/`repo_name`.

- **Starts**: Triggered by `SEO Autopilot` or `SEO Teardown Specialist`, or manually with:
  - `task_id` (required): the `SEO Backlog` key.
  - `page_path` (required): file path or site route to update.
  - `recommended_fix` (required): concrete description or diff of the fix.
  - `priority` (optional): `P0` or `P1`.
- **Output**: An opened GitHub pull request URL on `repo_owner`/`repo_name` (if approved); updated `SEO Backlog` row status (`in_progress` with `pr_url`, or `open` if rejected).
- **Approvals**: Requires explicit user approval in the inbox before creating any branch or pull request.
- **Hard rules**:
  - Never push directly to `main`; always create a branch named `seo/<task_id>` and open a pull request.
  - Never write to GitHub before the user approves the exact changes in the inbox.
  - Read the live file in `repo_owner`/`repo_name` before preparing the change so the diff matches current code.
- **MCP tools**: GitHub (`github_get_file_contents`, `github_create_branch`, `github_create_or_update_file`, `github_create_pull_request`).

| Step | Owner | Exits |
| --- | --- | --- |
| 1. Prepare fix and ask approval | Agent | Open GitHub pull request; Rejected; Failed |
| 2. Open GitHub pull request | Agent | PR opened; Failed |
| 3. PR opened | Agent | — (Complete) |
| 4. Rejected | Agent | — (Complete) |
| 5. Failed | Agent | — (Failed) |

**Step details:**
1. **Prepare fix and ask approval**
   - Read the `SEO Backlog` row for `task_id` and read the target file(s) from `repo_owner`/`repo_name` in GitHub.
   - Prepare the exact updated file content and a clear PR title and description.
   - Open an inbox approval request showing the target file path, branch `seo/<task_id>`, a concise summary of the SEO impact, and the exact proposed diff or changes.
   - If approved (or edited and approved, incorporating the user's edits), take `Open GitHub pull request`. If rejected, leave GitHub untouched and take `Rejected`. If the target file cannot be found, take `Failed`.
   - *Checklist*: Target file read from GitHub; Approval requested in inbox.
2. **Open GitHub pull request**
   - Create branch `seo/<task_id>` from the default branch of `repo_owner`/`repo_name`, commit the approved file change(s) to that branch, and open a pull request targeting the default branch.
   - Verify the pull request URL is returned.
   - Upsert the `SEO Backlog` row for `task_id` with `status: "in_progress"` and `pr_url` set to the PR URL.
   - If any GitHub write fails, take `Failed`.
   - *Checklist*: Branch and commit created; GitHub PR opened and logged.

---

### 4. SEO Content Writer

Drafts or refreshes one ready-to-merge SEO asset for `site_url` using verified facts from `Proof KB` and live SERP gap analysis.

- **Starts**: Via the **Draft SEO Content** form, triggered by `GEO & Backlink Scout` for competitor-owned AI prompt gaps, or manually with:
  - `content_type` (required): `Blog Refresh`, `New Blog Post`, `/vs/ Comparison Page`, `Alternative Page`, or `Landing Copy / Changelog`.
  - `topic_or_competitor` (required): blog slug, topic, or competitor name.
  - `target_keyword` (required): primary search query to rank for.
  - `notes` (optional): extra angle, switching triggers, or proof points to include.
- **Output**: Upserted row in `Content Pipeline` with the complete `mdx_draft` and optional `pr_url`; newly verified product facts saved in `Proof KB`; a published report (`area: OUTPUT`) containing the SERP gap brief, proof receipts used, and full ready-to-merge MDX; an opened GitHub pull request on `repo_owner`/`repo_name` (after user approval in the inbox).
- **Approvals**: Requires explicit user approval in the inbox before opening the GitHub pull request.
- **Hard rules**:
  - Match the exact MDX frontmatter schema used in `posts_path` of `repo_owner`/`repo_name`.
  - For `/vs/ Comparison Page` and `Alternative Page`, research real public switching triggers, honest trade-offs, pricing math, and a clear switch guide; never fabricate competitor weaknesses.
  - Follow the project's `[CONSENSUS] + [PROOF]`, de-slop, and 45–60 character title rules.
- **MCP tools**: GitHub (`github_get_file_contents`, `github_create_branch`, `github_create_or_update_file`, `github_create_pull_request`).

| Step | Owner | Exits |
| --- | --- | --- |
| 1. Research SERP and Proof KB | Agent | Draft and de-slop MDX; Failed |
| 2. Draft and de-slop MDX | Agent | Publish report and ask PR approval; Failed |
| 3. Publish report and ask PR approval | Agent | Open GitHub pull request; Draft saved only; Failed |
| 4. Open GitHub pull request | Agent | Published with PR; Failed |
| 5. Published with PR | Agent | — (Complete) |
| 6. Draft saved only | Agent | — (Complete) |
| 7. Failed | Agent | — (Failed) |

**Step details:**
1. **Research SERP and Proof KB**
   - Read existing rows in `Proof KB` and `Content Pipeline`.
   - Read one existing post in `posts_path` (and the target post if `content_type` is `Blog Refresh`) from `repo_owner`/`repo_name` to match frontmatter and tone.
   - Search live SERPs for `target_keyword` and `topic_or_competitor` to extract Top-5 page structures, missing angles, and (for comparisons) public switching triggers and pricing.
   - If required inputs are missing or research fails completely, take `Failed`.
   - *Checklist*: Existing posts and Proof KB checked; Live SERP gap analyzed.
2. **Draft and de-slop MDX**
   - Draft the complete ready-to-merge MDX or page copy.
   - Open with a direct answer in the first 60 words (`[CONSENSUS] + [PROOF]`), include scannable comparison or summary tables, weave in contextual internal links to existing `site_url` pages, and run a de-slop pass to remove AI filler.
   - Upsert the draft into `Content Pipeline` with status `ready_to_merge` and the `proof_ids` used.
   - If you verified new product facts from the repo, upsert them into `Proof KB`.
   - *Checklist*: De-slopped MDX drafted; Content Pipeline updated.
3. **Publish report and ask PR approval**
   - Write `content_payload.json` with:
     - Headline metrics: word count, title length, proof cards cited, internal links added.
     - Executive brief covering SERP gaps closed.
     - Table of competitor gaps and proof receipts.
     - Full section containing the ready-to-merge MDX draft.
   - Run `uv run scripts/build_seo_report.py content_payload.json` and save the returned `report_path` (`area: OUTPUT`). If the script fails, fix the JSON once and retry; if it still fails, take `Failed`.
   - Open an inbox approval request asking whether to open a GitHub pull request on branch `seo/content-<slug>` with the target file path, title, meta description, and summary of the MDX draft.
   - If approved (or edited and approved, applying the user's edits), take `Open GitHub pull request`. If rejected, take `Draft saved only`.
   - *Checklist*: Content report published; GitHub PR approval requested.
4. **Open GitHub pull request**
   - Create branch `seo/content-<slug>` from the default branch of `repo_owner`/`repo_name`, commit the approved MDX or page file at the target path, and open a pull request.
   - Verify the PR URL is returned and update the `Content Pipeline` row with `pr_url`.
   - If GitHub fails, take `Failed`.
   - *Checklist*: Branch and MDX file committed; GitHub PR opened and logged.

---

### 5. GEO & Backlink Scout

Runs a weekly GEO (AI search visibility) and off-page backlink scan for `site_url`.

- **Starts**: Scheduled Mondays at `09:00 UTC` (`0 9 * * 1`), or manually with optional `focus_topic` (string: specific buyer persona or product category to focus on).
- **Output**: New and updated opportunities in `Outreach & GEO Targets`; started `SEO Content Writer` runs for competitor-owned AI prompt gaps (up to 2 per week); started `Outreach Sender` runs for `P0` and `P1` independent editorial, partner, or customer targets (up to 5 per week); a published weekly report (`area: OUTPUT`) summarizing AI prompt gaps, ranking Reddit threads, directory listings, and outreach pitches.
- **Hard rules**:
  - Read existing rows in `Outreach & GEO Targets` first and skip URLs or prompts already logged.
  - Separate competitor-owned vendor blogs from independent third-party roundups, integration partners, and customers. Never pitch competitor-owned blogs; route those gaps to `SEO Content Writer` to publish a page on `site_url`.
  - Only log unlocked, relevant Reddit threads and real, active directories or editorial publications.
  - Ground every drafted comment or outreach pitch in `Proof KB` and keep it honest and non-spammy.

| Step | Owner | Exits |
| --- | --- | --- |
| 1. Scan GEO and off-page opportunities | Agent | Log targets and start actions; Failed |
| 2. Log targets and start actions | Agent | Publish weekly GEO report; Failed |
| 3. Publish weekly GEO report | Agent | Published; Failed |
| 4. Published | Agent | — (Complete) |
| 5. Failed | Agent | — (Failed) |

**Step details:**
1. **Scan GEO and off-page opportunities**
   - Read existing rows in `Outreach & GEO Targets`, `Proof KB`, and `Content Pipeline`.
   - Use web search to find:
     1. High-intent buyer prompts and "best X" listicles where competitors are cited but `site_url` is absent (`ai_prompt_gap`). Mark each as either `competitor_owned` (vendor blog of a competing product) or `independent_editorial` (third-party publication or comparison site).
     2. Ranking Reddit threads relevant to `product_category` where `brand_name` is a genuine fit (`reddit_thread`).
     3. High-signal SaaS and category directories where `brand_name` is not yet listed (`directory`).
     4. Integration partners, customers, or independent niche blogs with ranking `/blog`, `/guides`, or `/docs` URLs suitable for honest link outreach (`backlink_outreach`).
   - If web search fails completely, take `Failed`.
   - *Checklist*: Existing targets checked; Competitor and independent targets separated.
2. **Log targets and start actions**
   - Score each newly found target (`P0`, `P1`, or `P2`) by buyer intent and ranking visibility.
   - For **competitor-owned `ai_prompt_gap`** targets: never draft a pitch email. Set `recommended_action` to publish a comparison or coverage page on `site_url`, log the row in `Outreach & GEO Targets`, and start `SEO Content Writer` (start and forget, up to 2 per week) for the top `P0` gaps.
   - For **independent editorial, partner, or customer `ai_prompt_gap` and `backlink_outreach`** targets: note the exact target section and relationship (`Partner`, `Customer`, or `Cold Editorial`), log the row in `Outreach & GEO Targets`, and start `Outreach Sender` (start and forget, up to 5 per week) for each `P0` and `P1` target so each gets its own inbox approval and Gmail send.
   - For **`reddit_thread` and `directory`** targets: write honest, non-spammy ready-to-paste `draft_copy` grounded in `Proof KB` and upsert them into `Outreach & GEO Targets` with status `new`.
   - *Checklist*: Targets scored and logged; SEO Content Writer started for competitor gaps; Outreach Sender started for independent targets.
3. **Publish weekly GEO report**
   - Write `geo_weekly_payload.json` with:
     - Headline metrics: new AI prompt gaps, Reddit threads, directories, outreach targets.
     - Executive summary of the top P0 wins this week and which runs were started for inbox approval.
     - Table of all newly logged targets.
     - Chart of targets by channel.
     - Collapsible sections with ready-to-paste Reddit replies and directory blurbs.
   - Run `uv run scripts/build_seo_report.py geo_weekly_payload.json` and save the returned `report_path` (`area: OUTPUT`).
   - Notify team members with a short summary of the top P0 opportunities.
   - If the script fails, fix the JSON once and retry; if it still fails, take `Failed`.
   - *Checklist*: Weekly GEO report published; Team notified of P0 targets.

---

### 6. Outreach Sender

Qualifies one independent editorial, integration partner, or customer outreach target from `Outreach & GEO Targets`, asks for approval in the inbox, and sends the email through Gmail.

- **Starts**: Triggered by `GEO & Backlink Scout`, or manually with:
  - `target_id` (required): the `Outreach & GEO Targets` key.
  - `url` (required): specific ranking blog, guide, or docs URL to pitch.
  - `title` (required): page title.
  - `relationship` (required): `Partner`, `Customer`, or `Cold Editorial`.
  - `target_section` (optional): exact H2 section or list slot where `brand_name` fits.
  - `draft_copy` (optional): initial pitch notes.
- **Output**: Sent Gmail outreach message (if approved); updated `Outreach & GEO Targets` row (`status: "pitched"` or `"skipped"`).
- **Approvals**: Requests the recipient email from the user via elicitation if no verified address is found; requires explicit inbox approval before sending any email.
- **Hard rules**:
  - Never pitch a competitor-owned vendor blog: if the domain sells a competing product in `product_category`, mark the row `skipped` and stop.
  - Follow `honest-link-outreach`: ask first (naming the exact URL and section), reward second (partner case study, editorial update fee, or complimentary paid workspace — never a direct A-to-B link swap), 3 to 6 plain sentences, no flattery, no buzzwords, no em dashes.
  - Never send an email to an unverified guessed address without the user confirming or supplying it.
  - Never send any email before the user approves it in the inbox.

| Step | Owner | Exits |
| --- | --- | --- |
| 1. Find contact and ask approval | Agent | Send outreach email; Skipped; Failed |
| 2. Send outreach email | Agent | Sent; Failed |
| 3. Sent | Agent | — (Complete) |
| 4. Skipped | Agent | — (Complete) |
| 5. Failed | Agent | — (Failed) |

**Step details:**
1. **Find contact and ask approval**
   - Read the `Outreach & GEO Targets` row for `target_id` and `Proof KB`.
   - Check the target domain: if it is a direct competitor's own blog, mark the row `skipped` and take `Skipped`.
   - Fetch the target URL and the site's `/about` or `/team` page to find the real author or content/editorial contact and email address.
   - If no verified email address is found, open an information request asking the user for the recipient email; if the user declines, mark the row `skipped` and take `Skipped`.
   - Draft a 3 to 6 sentence plain-text email (ask first, reward second, grounded in `Proof KB`, matched to `relationship` and contact role) and open an inbox approval request showing the recipient email, contact role, target URL, subject line, and full email body.
   - If approved (or edited and approved, applying the user's edits), take `Send outreach email`. If rejected, mark the row `skipped` and take `Skipped`.
   - *Checklist*: Author or editor contact found; Email pitch approved in inbox.
2. **Send outreach email**
   - Send the approved email via Gmail and verify the send succeeded.
   - Upsert the `Outreach & GEO Targets` row for `target_id` with `status: "pitched"`, `contact_email`, and `updated_at` set to the current UTC timestamp.
   - If Gmail fails to send, take `Failed`.
   - *Checklist*: Gmail outreach sent; Target marked pitched.

---

## Forms

### Run SEO Teardown

Starts **SEO Teardown Specialist** to run an on-demand SEO roast, 30-day blitz sprint, title CTR audit, or internal link audit.

| id | label | type | required | options |
| --- | --- | --- | --- | --- |
| `mode` | Audit mode | select | Yes | `Full Site Roast`, `Single Page Blitz (30-Day Sprint)`, `Title & CTR Audit`, `Internal Link Audit` |
| `target_path` | Target page path | text | No | — |
| `target_keyword` | Target keyword | text | No | — |

### Draft SEO Content

Starts **SEO Content Writer** to draft or refresh a SERP-backed MDX post, `/vs/` comparison page, alternative page, or landing copy.

| id | label | type | required | options |
| --- | --- | --- | --- | --- |
| `content_type` | Content type | select | Yes | `Blog Refresh`, `New Blog Post`, `/vs/ Comparison Page`, `Alternative Page`, `Landing Copy / Changelog` |
| `topic_or_competitor` | Topic or competitor | text | Yes | — |
| `target_keyword` | Target keyword | text | Yes | — |
| `notes` | Extra notes | text | No | — |

---

## Tables

Every new project starts with empty tables.

| Table | Key field | What it holds |
| --- | --- | --- |
| `SEO Backlog` | `task_id` | Prioritized technical, on-page, title, internal-link, schema, roast, and scraper-defense fixes (`task_id`, `category`, `page_path`, `priority`, `impact`, `status`, `recommended_fix`, `source_agent`, `pr_url`, `updated_at`). |
| `Proof KB` | `proof_id` | Atomic first-hand proof cards (benchmarks, product facts, customer receipts, architecture details) used to ground SEO content without fluff (`proof_id`, `topic`, `claim`, `evidence`, `source_url_or_file`, `verified_at`). |
| `Content Pipeline` | `slug` | Planned, drafted, and refreshed SEO pages, blog posts, and `/vs/` comparison routes (`slug`, `content_type`, `target_keyword`, `status`, `title`, `meta_description`, `mdx_draft`, `proof_ids`, `pr_url`, `updated_at`). |
| `Outreach & GEO Targets` | `target_id` | AI search prompt gaps, ranking Reddit threads, directory listings, and backlink outreach targets (`target_id`, `channel`, `title`, `url`, `target_keyword_or_prompt`, `priority`, `status`, `recommended_action`, `draft_copy`, `contact_email`, `updated_at`). |

---

## Connections & Secrets

- **Connections**:
  - `github` — Reads site code and commits, creates `seo/*` branches, commits approved changes, and opens pull requests.
  - `gmail` — Sends approved outreach emails to independent editors, partners, and customers.
- **Secrets**: None required.

## Files

- `scripts/build_seo_report.py` — Builds reports (headline metrics, executive summary, data tables, charts, and collapsible sections) from a JSON payload file. It needs the `pumpup` package, which is only available inside Pump Up; elsewhere, write the same report content as markdown instead.
