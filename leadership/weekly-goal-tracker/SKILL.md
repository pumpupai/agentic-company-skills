---
name: weekly-goal-tracker
description: "Run an automated weekly startup health check-in: pull north-star metrics (paying/total weekly active companies, MRR, sign-ups) from analytics, count external user calls from the calendar, draft learnings from meeting notes, get founder review, record the week, build a visual health report, and share a team summary. Use when the user wants a weekly founder update, YC-style weekly tracker, company health report, or north-star metric check-in."
metadata:
  division: leadership
  author: "Pump Up"
  version: 1
  tags: [growth, analytics, reporting]
---

# Weekly Goal Tracker

[![Run on Pump Up](https://raw.githubusercontent.com/pumpupai/agentic-company-skills/main/assets/run-on-pump-up.svg)](https://app.pumpup.com/projects/new?idea=Install%20this%20skill%3A%20https%3A%2F%2Fgithub.com%2Fpumpupai%2Fagentic-company-skills%2Ftree%2Fmain%2Fleadership%2Fweekly-goal-tracker)

> Automates weekly startup health check-ins by pulling product metrics, external user call counts, and meeting takeaways from your team's connected tools (such as PostHog, Google Calendar, and Granola), then generating a visual report and team summary after founder review.

> **Supporting files:** this skill references `weekly_report.py`, not included here. Recreate what you need from the descriptions below.

## What this app does
Weekly Goal Tracker replaces manual weekly founder updates (such as YC weekly trackers) with an automated Monday check-in. Each week, it gathers product and revenue metrics, counts external user conversations, and drafts key learnings from the team's connected tools, then asks the founder to review and set next week's priorities, saves the weekly record, generates a visual health report, and shares a concise summary with the team.

Built for startup founders and leadership teams tracking a weekly north-star metric alongside revenue, usage, customer conversations, and team morale.

## Setup: choose your connections first
Before building this app for a new organization, **ask the user which connections they have** — their stack may differ from the reference setup below:
1. **Product & revenue analytics** (reference: `posthog` with synced Stripe data; alternatives: Mixpanel, Amplitude, Stripe, Google Sheets, or manual entry).
2. **Calendar / external calls** (reference: `google_calendar`; alternatives: Outlook/Microsoft 365 Calendar, CRM meetings, or manual entry).
3. **Meeting notes / call transcripts** (reference: `granola`; alternatives: Gong, Fathom, Fireflies, Notion, or manual entry).

Adapt Step 1 (`Gather weekly signals`), the schedule prompt, and the app metadata keys to match the connections the user has available. Any signal without a connected source can be skipped in Step 1 and filled in by the founder during Step 2 (`Review check-in with founder`).

## Shared instructions

### North star goal
- Primary metric: Weekly Active Companies (WAC), split into paying WAC and total WAC (or the team's chosen north-star metric).
- Each organization defines its own active customer criteria (for example, an ICP company running a core product workflow every week for at least 4 consecutive weeks and paying).
- Target: reach `target_paying_wac` paying weekly active companies by `target_deadline`, aiming for `weekly_growth_target_pct`% week-on-week growth.

### Notifications
Share weekly summaries with the team using `notifyMembers`. Members receive these notes in Pump Up, by email, and in the app's configured Slack channels.

### Configuration metadata

#### App metadata
Include the keys relevant to the connections the user chooses:

| Key | Description |
| --- | --- |
| `target_paying_wac` | Target number of paying weekly active companies |
| `target_deadline` | Target deadline date in `YYYY-MM-DD` format |
| `weekly_growth_target_pct` | Target week-on-week growth percentage |
| `timezone` | IANA timezone for weekly windows and scheduling (for example `America/Los_Angeles`) |
| `internal_domains` | List of the organization's own email domains to exclude from external call counts and paying customer queries |
| `excluded_meeting_keywords` | List of meeting title keywords (such as internal planning blocks) to exclude from external user call counts |
| `calendar_id` | Calendar ID to scan for external customer and prospect calls (if using a calendar connection) |
| `posthog_dashboard_id` | PostHog dashboard ID containing the team's weekly growth tiles (if using PostHog) |
| `posthog_dashboard_name` | Display name of the PostHog growth dashboard (if using PostHog) |
| `posthog_tile_ids` | List of PostHog tile IDs for Weekly active orgs, MRR (USD), New sign-ups (weekly), Credits used (weekly), and AI spend (weekly, USD) (if using PostHog) |
| `posthog_internal_cohort_id` | PostHog cohort ID for internal/test users to exclude from active company queries (if using PostHog) |
| `posthog_activity_event` | Core PostHog event name that counts a company as active (for example `run:run_created`, if using PostHog) |
| `stripe_tenant_metadata_key` | Stripe customer metadata key that maps to the PostHog group/organization ID (for example `tenantId`, if using PostHog + Stripe) |

#### Agent metadata
| Key | Description |
| --- | --- |
| `env.TARGET_PAYING_WAC` | Environment variable passed to `weekly_report.py`; set to the same integer as `target_paying_wac` |

## Agents

### Weekly Goal Tracker
One run prepares, confirms, records, and shares one weekly company health update.

- **How it starts**: Runs automatically on schedule every Monday at 08:30 in the team's `timezone`, or manually.
- **Schedule**: Cron `30 8 * * 1` in the team's `timezone`, prompt: *"Prepare this week's company health check-in from our connected analytics, calendar, and meeting notes tools."* (Tailor the prompt to name the user's chosen connections.)
- **Optional manual input**: `week_of` (string, `YYYY-MM-DD`, optional) — Monday date for the week being logged. If omitted, use the Monday of the current week in `timezone`.
- **Output**: A concise weekly summary (paying WAC, total WAC, week-on-week change, MRR, weekly sign-ups, weekly credits used, weekly AI spend, users talked to, morale, progress toward `target_paying_wac`, key learnings, and next week's 1 to 3 priorities) alongside the saved visual health report.
- **Hard rules**:
  - Never invent or estimate numbers when a source fails, is not connected, or has no data; note the gap in the check-in request and leave missing optional numbers null.
  - Always pre-fill drafted values as recommendations in the founder check-in request so the founder can review and edit rather than type from scratch.
  - Upsert by `week_of` so rerunning the same week updates the existing row instead of creating a duplicate.
  - If `total_wac` is less than `paying_wac`, stop and take the `Failed` exit with a clear note.

#### Steps

1. **Gather weekly signals** (`owner: AGENT`, group: `READY`, exits: `Review check-in with founder`, `Failed`)
   - Determine `week_of` as the Monday date in `YYYY-MM-DD` (input `week_of` if given, otherwise Monday of the current week in `timezone`). Define the 7-day lookback window from the previous Monday 00:00 to `week_of` 08:30 in `timezone`.
   - Read the most recent prior row from `Weekly Updates` (sorted by `week_of` descending) to get last week's 1 to 3 goals and previous metrics.
   - Pull signals from each connected source (replace the reference tools below with the organization's chosen connections, or skip any unconfigured source):
     - **Product & revenue analytics** (reference: `posthog` via `posthog_exec`):
       - Run `dashboard-insights-run` for `posthog_dashboard_id` with `dashboard_tile_ids` set to `posthog_tile_ids` and `refresh: "blocking"` to extract Weekly active orgs (draft `total_wac`), MRR (current, USD), New sign-ups (weekly), Credits used (weekly), and AI spend (weekly, USD).
       - Run `execute-sql` to calculate `paying_wac`: count distinct organizations (`$group_0`) that triggered `posthog_activity_event` during the 7-day lookback window, excluding users in `posthog_internal_cohort_id`, joined against Stripe customers with a succeeded non-refunded charge in the last 30 days whose email does not match `internal_domains` (or any configured personal/test emails) and whose `stripe_tenant_metadata_key` is non-empty.
     - **Calendar / external calls** (reference: `google_calendar` via `google_calendar_list_events`):
       - Read events on `calendar_id` over the 7-day lookback window and count unique external users or prospects met (confirmed events with at least one non-declined attendee outside `internal_domains`, excluding solo blocks and titles matching `excluded_meeting_keywords`).
     - **Meeting notes** (reference: `granola` via `granola_search_meetings` and `granola_get_meetings`):
       - Search meetings over the 7-day lookback window (`from_date` and `to_date` with no keywords), then read up to 10 external customer or prospect meetings to draft `what_learned`, `top_growth_driver`, and `biggest_obstacle`.
   - If one source fails, note the gap and continue; take `Failed` only if all configured sources fail unrecoverably.
   - **Checklist**: Analytics metrics loaded; Calendar calls counted; Meeting learnings drafted.

2. **Review check-in with founder** (`owner: AGENT`, group: `IN_PROGRESS`, exits: `Record weekly update`, `Failed`)
   - Open an information request (human review gate via `requestElicitation`) for the founder.
   - Show `week_of`, the gathered product/revenue numbers, the list of external user calls counted, any source gaps, and last week's 1 to 3 goals (if a prior row exists).
   - Request these fields, pre-filling `recommendation` with every gathered or drafted value:
     - `paying_wac` (Number, integer, required)
     - `total_wac` (Number, integer, required)
     - `users_talked_to` (Number, integer, required)
     - `what_learned` (TextArea, required)
     - `top_growth_driver` (Text, required)
     - `biggest_obstacle` (Text, required)
     - `morale` (Slider, 1 to 10, required)
     - For each non-empty goal from last week's row (`next_week_goal_1`..`3`), a required Select field (`last_week_goal_1_outcome`..`3`) with options `Hit`, `Miss`, `Exceeded` and label `"Last week goal N: <goal text>"`. Omit if no prior row exists.
     - `next_week_goal_1` (Text, required), `next_week_goal_2` (Text, optional), `next_week_goal_3` (Text, optional)
     - `outreach_conversations` (Number, integer, optional)
     - `runway_months` (Number, optional)
   - If the founder declines, take `Failed` and record their note.
   - **Checklist**: Founder check-in confirmed.

3. **Record weekly update** (`owner: AGENT`, group: `IN_PROGRESS`, exits: `Build health report`, `Failed`)
   - Validate confirmed answers and verify `total_wac >= paying_wac`.
   - Find the most recent row in `Weekly Updates` with `week_of` earlier than this run's `week_of` and compute `paying_wac_wow_pct` and `total_wac_wow_pct` (leave null if no previous row exists or the previous value was 0).
   - Upsert this week's row into `Weekly Updates` keyed by `week_of`, combining confirmed founder answers with the analytics metrics, and verify it was stored. Take `Failed` if validation fails.
   - **Checklist**: Input validated; Weekly Updates row saved.

4. **Build health report** (`owner: AGENT`, group: `IN_PROGRESS`, exits: `Share update to Slack`, `Failed`)
   - Read all rows from `Weekly Updates` sorted by `week_of` ascending and write them as a JSON array to `history.json`.
   - Run `uv run agent/weekly_report.py history.json`, parse the returned JSON for `report_path`, and save it with `saveReport` to area `OUTPUT`.
   - If the script fails, inspect stderr, fix any formatting issue in `history.json`, and retry once before taking `Failed`.
   - **Checklist**: Health report generated; Report saved to output.

5. **Share update to Slack** (`owner: AGENT`, group: `IN_PROGRESS`, exits: `Complete`, `Failed`)
   - Send a concise weekly summary to the team using `notifyMembers`, including the week date, paying WAC vs `target_paying_wac`, total WAC, week-on-week change, MRR, weekly new sign-ups, weekly credits used, weekly AI spend, users talked to, morale, last week's goal outcomes (when present), biggest obstacle, and next week's 1 to 3 priorities.
   - Retry once on failure; if it still fails, record an exception and take `Failed`.
   - **Checklist**: Slack summary sent.

6. **Complete** (`owner: AGENT`, group: `COMPLETE`, exits: none)
   - Weekly metrics recorded in `Weekly Updates`, visual health report saved, and summary shared with the team.

7. **Failed** (`owner: AGENT`, group: `FAILED`, exits: none)
   - Run stopped because the check-in was declined, input was invalid, or an unrecoverable error occurred.

## Forms
None. Runs start automatically on the Monday schedule or manually on the agent.

## Tables

### Weekly Updates
- **What it holds**: One row per weekly update tracking paying and total weekly active companies, product/revenue metrics, user conversations, learnings, morale, runway, outreach, last week's goal outcomes, and next week's 1 to 3 goals. Starts empty in a new app.
- **Key field**: `week_of` (Monday date in `YYYY-MM-DD` format)
- **Fields**: `week_of`, `paying_wac`, `total_wac`, `paying_wac_wow_pct`, `total_wac_wow_pct`, `mrr_usd`, `new_signups_weekly`, `credits_used_weekly`, `ai_spend_usd_weekly`, `users_talked_to`, `what_learned`, `top_growth_driver`, `biggest_obstacle`, `morale`, `last_week_goal_1_outcome`, `last_week_goal_2_outcome`, `last_week_goal_3_outcome`, `next_week_goal_1`, `next_week_goal_2`, `next_week_goal_3`, `outreach_conversations`, `runway_months`

## Files
- `weekly_report.py` (agent file for `Weekly Goal Tracker`): Generates the visual weekly health report (KPI cards, summary markdown, trend charts for WAC, MRR/AI spend, and engagement/morale, plus a collapsible history table) from `history.json`.

## Connections and secrets

### Connections (reference setup — swap or omit based on the user's stack)
Always ask the user which connections they have before wiring up the agent:

| Role | Reference connection | Used for |
| --- | --- | --- |
| Product & revenue analytics | `posthog` | Querying the team's weekly growth dashboard tiles and running SQL over product events and synced Stripe billing data to calculate paying WAC |
| Calendar / external calls | `google_calendar` | Listing weekly calendar events to count external user and prospect conversations |
| Meeting notes | `granola` | Searching and reading external customer/prospect meeting notes to draft weekly learnings, top growth driver, and biggest obstacle |

### Secrets
None required.
