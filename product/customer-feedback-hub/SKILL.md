---
name: customer-feedback-hub
description: "Collect customer feedback from call recorders and raw notes, synthesize genuine product improvements and bugs into an internal system of record, and publish approved, anonymized items to a feedback portal or issue tracker (Featurebase, GitHub, Jira, Linear, Notion). Use when the user wants to capture feedback from customer calls, turn notes into feature requests or bug reports, deduplicate feedback, or sync it to a public roadmap or tracker."
metadata:
  division: product
  author: "Pump Up"
  version: 1
  tags: [research, growth, onboarding]
---

# Customer Feedback Hub

[![Run on Pump Up](https://raw.githubusercontent.com/pumpupai/agentic-company-skills/main/assets/run-on-pump-up.svg)](https://app.pumpup.com/projects/new?idea=Install%20this%20skill%3A%20https%3A%2F%2Fgithub.com%2Fpumpupai%2Fagentic-company-skills%2Ftree%2Fmain%2Fproduct%2Fcustomer-feedback-hub)

> Collects customer feedback from call recorders and raw notes, synthesizes genuine product improvements and bugs in an internal system of record, and publishes approved, anonymized items to a feedback portal or issue tracker (such as Featurebase, GitHub, Jira, Linear, or Notion). Built for product and growth teams.

Customer Feedback Hub turns customer calls and raw notes into structured product insights and backlog items. Built for product, customer success, and growth teams, it scans recent call recordings (from any call recorder such as Granola, Fireflies, Fathom, Gong, or tl;dv) or accepts pasted feedback, logs verbatim insights with real customer attribution in your internal system of record (such as Notion), synthesizes genuine product gaps and defects, and publishes approved items one by one to your public feedback portal or issue tracker (such as Featurebase, GitHub Issues, Jira, Linear, or a Notion roadmap).

---

## Connections & Secrets

Connect the tools your team uses for each of the three layers and attach them to the app:

### 1. Call Recorder Connection
- **Examples**: **`granola`**, **Fireflies**, **Fathom**, **Gong**, or any meeting notes MCP connection.
- **What it is used for**: Fetches recent meeting notes, summaries, participant metadata, and transcript excerpts for the daily feedback scan.

### 2. Internal System of Record Connection
- **Default**: **`notion`** (or another internal workspace database).
- **What it is used for**: Reads and updates two internal collections while preserving real customer attribution:
  - **Raw Insights**: Verbatim transcripts, notes, and real customer names/companies.
  - **Synthesized Feedback**: Deduplicated product improvements and bugs linked back to the raw insights.

### 3. Feedback Portal or Issue Tracker Connection
- **Examples**: **`featurebase`** (`https://mcp.featurebase.app`), **`github`** (GitHub Issues), **`atlassian`** (Jira), **Linear**, or **`notion`** (a roadmap/issues database).
- **What it is used for**: Searches existing posts or issues for semantic matches, creates new improvements or bug reports in the appropriate destination, and appends comments or evidence to existing items.

### Secrets
- None required when using MCP connections (add an API key secret in `/settings/secrets` only if calling a custom call recorder or tracker via script).

---

## App-Level Configuration & Shared Rules

### App Metadata Keys
Set these keys on the app with your own database and destination identifiers (rename or omit status IDs if your destination tracker uses labels or a single project):

| Key | Description |
| :--- | :--- |
| `feedbackWorkspaceId` | Parent page, workspace, or project ID where your internal feedback databases live (e.g., `notionFeedbackPageId`) |
| `rawInsightsDatabaseId` | Database ID for the **Raw Insights** table |
| `rawInsightsDataSourceUrl` | Data source URL or identifier (e.g., `collection://...` in Notion) for **Raw Insights** |
| `synthesizedFeedbackDatabaseId` | Database ID for the **Synthesized Feedback** table |
| `synthesizedFeedbackDataSourceUrl` | Data source URL or identifier (e.g., `collection://...` in Notion) for **Synthesized Feedback** |
| `destinationImprovementTargetId` | Board ID, repository, or project key for **Improvements** (e.g., Featurebase Improvement board ID, GitHub repo, or Jira project) |
| `destinationBugTargetId` | Board ID, repository, or project key for **Bug Reports** (e.g., Featurebase Bug board ID, GitHub repo + `bug` label, or Jira bug issue type) |
| `destinationFeatureTargetId` | Optional board ID, label, or project key for standalone **Feature Requests** |

### Shared Instructions

1. **Product Filter Rule**: Separate every point in a call or note into one of three buckets before synthesizing:
   - **Bucket 1 — Customer workflows or use cases**: Business processes or custom workflows the customer is setting up with your product, rather than product changes.
   - **Bucket 2 — Existing product capabilities**: Features your product already supports out of the box (verify against your public help center or documentation URL if unsure).
   - **Bucket 3 — Genuine product gaps and bugs**: Missing product capabilities, missing integration actions, UX friction, and runtime or visual defects.
   - *Rule*: Only **Bucket 3** becomes an `Improvement` or `Bug` candidate for your feedback portal or issue tracker. Never propose Bucket 1 or Bucket 2 for publishing; log them in your internal system of record as `Raw / UX Feedback` with `Status` set to `Logged Internally` when useful for context.

2. **Internal Data Model (Notion or Internal Database)**: Your internal database is the system of record and preserves real customer names, company names, and verbatim transcripts.
   - **Raw Insights** (`rawInsightsDataSourceUrl`):
     - `Name` (TITLE): Short title such as `[Call] Customer Onboarding - YYYY-MM-DD` or `[Chat] User Name - Topic`.
     - `Source` (SELECT): `Call Recorder` (e.g., `Granola`, `Fireflies`, `Fathom`, `Gong`), `Chat / WhatsApp / Slack`, `Manual Note`, or `Other`.
     - `Customer / User` (RICH_TEXT): Real person name, role, and company.
     - `Date` (DATE): ISO date of the call or note (`date:Date:start`).
     - `Source ID` (RICH_TEXT): External unique ID (such as the call recorder meeting ID) used for deduplication.
     - `Synthesized Feedback` (RELATION): Two-way link to **Synthesized Feedback**.
     - *Page body*: Complete verbatim transcript, call summary, or note text.
   - **Synthesized Feedback** (`synthesizedFeedbackDataSourceUrl`):
     - `Name` (TITLE): User-need (Job-to-be-Done) title of the item.
     - `Category` (SELECT): `Improvement` (enhancements, UX improvements, and capability gaps), `Bug` (broken behavior, errors, and UI defects), or `Raw / UX Feedback` (general impressions or customer use cases kept internally only). Reserve `Feature Request` strictly for major standalone features when explicitly requested.
     - `Status` (SELECT): `Pending Approval`, `Synced to Tracker`, `Skipped`, or `Logged Internally`.
     - `Priority / Severity` (SELECT): `High`, `Medium`, or `Low`.
     - `Customer Quotes & Evidence` (RICH_TEXT): Verbatim quotes and scenario context across mentions (with real attribution preserved internally).
     - `Mention Count` (NUMBER): Total number of raw insights linked to this item.
     - `Raw Insights` (RELATION): Linked pages in **Raw Insights**.
     - `External Issue / Post URL` (URL): Live URL returned by your feedback portal or issue tracker after publishing.

3. **Writing & Anonymization Rule**: Every post, issue, or comment sent to your feedback portal or issue tracker must follow three rules:
   - **Anonymized (Safe for Public Portals & Shared Trackers)**: Never include person names, company names, email addresses, or internal Notion links in published titles, bodies, or comments unless your team explicitly configures an internal-only tracker. Describe the user by their anonymized role and workflow, and replace names inside quotes with `[user]` or `[company]`.
   - **Retain actual feedback**: Include the concrete scenario of what the user was doing, what blocked or confused them, and their exact verbatim quotes (anonymized).
   - **Focus on the user need and capability (Job-to-be-Done), not the surface solution**: Frame the title and problem statement around what the user needs to accomplish and the capability required, rather than a prescribed technical implementation. Put any requested technical implementation details in the Context section.

4. **Destination Routing & Sync Integrity**:
   - Route `Improvement` items to `destinationImprovementTargetId` and `Bug` items to `destinationBugTargetId` (use `destinationFeatureTargetId` only if the reviewer explicitly requests the Feature destination).
   - Never simulate an external write. Set `Status` to `Synced to Tracker` only after the destination tool (Featurebase, GitHub, Jira, Linear, or Notion) returns a live URL or issue key.

---

## Agents

### 1. Call Feedback Scout
Scans recent meetings from your call recorder over the lookback window, skips meetings already logged in your internal database and non-user meetings, and dispatches each new customer feedback call to **Feedback Intake & Synthesizer**.

- **How it starts**: Daily recurring schedule or manual run with optional `lookbackDays` (number) and `query` (string).
- **Schedule**: Daily at `09:00 UTC` (`0 9 * * *`), passing `{"lookbackDays": 2}`.
- **Metadata**: `{"defaultLookbackDays": 7}`
- **Approvals / Human Gates**: None.
- **Rules**:
  - Deduplicate against `rawInsightsDataSourceUrl` by `Source ID` before dispatching so the same call recording is never processed twice.
  - Inspect meeting notes and transcript content, not just the title. Include customer onboarding, user interviews, product feedback calls, support sessions, and prospect demos with product feedback. Exclude investor/fundraising calls, recruiting interviews, vendor pitches, and internal-only syncs without customer feedback.
  - Dispatch one **Feedback Intake & Synthesizer** run per qualifying call (start-and-forget).

| Step | Owner | Group | Instructions & Gates | Exits |
| :--- | :--- | :--- | :--- | :--- |
| **Fetch & Deduplicate Calls** | AGENT | READY | Fetch recent meetings from your call recorder for `lookbackDays` (or `defaultLookbackDays`) and list existing `Source ID` values in `rawInsightsDataSourceUrl`. Remove already-imported meetings. Retry once on connection error. | **Filter User Calls & Dispatch** (success), **Scan Failed** (tool failure) |
| **Filter User Calls & Dispatch** | AGENT | IN_PROGRESS | Read notes, summaries, and transcript excerpts for each unimported meeting. Skip non-user calls with a one-line reason. For each qualifying call, call `startRuns` targeting **Feedback Intake & Synthesizer** (no wait) with `source`, `sourceId`, `title`, `customer`, `date`, and `content`. | **Scan Complete** |
| **Scan Complete** | AGENT | COMPLETE | Report all dispatched calls, skipped non-user calls, and already-imported calls. | *(terminal)* |
| **Scan Failed** | AGENT | FAILED | Report the connection or tool error. | *(terminal)* |

---

### 2. Feedback Intake & Synthesizer
Processes a single customer feedback submission (a call dispatched by **Call Feedback Scout**, or notes/chats pasted by a user), logs the raw submission in **Raw Insights**, synthesizes genuine product items into **Synthesized Feedback**, and dispatches one **Feedback & Issue Publisher** run per extracted `Improvement` or `Bug`.

- **How it starts**: Triggered by **Call Feedback Scout** (`startRuns`) or started manually with `source`, `sourceId`, `title`, `customer`, `date`, and `content` (or pasted text/files).
- **Schedule**: None.
- **Metadata**: `{"defaultSource": "Manual Note"}`
- **Approvals / Human Gates**: Opens an information request in step 1 if no feedback content was provided.
- **Rules**:
  - Save the full raw submission (with real customer attribution) in **Raw Insights** before synthesizing.
  - Apply the Product Filter Rule to every candidate point and the Writing & Anonymization Rule to every synthesized `Improvement` or `Bug`.
  - Deduplicate against **Synthesized Feedback** and existing posts/issues in your destination tracker before creating new rows.
  - Start a separate **Feedback & Issue Publisher** run (start-and-forget) for each extracted `Improvement` or `Bug`.

| Step | Owner | Group | Instructions & Gates | Exits |
| :--- | :--- | :--- | :--- | :--- |
| **Log Raw Insight** | AGENT | READY | Read raw feedback from `input.data`, `input.text`, and `input.files`. **Gate**: If empty, request the text from the user via an information request; fail if still empty. Deduplicate by `Source ID` in `rawInsightsDataSourceUrl`, or create a new record with `Name`, `Source`, `Customer / User`, `date:Date:start`, `Source ID`, and full verbatim body. | **Extract & Match Feedback Items** (logged), **Intake Failed** (empty input or database error) |
| **Extract & Match Feedback Items** | AGENT | IN_PROGRESS | Apply the Product Filter Rule. If only customer workflows or general impressions exist, log a `Raw / UX Feedback` row (`Status: Logged Internally`) and finish. For each genuine `Improvement` or `Bug`, draft fields per the Writing & Anonymization Rule and search `synthesizedFeedbackDataSourceUrl` and your destination tracker (Featurebase, GitHub, Jira, Linear, or Notion) for a semantic match. Update matched rows (append quote, link Raw Insight, increment `Mention Count`) or create a new row (`Status: Pending Approval`, `Mention Count: 1`). | **Dispatch to Publisher** (at least one `Improvement` or `Bug`), **Feedback Synthesized** (no publishable candidates) |
| **Dispatch to Publisher** | AGENT | IN_PROGRESS | Call `startRuns` targeting **Feedback & Issue Publisher** (start-and-forget) with one run per extracted `Improvement` or `Bug`, passing internal record URLs/IDs, `category`, `action` (`"create"` or `"comment"`), matched external post/issue ID & URL (if commenting), anonymized JTBD fields (`proposedTitle`, `userNeed`, `contextAndWhatHappened`, `anonymizedQuotes`), `internalSource`, and `platformGapRationale`. | **Feedback Synthesized** |
| **Feedback Synthesized** | AGENT | COMPLETE | Report the logged Raw Insight URL, created/updated Synthesized Feedback rows, filtered items, and started **Feedback & Issue Publisher** runs. | *(terminal)* |
| **Intake Failed** | AGENT | FAILED | Report why intake failed (empty input or database unreachable). | *(terminal)* |

---

### 3. Feedback & Issue Publisher
Handles a single synthesized `Improvement` or `Bug` item, requests human approval in the Inbox, and publishes the approved item to your feedback portal or issue tracker (as a new post/issue or a comment on an existing item) before updating your internal record.

- **How it starts**: Triggered by **Feedback Intake & Synthesizer** (`startRuns`) or run manually for one synthesized item.
- **Schedule**: None.
- **Metadata**: `{}`
- **Approvals / Human Gates**: Requires human approval in **Request Publish Approval** before creating or commenting in the destination tracker.
- **Rules**:
  - Verify zero personal names, company names, emails, or internal links appear in the proposed content.
  - Never write to the external tracker or portal without approval from the approval gate.
  - Never mark the internal row `Synced to Tracker` unless the destination tool succeeded and returned a live URL.

| Step | Owner | Group | Instructions & Gates | Exits |
| :--- | :--- | :--- | :--- | :--- |
| **Request Publish Approval** | AGENT | READY | Validate required inputs (`synthesizedRecordId`, `proposedTitle`). Redact any remaining names, companies, or internal links from the proposed fields. **Approval Gate**: Request approval showing the internal source & links (reviewer only), gap rationale, target destination & action (`create` or `comment`), `proposedTitle`, and proposed anonymized body (`userNeed`, `contextAndWhatHappened`, `anonymizedQuotes`). Apply any reviewer edits on approval. | **Publish to Tracker & Update Record** (approved), **Mark Skipped** (rejected), **Publish Failed** (missing required input) |
| **Publish to Tracker & Update Record** | AGENT | IN_PROGRESS | If `action` is `create`, create a new post or issue in `destinationImprovementTargetId` or `destinationBugTargetId` (e.g., Featurebase post, GitHub issue, Jira ticket, Linear issue, or Notion roadmap item) with sections for *User Need & Job to be Done*, *Context & What Happened*, and *User Feedback*. If `action` is `comment`, add a comment to `existingExternalItemId` with the anonymized scenario context and quotes. Verify a live URL is returned (retry once on failure). Update `synthesizedRecordId` in `synthesizedFeedbackDataSourceUrl` to `Status: Synced to Tracker` and set `External Issue / Post URL` to the live URL. | **Item Processed** (success), **Publish Failed** (tracker or database error) |
| **Mark Skipped** | AGENT | IN_PROGRESS | Update `synthesizedRecordId` in `synthesizedFeedbackDataSourceUrl` to set `Status` to `Skipped`. | **Item Processed** (success), **Publish Failed** (database error) |
| **Item Processed** | AGENT | COMPLETE | Report final disposition (`published` or `skipped`), the live issue/post URL (if published), and the internal record URL. | *(terminal)* |
| **Publish Failed** | AGENT | FAILED | Report the failure reason clearly. | *(terminal)* |
