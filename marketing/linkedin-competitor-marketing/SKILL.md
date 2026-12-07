---
name: linkedin-competitor-marketing
description: "Run a LinkedIn competitor marketing system for B2B startups: research competitor posts, produce weekly content and lead magnets, qualify engagers, run competitor displacement sweeps, and send human-reviewed warm outbound, with GTM revenue analysis. Use when the user wants a LinkedIn content strategy, to target a competitor's audience, find and qualify people engaging with competitor posts, or run warm LinkedIn outbound."
metadata:
  division: marketing
  author: "Leo Anthias"
  version: 1
  tags: [growth, outreach, research, sales, reporting]
---

# LinkedIn Competitor Marketing

[![Run on Pump Up](https://raw.githubusercontent.com/pumpupai/agentic-company-skills/main/assets/run-on-pump-up.svg)](https://app.pumpup.com/projects/new?idea=Install%20this%20skill%3A%20https%3A%2F%2Fgithub.com%2Fpumpupai%2Fagentic-company-skills%2Ftree%2Fmain%2Fmarketing%2Flinkedin-competitor-marketing)

> End-to-end LinkedIn competitor marketing system for B2B startups: research competitor posts, produce weekly content, qualify engagers, run competitor displacement sweeps, and send human-reviewed warm outbound.

> **Supporting files:** this skill references `outreach_voice.md`, `competitors_seed.json`, not included here. Recreate what you need from the descriptions below.

An end-to-end LinkedIn go-to-market (GTM) and competitor marketing system built for B2B startups. It helps founders and growth teams research competitor outlier posts, audit executive profiles, produce weekly LinkedIn content and lead magnets, qualify post engagers, run competitor displacement sweeps, send human-reviewed warm outbound (HeyReach + Gmail drafts), and track weekly pipeline attribution.

---

## Project Setup & Shared Instructions

### Shared Rules
- **Data storage:** All operational data lives in Pump Up tables (`Company Profile`, `Qualified Leads`, `Content & Lead Magnets`, `Competitors`).
- **Default fallback:** If `Company Profile` has no rows yet, agents fall back to `default_company_name`, `default_company_linkedin_url`, and `default_competitor_urls` from project metadata and upsert a row for `default_company_name`.
- **Competitor setup:** During onboarding (`Set Up Startup LinkedIn GTM`), ask for the startup's competitors right away—or let them know they can skip and add competitors anytime via the `Add Competitor` form (which saves them to the `Competitors` table).
- **Deduplication:** Always check `Qualified Leads` by `linkedin_url` (or `email`) before creating a duplicate or enrolling a lead in outreach.
- **Competitor & ICP guardrails:** Only qualify leads matching your startup's `icp_criteria` (for example: target geography, company size range, and decision-maker titles). Always exclude competitors, agencies, and non-ICP roles.
- **Post attribution:** Never refer to a competitor's post as "our post". Only say "our post" when `post_source_type` is `company_post`; for `competitor_post`, reference the author or topic instead.
- **Human-in-the-loop outreach:**
  - LinkedIn outreach runs through HeyReach using the configured sender and campaign, and **never** enrolls a lead without an editable human review (`requestElicitation`).
  - Email nurture creates **plain-text Gmail drafts** for human review rather than sending emails directly.
- **Voice & messaging:**
  - LinkedIn posts use a direct, operator-style voice grounded in real metrics, customer calls (if Granola is connected), and concrete buyer problems.
  - All LinkedIn notes, follow-ups, opening lines, and Gmail drafts follow your `outreach_voice_notes` and `example_messages` (if provided during setup) alongside `project/outreach_voice.md`. If voice fields are skipped during setup, agents default to `project/outreach_voice.md`.

### Project Metadata Keys
Configure these keys in project metadata before running scheduled agents:

| Key | Description |
| --- | --- |
| `default_company_name` | Your startup or product name used when `Company Profile` is empty |
| `default_company_linkedin_url` | Your startup's LinkedIn company page URL |
| `default_competitor_urls` | JSON list of default competitor or creator LinkedIn URLs |
| `icp_criteria` | Target geography, headcount range, buyer titles, and excluded company types |
| `heyreach_sender_name` | Display name of the LinkedIn sender account in HeyReach |
| `heyreach_sender_id` | Numeric HeyReach LinkedIn sender account ID |
| `heyreach_default_campaign_name` | Default HeyReach campaign name for warm outbound |
| `heyreach_default_campaign_id` | Default HeyReach campaign ID for warm outbound |
| `apify_profile_posts_actor` | Apify actor for LinkedIn profile posts (e.g., `harvestapi/linkedin-profile-posts`) |
| `apify_profile_scraper_actor` | Apify actor for LinkedIn profile scraping (e.g., `harvestapi/linkedin-profile-scraper`) |
| `apify_company_posts_actor` | Apify actor for LinkedIn company posts (e.g., `harvestapi/linkedin-company-posts`) |

### Project Files
- `references/linkedin_formats.md` — Ten LinkedIn post formats with hook formulas and beats, used by `Content & Lead Magnet Producer`.
- `outreach_voice.md` — Default founder-to-founder voice guide for LinkedIn notes, follow-ups, Gmail drafts, and competitor displacement messages. Customized automatically or manually if you provide voice notes and example messages during setup.
- `competitors_seed.json` — Example seed list of tracked competitors (name, LinkedIn URL, category, payoff, contrast, offer, status) synced into the `Competitors` table.

---

## Tables
All tables start empty in a new project.

### `Company Profile`
- **Key field:** `company_name`
- **Purpose:** Holds your startup's ICP details, founder/executive LinkedIn URLs, competitor URLs, active post URLs, HeyReach campaign ID, optional outreach voice & example messages, competitor outlier research, profile audit, and performance logs.
- **Fields:** `company_name`, `company_domain`, `executive_linkedin_url`, `icp_description`, `competitor_urls`, `active_post_urls`, `target_heyreach_campaign_id`, `outreach_voice_notes`, `example_messages`, `outlier_summary`, `profile_audit`, `performance_log`

### `Qualified Leads`
- **Key field:** `linkedin_url`
- **Purpose:** One row per qualified LinkedIn engager or warm outbound lead, used for deduplication and pipeline tracking across `belt_stage` (`Staged`, `Queued`, `Sent`, `Replied`, `Rejected`, `Skipped`).
- **Fields:** `linkedin_url`, `company_name`, `name`, `company`, `domain`, `email`, `job_title`, `headcount`, `person_blurb`, `company_blurb`, `post_url`, `post_author`, `post_source_type`, `comment_text`, `opening_line`, `linkedin_note`, `linkedin_followup`, `gmail_draft_url`, `belt_stage`, `updated_at`

### `Content & Lead Magnets`
- **Key field:** `slug`
- **Purpose:** Drafted LinkedIn posts, lead magnets with visual briefs, and repurposed assets.
- **Fields:** `slug`, `company_name`, `week_of`, `asset_type` (`Post`, `Lead Magnet`, `Repurposed`), `category` (`Distribution`, `Authority`, `Lead Magnet`, `Conversion`), `executive_account`, `title`, `body`, `visual_spec`, `dm_copy`

### `Competitors`
- **Key field:** `competitor_name`
- **Purpose:** Tracked competitors for LinkedIn displacement outreach, populated via the `Add Competitor` form or seeded from `project/competitors_seed.json`.
- **Fields:** `competitor_name`, `linkedin_url`, `category`, `needs_payoff`, `problem_with_competitor`, `offer`, `status` (`Active`, `Paused`)

---

## Forms

### 1. Set Up Startup LinkedIn GTM
- **Starts agent:** `Market & Profile Strategist`
- **Description:** Set up your startup's LinkedIn GTM profile to run competitor outlier research and executive profile audits. Add your competitors here (or skip and add them anytime via the Add Competitor form), and optionally share your outreach voice and example messages.

| id | label | type | required | options |
| --- | --- | --- | --- | --- |
| `company_name` | Your startup or product name | text | Yes | - |
| `executive_linkedin_url` | Founder or executive LinkedIn profile URL | url | Yes | - |
| `company_domain` | Company website domain | text | No | - |
| `icp_description` | Target ICP (titles, company size, industry, buying triggers) | textarea | Yes | - |
| `competitor_urls` | Competitor LinkedIn URLs (one per line — optional; you can also add competitors anytime via the Add Competitor form) | textarea | No | - |
| `target_heyreach_campaign_id` | HeyReach campaign ID for warm outbound | integer | No | - |
| `outreach_voice_notes` | Outreach voice, tone, and style notes (optional — you can skip to use the default guide) | textarea | No | - |
| `example_messages` | Example LinkedIn DMs or emails you have sent before (optional — you can skip) | textarea | No | - |

### 2. Add Competitor
- **Starts agent:** `Competitor Displacement Scout`
- **Description:** Add a competitor to the `Competitors` table for LinkedIn displacement sweeps, with optional immediate sweep.

| id | label | type | required | options |
| --- | --- | --- | --- | --- |
| `competitor_name` | Competitor name | text | Yes | - |
| `linkedin_url` | Competitor LinkedIn company URL | url | Yes | - |
| `category` | Competitor category | text | No | - |
| `needs_payoff` | How your product upgrades their workflow | textarea | No | - |
| `problem_with_competitor` | Key limitation or pain point with this competitor | textarea | No | - |
| `offer` | Switching offer (e.g., free credits + quick setup audit) | text | No | - |
| `run_sweep_now` | Run a displacement sweep for this competitor right away? | select | No | `Yes`, `No` (default `No`) |

### 3. Run Competitor Displacement Sweep
- **Starts agent:** `Competitor Displacement Scout`
- **Description:** Run a LinkedIn displacement sweep across all saved competitors or a specific subset.

| id | label | type | required | options |
| --- | --- | --- | --- | --- |
| `competitor_names` | Competitor names (optional) | text | No | Comma-separated names; blank sweeps all Active rows |
| `max_posts_per_competitor` | Max posts per competitor | integer | No | Min 1, Max 10 (default 3) |
| `max_comments_per_post` | Max comments per post | integer | No | Min 10, Max 200 (default 100) |
| `max_reactions_per_post` | Max reactions per post | integer | No | Min 10, Max 200 (default 100) |

---

## Agents

### 1. Market & Profile Strategist
Researches your startup's market, top-performing competitor posts, and founder/executive LinkedIn profiles, then saves ICP strategy, optional outreach voice preferences, and exact profile optimization copy in `Company Profile`. Never edits a live LinkedIn profile directly.

- **Starts via:** Form (`Set Up Startup LinkedIn GTM`), manual run, or schedule.
- **Schedule:** Mondays at 08:00 UTC (`0 8 * * 1`).
- **Inputs:** `company_name`, `executive_linkedin_url`, `company_domain`, `icp_description`, `competitor_urls` (optional — can also be added later via `Add Competitor`), `target_heyreach_campaign_id`, `outreach_voice_notes` (optional — can be skipped), `example_messages` (optional — can be skipped). All fields are optional on scheduled runs; reads `Company Profile` and `Competitors`.
- **Outputs:** `companies_processed`, `outlier_posts_count`, `profile_audit_summary`.
- **Steps:**
  1. **Scrape competitors and profiles** (`AGENT`, exits: Step 2 or Step 5) — Load setup from input, `Company Profile`, `Competitors`, or metadata defaults. If `competitor_urls` were provided, also upsert any new competitor URLs into `Competitors`. Scrape competitor posts via Apify (`apify_profile_posts_actor`, `apify_company_posts_actor`) and executive profiles (`apify_profile_scraper_actor`). Retry once with a smaller batch if empty; otherwise take the failed exit.
  2. **Analyze outliers and strategy** (`AGENT`, exits: Step 3 or Step 5) — Extract core theses, formats, and buying triggers from top posts without copying hooks verbatim. Map buyer personas and audit each executive profile across six conversion areas (headline, banner/CTA, featured section, social proof, about section, booking links).
  3. **Save strategy updates** (`AGENT`, exits: Step 4 or Step 5) — Upsert the row in `Company Profile` with `outlier_summary`, `profile_audit`, and (if provided) `outreach_voice_notes` and `example_messages`, then read it back to verify. If `outreach_voice_notes` or `example_messages` were supplied during setup, distill them into `project/outreach_voice.md` so downstream outreach matches the founder's real style; if skipped, keep the default `project/outreach_voice.md`.
  4. **Strategy ready** (`COMPLETE`) — Research and profile edits saved.
  5. **Research failed** (`FAILED`) — Scraping or save failed after retry.

### 2. Content & Lead Magnet Producer
Turns your strategy from `Company Profile`—and optionally your recent Granola call transcripts—into a weekly batch of LinkedIn posts, lead magnets with visual briefs, and repurposed assets in `Content & Lead Magnets`. Never publishes directly to LinkedIn.

- **Starts via:** Manual run or schedule.
- **Schedule:** Tuesdays at 08:00 UTC (`0 8 * * 2`).
- **Inputs:** `company_name` (optional), `focus_topic` (optional), `executive_account` (optional).
- **Outputs:** `posts_drafted`, `lead_magnets_drafted`, `repurposed_assets`.
- **Steps:**
  1. **Gather internal knowledge** (`AGENT`, exit: Step 2) — Read `Company Profile` (including competitor outliers, performance logs, and any saved `outreach_voice_notes` and `example_messages`). If Granola is connected, also pull recent sales calls, customer interviews, and founder meetings/transcripts to turn real conversations and objections into content; if Granola is not connected, proceed cleanly with `Company Profile` data.
  2. **Draft posts and lead magnets** (`AGENT`, exit: Step 3) — Draft 8–10 LinkedIn posts per executive across `Distribution`, `Authority`, `Lead Magnet`, and `Conversion`, picking a format for each from `references/linkedin_formats.md`; draft 2 lead magnets with visual layout specs and comment-trigger DM/opt-in copy; repurpose top winners into a newsletter edition, short YouTube script, and sales enablement snippet.
  3. **Save to Content & Lead Magnets** (`AGENT`, exit: Step 4) — Upsert all assets into `Content & Lead Magnets` keyed by unique `slug` and notify team members.
  4. **Content ready** (`COMPLETE`) — Weekly drafts saved and team notified.

### 3. Engagement Qualifier
Monitors LinkedIn engagement on your startup's posts, competitor pages, and fresh relevant posts, qualifies commenters and reactors against your ICP via GetProspect, alerts Slack, and launches `Warm Outbound Specialist` runs.

- **Starts via:** Manual run, webhook (optional `lead` object), or schedule.
- **Schedule:** Daily at 09:00 UTC (`0 9 * * *`).
- **Inputs:** `company_name` (optional), `post_urls` (optional), `max_comments` (optional, default 30).
- **Outputs:** `engagers_reviewed`, `qualified_leads_count`, `outbound_runs_started`.
- **Steps:**
  1. **Collect post engagement** (`AGENT`, exit: Step 2) — Load webhook lead directly if provided; otherwise combine `Company Profile` and `Competitors` URLs (or metadata defaults) with a fresh web search for high-engagement LinkedIn posts in your domain, and scrape comments (`maxComments: 30`) and reactions (`maxReactions: 20`) via Apify.
  2. **Qualify against ICP** (`AGENT`, exit: Step 3) — Enrich engagers and their companies in batches via GetProspect, filter out competitors, agencies, and non-ICP roles/regions/sizes, and deduplicate against `Qualified Leads`.
  3. **Alert Slack and launch outbound** (`AGENT`, exit: Step 4) — Post a Slack alert for each qualified buyer and start a `Warm Outbound Specialist` run (start-and-forget) passing full post attribution (`post_url`, `post_author`, `post_source_type`, `post_topic`, `comment_text`, `lead_magnet_requested`).
  4. **Engagement processed** (`COMPLETE`) — Qualified buyers alerted and outbound launched.

### 4. Competitor Displacement Scout
Adds competitors from the `Add Competitor` form or sweeps tracked competitors in `Competitors` via Apify, enriches and qualifies ICP buyers via GetProspect in batches of 10, drafts a 2–3 bullet personalized setup audit for each buyer, and launches `Warm Outbound Specialist` runs with `engagement_type = competitor_displacement`.

- **Starts via:** Form (`Add Competitor` or `Run Competitor Displacement Sweep`), manual run, or schedule.
- **Schedule:** Monday–Friday at 09:00 and 17:00 UTC (`0 9,17 * * 1-5`).
- **Inputs:** Either new competitor details (`competitor_name`, `linkedin_url`, `category`, `needs_payoff`, `problem_with_competitor`, `offer`, `run_sweep_now`), or sweep parameters (`competitor_names`, `max_posts_per_competitor` default 3, `max_comments_per_post` default 100, `max_reactions_per_post` default 100, `target_heyreach_campaign_id`).
- **Outputs:** `competitors_swept`, `engagers_reviewed`, `qualified_leads_count`, `outbound_runs_started`.
- **Steps:**
  1. **Sync competitors and scrape audience** (`AGENT`, exits: Step 2 or Step 4) — If started from `Add Competitor`, upsert the new competitor into `Competitors` as `Active`; if `run_sweep_now` is `No`, exit cleanly to Step 4. Otherwise sync any missing rows from `project/competitors_seed.json` into `Competitors` without overwriting user edits, and scrape recent posts, comments, and reactions for all target `Active` competitors via Apify (`apify_company_posts_actor`).
  2. **Enrich and qualify ICP leads** (`AGENT`, exit: Step 3) — Pre-filter obvious non-ICP profiles, deduplicate against `Qualified Leads`, and enrich all remaining candidates in batches of 10 via GetProspect (`getprospect_enrich_people` and `getprospect_enrich_companies`) until every candidate is checked. Exclude competitors, agencies, and non-ICP companies.
  3. **Draft audits and launch outbound** (`AGENT`, exit: Step 4) — Write a 2–3 bullet `personalized_audit` for each qualified buyer describing how they likely use the competitor and how your product improves it. Start `Warm Outbound Specialist` runs with `engagement_type = competitor_displacement` and the competitor's messaging fields, then notify team members.
  4. **Displacement sweep complete** (`COMPLETE`) — Competitor saved or audiences swept and outbound launched.

### 5. Warm Outbound Specialist
Researches a single qualified lead, stages them in `Qualified Leads`, creates a plain-text Gmail nurture draft if email is available, opens an editable human review request, and enrolls approved leads in HeyReach.

- **Starts via:** Triggered by `Engagement Qualifier` or `Competitor Displacement Scout`, or manual run.
- **Schedule:** None (event-driven).
- **Inputs:** `company_name`, `lead_name`, `linkedin_url`, `post_url` (required), plus optional `email`, `company`, `domain`, `job_title`, `headcount`, `post_author`, `post_source_type`, `post_topic`, `engagement_type`, `comment_text`, `lead_magnet_requested`, `competitor_name`, `needs_payoff`, `problem_with_competitor`, `competitor_offer`, `personalized_audit`, `target_heyreach_campaign_id`.
- **Outputs:** `lead_key`, `gmail_draft_url`, `heyreach_status` (`Enrolled`, `Rejected`, or `Skipped`).
- **Steps:**
  1. **Research and stage lead** (`AGENT`, exits: Step 2 or Step 4) — Verify person and company via GetProspect, Apify, or web search. If non-ICP or a competitor/agency, upsert `Qualified Leads` with `belt_stage = Skipped` and exit to Step 4. Otherwise read `project/outreach_voice.md` (and any `outreach_voice_notes` / `example_messages` on `Company Profile`), draft `person_blurb`, `company_blurb`, `opening_line`, `linkedin_note`, and `linkedin_followup`, and upsert `Qualified Leads` with `belt_stage = Staged`.
  2. **Prepare outreach and request approval** (`AGENT`, gate: editable `requestElicitation`, exits: Step 3 or Step 4) — If `email` exists, create a plain-text Gmail draft and save `gmail_draft_url`. Open an editable information request containing the 2–3 sentence buyer blurb, post source, comment, audit, Gmail draft URL, target HeyReach campaign, and three fields: `linkedin_note` (textarea, prefilled), `linkedin_followup` (textarea, prefilled), and `action` (select: `Enroll in HeyReach`, `Skip`). If declined or `Skip`, update `belt_stage = Rejected` and exit to Step 4; otherwise proceed to Step 3 with the user's edited copy verbatim.
  3. **Enroll in HeyReach** (`AGENT`, exit: Step 4) — Add the lead to the HeyReach campaign (`heyreach_add_leads_to_campaign_v2`) using `heyreach_sender_id` and the approved `linkedin_note` and `linkedin_followup` custom fields. Update `Qualified Leads` to `belt_stage = Queued`.
  4. **Outbound staged or enrolled** (`COMPLETE`) — Lead enrolled, rejected, or cleanly skipped.

### 6. Revenue & GTM Analyst
Gathers weekly LinkedIn post metrics, HeyReach outreach stats, and `Qualified Leads` pipeline counts, appends dated reports to `Company Profile.performance_log`, and notifies the team.

- **Starts via:** Manual run or schedule.
- **Schedule:** Fridays at 16:00 UTC (`0 16 * * 5`).
- **Inputs:** `company_name` (optional), `period` (`weekly` default or `monthly`).
- **Outputs:** `top_posts`, `lead_magnet_conversion`, `pipeline_summary`, `strategy_updates`.
- **Steps:**
  1. **Pull performance metrics** (`AGENT`, exit: Step 2) — Load `Company Profile`, scrape recent post engagement via Apify, pull HeyReach campaign stats, and count `Qualified Leads` by `belt_stage`.
  2. **Synthesize weekly and monthly insights** (`AGENT`, exit: Step 3) — Rank winners by qualified ICP conversations and replies (not raw impressions), append a dated report to `Company Profile.performance_log`, and notify team members.
  3. **Report delivered** (`COMPLETE`) — Metrics logged and shared.

---

## Required Connections & Secrets

Connect these integrations in your organization before running the project (no hardcoded API keys or secrets are stored in the template):

| Connection | Required? | Used For |
| --- | --- | --- |
| `apify` | Required | Scraping LinkedIn company posts, profile posts, comments, reactions, and executive profiles |
| `getprospect` | Required | Enriching LinkedIn engagers and their companies for ICP qualification and email lookup |
| `heyreach` | Required | Enrolling approved warm leads into LinkedIn outreach campaigns and pulling campaign metrics |
| `gmail` | Required | Creating plain-text nurture email drafts for human review |
| `slack` | Required | Sending real-time alerts when qualified ICP buyers engage with posts |
| `granola` | Optional | Pulling your recent sales calls, customer interviews, and founder meetings into weekly LinkedIn content |
