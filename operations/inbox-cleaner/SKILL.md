---
name: inbox-cleaner
description: "Triage a Gmail inbox into action categories (To Respond, FYI, Awaiting Reply, Marketing, etc.), archive low-signal noise, track overdue replies, and draft voice-matched responses for approval before saving them to Gmail Drafts \u2014 never sending automatically. Use when the user wants to clean up, triage, or label their inbox, find emails they owe replies to, or draft replies in their own voice."
metadata:
  division: operations
  author: "Leo Anthias"
  version: 2
  tags: [email, productivity]
---

# Inbox Cleaner

[![Run on Pump Up](https://raw.githubusercontent.com/pumpupai/agentic-company-skills/main/assets/run-on-pump-up.svg)](https://app.pumpup.com/projects/new?idea=Install%20this%20skill%3A%20https%3A%2F%2Fgithub.com%2Fpumpupai%2Fagentic-company-skills%2Ftree%2Fmain%2Foperations%2Finbox-cleaner)

> Automatically triages Gmail into clear categories, archives low-signal noise, tracks overdue replies, and drafts voice-matched responses for your approval before saving them to Gmail Drafts.

> **Supporting files:** this skill references `voice_examples.md`, not included here. Recreate what you need from the descriptions below.

Automatically triage a Gmail inbox into clear action categories, archive low-signal noise, track overdue follow-ups, and draft replies in the inbox owner's real voice for approval in Pump Up before saving them to Gmail Drafts.

Built for founders, executives, and operators who want a clean inbox without ever letting an AI send emails automatically.

---

## Configuration (App Metadata)

Set these metadata keys on the app before running:

| Key | Example Value | Description |
| --- | --- | --- |
| `accountEmail` | `founder@company.com` | The Gmail address to triage. |
| `labels` | `["To Respond", "FYI", "Comment", "Notification", "Meeting Update", "Awaiting Reply", "Actioned", "Marketing"]` | Ordered list of Gmail category labels to create and maintain. |
| `archiveCategories` | `["Marketing", "Notification", "Comment", "Meeting Update", "Actioned"]` | Categories automatically removed from `INBOX` when applied. |
| `timezone` | `America/Los_Angeles` | IANA timezone for the scheduled triage sweep. |
| `followUpHours` | `24` | Hours after which an unanswered `Awaiting Reply` thread is flagged as overdue in the sweep summary. |
| `highVolumeNotificationQuery` | `from:notifications@example.com` | Optional Gmail search filter for a noisy automated sender, swept separately so alerts never crowd out human emails. |

---

## Shared App Instructions

This app triages Gmail for `accountEmail`, applies the labels in `labels`, tracks overdue replies after `followUpHours` hours, and drafts replies for approval in Pump Up before saving them to Gmail Drafts.

### Shared State

- **Scratch pad key `gmail_label_ids`**: JSON object mapping each label name in `labels` to its Gmail `labelId`.
- **Scratch pad key `scanner_last_run_at`**: ISO-8601 UTC timestamp of the last completed inbox sweep.
- **Table `Triaged Threads`** (key field `thread_id`): One row per processed Gmail thread tracking `thread_id`, `subject`, `sender`, `category`, `last_message_id`, `draft_status` (`NONE`, `DISPATCHED`, `DRAFT_CREATED`, `SKIPPED`), `draft_id`, and `updated_at`.

### The Reply Rule

Before classifying a thread as `To Respond` or drafting a reply, verify that a busy owner would actually send an email here.

- Use `To Respond` when another person sent the last message and either:
  - asks the inbox owner for an answer, decision, or action; or
  - is an investor, customer, partner, or warm prospect replying to the owner's outreach or product thread (even without an explicit question, such as saying they will try the product or follow up soon), so the owner can keep momentum going.
- Never use `To Respond` and never draft a reply for:
  - Intro threads where the owner introduced two people and one replies (even via Reply All with the owner in `To:`) to talk or schedule with the other person. Classify these as `Actioned` or `FYI`.
  - Multi-person threads where the question is for someone else on the thread.
  - Simple closers such as "Thanks!", "Got it", or "Sounds good".
  - Threads where `accountEmail` sent the last message.

### Inbox Categories

Classify every thread into one label from `labels`:

1. `To Respond`: Direct human email where the other person sent the last message and the inbox owner needs to reply.
2. `FYI`: Informational email or multi-party thread where no reply is needed.
3. `Comment`: Comments or mentions from collaboration tools (e.g., Notion, Google Docs, Linear, Figma).
4. `Notification`: Automated alerts, receipts, billing notices, security codes, or system messages.
5. `Meeting Update`: Calendar invites, RSVPs, reschedules, or meeting notes.
6. `Awaiting Reply`: The inbox owner sent the last message and is genuinely waiting for the other person to answer a question, confirm a time, or take action. Never use `Awaiting Reply` for closing replies from the owner (such as "Awesome thanks I booked a slot" or "No problem, done"). Never draft a follow-up for these threads.
7. `Actioned`: The inbox owner replied with a closing note, handed off an intro, or resolved the thread.
8. `Marketing`: Newsletters, promotions, and cold sales outreach.

### Gmail Labeling and Archiving Rules

- Ensure every label in `labels` exists in Gmail and cache their IDs in scratch pad key `gmail_label_ids`.
- When applying a category to a thread, add its label with `gmail_label_thread` and remove any other category label from `labels` currently on the thread with `gmail_unlabel_thread`.
- If the category is in `archiveCategories` and the thread has the `INBOX` label, remove `INBOX` with `gmail_unlabel_thread`. Keep `To Respond`, `FYI`, and `Awaiting Reply` in `INBOX`.
- Never send an email directly. Create a Gmail draft with `gmail_create_draft` only after the inbox owner approves it in Pump Up.

### Owner Voice

- Always read `project/voice_examples.md` before drafting any email and match the inbox owner's real voice from those sent examples.
- Never use em-dashes (`—`); use plain hyphens (`-`) or commas.
- Never use AI phrases ("Sounds great, Name —", "hope X was a good one", "Ping me anytime", "spin up", "top up", "circle back").
- Never quote the sender's email back to them.
- Never write filler handoffs ("Over to X on scheduling") or hollow promises ("I will review this and get back to you shortly"). Look up real facts in Gmail, Notion, or Google Calendar first.

---

## Agents

### 1. Inbox Triage Scanner

Sweeps Gmail on a schedule (or manually), applies category labels, archives low-signal threads, flags overdue `Awaiting Reply` threads, and dispatches `Reply Drafter` for threads that need a response.

- **Starts**: Scheduled every 3 hours (`0 */3 * * *` in `timezone`), or manually at any time.
- **Agent Metadata**:
  - `followUpHours`: `24`
  - `maxThreadsPerSweep`: `30`
- **Case Input**:
  - `accountEmail` (string, optional): Target Gmail address; defaults to app metadata `accountEmail`.
  - `followUpHours` (number, optional): Overdue threshold for `Awaiting Reply`; defaults to `followUpHours`.
- **Output**: A short sweep summary with counts by category, a table of important `Awaiting Reply` threads overdue past `followUpHours`, and the list of `Reply Drafter` runs started.
- **Rules**:
  - Read `scanner_last_run_at` from the scratch pad to determine the lookback window. If absent, search the last 24 hours. Otherwise search from 1 hour before `scanner_last_run_at` up to now, capped at `maxThreadsPerSweep` threads.
  - Check `Triaged Threads` before processing any thread. Skip a thread when its row already has the same `last_message_id` and its `category` has not changed.
  - Never start a `Reply Drafter` run for a thread whose `Triaged Threads` row has the same `last_message_id` and `draft_status` in `DISPATCHED`, `DRAFT_CREATED`, or `SKIPPED`, or for a thread that already has an existing Gmail draft.
  - Only start `Reply Drafter` runs for genuine `To Respond` threads that pass the Reply Rule. Never dispatch `Awaiting Reply`, `Actioned`, or `FYI` threads.
- **MCP Tools**: `gmail_get_thread`, `gmail_list_drafts`, `gmail_search_threads`, `gmail_create_label`, `gmail_label_thread`, `gmail_list_labels`, `gmail_unlabel_thread`.

#### Steps

| Step | Owner | Group | Gate / Checklist | Exits |
| --- | --- | --- | --- | --- |
| 1. Fetch Threads and Sync Labels | Agent | Ready | Category label IDs cached in scratch pad; recent inbox, sent, and draft threads loaded | Classify, Label, and Record; Sweep Failed |
| 2. Classify, Label, and Record | Agent | In Progress | Threads classified and labeled in Gmail; low-signal categories archived out of `INBOX`; `Triaged Threads` rows upserted | Dispatch Reply Drafter Runs; Sweep Complete; Sweep Failed |
| 3. Dispatch Reply Drafter Runs | Agent | In Progress | `Reply Drafter` runs started for `To Respond` threads; `Triaged Threads` marked `DISPATCHED` | Sweep Complete; Sweep Failed |
| 4. Sweep Complete | Agent | Complete | Summary published and `scanner_last_run_at` updated | (end) |
| 5. Sweep Failed | Agent | Failed | Failure reason recorded without advancing `scanner_last_run_at` | (end) |

**Step Details**:
1. **Fetch Threads and Sync Labels**: Read `gmail_label_ids` and `scanner_last_run_at` from the scratch pad. If `gmail_label_ids` is missing or incomplete, list Gmail labels, create any missing label from `labels`, and cache the full map. Search `in:inbox` (excluding `highVolumeNotificationQuery` if configured, then sweeping that query separately so automated alerts never crowd out human emails), plus `from:me newer_than:5d` for overdue follow-up checks. List existing drafts. Query `Triaged Threads` and skip unchanged inbox threads. Fetch full thread details for remaining human conversations.
2. **Classify, Label, and Record**: Apply the Reply Rule and Inbox Categories. Update Gmail labels and archive threads whose category is in `archiveCategories`. Upsert each processed thread in `Triaged Threads`. Flag important `Awaiting Reply` threads older than `followUpHours` for the sweep summary. If any `To Respond` thread needs a new draft (`draft_status` is `NONE` and no Gmail draft exists), proceed to Step 3; otherwise update `scanner_last_run_at`, publish the summary, and finish.
3. **Dispatch Reply Drafter Runs**: Start one `Reply Drafter` run per qualifying `To Respond` thread without waiting (`name`: `[Reply] <subject>`, passing `threadId`, `messageId`, `subject`, `sender`, `recipients`, and `snippet`). Mark each dispatched row `DISPATCHED` in `Triaged Threads`, update `scanner_last_run_at`, publish the sweep summary, and finish.

---

### 2. Reply Drafter

Researches context, drafts a voice-matched reply for one thread, requests human approval in Pump Up, and saves the approved reply as a Gmail draft.

- **Starts**: Dispatched automatically by `Inbox Triage Scanner`, or started manually with a `threadId`.
- **Agent Metadata**:
  - `defaultSignOff`: `"Best,\n<Your Name>"`
- **Case Input**:
  - `threadId` (string, required): Gmail thread ID.
  - `messageId` (string, optional): Latest message ID in the thread.
  - `subject` (string, optional): Email subject line.
  - `sender` (string, optional): Sender name and email address.
  - `recipients` (string, optional): To and Cc addresses.
  - `snippet` (string, optional): Summary of the latest message.
- **Output**: The created Gmail draft ID, recipients, subject, and body, or why drafting was skipped.
- **Rules**:
  - Follow the Reply Rule and Owner Voice from the shared instructions.
  - Never create a Gmail draft before the inbox owner approves it in Pump Up.
  - Always update the thread's row in `Triaged Threads` when a draft is created (`DRAFT_CREATED` with `draft_id`) or skipped (`SKIPPED`).
  - Sign off with `defaultSignOff` unless the draft is a one-line casual reply where a sign-off feels stiff.
- **Approvals**: Human approval in Pump Up is required in Step 2 before creating any Gmail draft (supports approve, approve with edits, request revisions up to 3 times, or reject/skip).
- **MCP Tools**: `gmail_get_message`, `gmail_get_thread`, `gmail_create_draft` (plus app-level `google_calendar` and `notion` tools for context lookup).

#### Steps

| Step | Owner | Group | Gate / Checklist | Exits |
| --- | --- | --- | --- | --- |
| 1. Gather Thread and Context | Agent | Ready | Full Gmail thread read and verified against Reply Rule; relevant facts checked in Gmail, Notion, and Google Calendar | Draft and Request Approval; Skipped; Drafting Failed |
| 2. Draft and Request Approval | Agent | In Progress | Voice-matched reply drafted; approval decision received in Pump Up | Create Gmail Draft; Skipped; Drafting Failed |
| 3. Create Gmail Draft | Agent | In Progress | Gmail draft created on the thread; `Triaged Threads` updated with draft ID | Draft Created; Drafting Failed |
| 4. Draft Created | Agent | Complete | Final draft ID, recipients, subject, and body published | (end) |
| 5. Skipped | Agent | Complete | Recorded why no reply was needed or why drafting was skipped | (end) |
| 6. Drafting Failed | Agent | Failed | Recorded why drafting or saving failed | (end) |

**Step Details**:
1. **Gather Thread and Context**: Load the full Gmail thread and verify the Reply Rule. If no reply is needed, relabel the thread as `Actioned` or `FYI`, mark `Triaged Threads` as `SKIPPED`, and exit to Skipped. Otherwise look up requested facts in past Gmail threads, Notion (for company or project details), and Google Calendar (when scheduling or checking availability).
2. **Draft and Request Approval**: Read `project/voice_examples.md`, draft the reply, and open an approval card in Pump Up showing From, To, Cc, Subject, a one-sentence summary of what the sender needs plus any facts found (or decisions needed), and the proposed To, Cc, Subject, and Body. On approval (with or without edits), proceed to Step 3. On revision requests, revise and re-open approval (up to 3 times). On rejection, mark `Triaged Threads` as `SKIPPED`, optionally relabel to `FYI` or `Actioned`, and exit to Skipped.
3. **Create Gmail Draft**: Call `gmail_create_draft` attached to `threadId`, verify the returned draft ID, update `Triaged Threads` (`DRAFT_CREATED` + `draft_id`), and finish.

---

## Forms

None. Runs start on schedule, via cross-agent dispatch, or manually.

---

## Tables

New apps created from this template start with empty tables.

| Table Name | Key Field | What It Holds |
| --- | --- | --- |
| `Triaged Threads` | `thread_id` | One row per processed Gmail thread (`thread_id`, `subject`, `sender`, `category`, `last_message_id`, `draft_status`, `draft_id`, `updated_at`) so sweeps never duplicate labels or drafts. |

---

## Files

- `project/voice_examples.md`: Starter template for the inbox owner's email style rules and real sent examples. Replace the placeholders with 5 to 15 of your own sent emails before turning on the schedule.

---

## Connections and Secrets

### Connections

| Connection | Required | Used For |
| --- | --- | --- |
| `gmail` | Yes | Searching threads, reading messages, creating and applying labels, archiving, and saving approved drafts. |
| `google_calendar` | Optional | Checking availability and existing meetings when someone asks to schedule. |
| `notion` | Optional | Looking up company, product, or project context before drafting replies. |

### Secrets

None required.
