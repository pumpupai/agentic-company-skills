---
name: personalized-user-onboarding
description: "Qualify new product signups using analytics data and public web research, then draft personalized onboarding emails with a human review step before sending. Use when the user wants to onboard new signups, send personalized welcome or activation emails, qualify signups against an ICP, or run founder-led onboarding outreach."
metadata:
  division: customer-success
  author: "Pump Up"
  version: 1
  tags: [onboarding, outreach, sales, growth, email]
---

# Personalized User Onboarding

[![Run on Pump Up](https://raw.githubusercontent.com/pumpupai/agentic-company-skills/main/assets/run-on-pump-up.svg)](https://app.pumpup.com/projects/new?idea=Install%20this%20skill%3A%20https%3A%2F%2Fgithub.com%2Fpumpupai%2Fagentic-company-skills%2Ftree%2Fmain%2Fcustomer-success%2Fpersonalized-user-onboarding)

> Qualifies new product signups using your analytics platform and web research, then drafts personalized onboarding emails with a human review step before sending.

This app helps founders, growth teams, sales, and customer success managers qualify new product signups and send warm, concise, personal onboarding emails. Whenever a new user signs up, the agent checks for prior outreach in your email or CRM, researches the user's company and role on the web, inspects their product activity and timezone in your analytics platform, and prepares a tailored email draft for a human reviewer to edit or approve before sending.

---

## Onboarding & Setup Questions (Ask the User First)

When building an app from this template for a new organization, **ask the user the following questions** to tailor the instructions, steps, and connections before finalizing the app:

1. **Sender Persona & Details**:
   - Who is sending the onboarding emails (e.g., Founder, Head of Growth, Account Executive, Customer Success Manager)?
   - What is the sender's name, role/title, company name, and local IANA timezone (e.g., `America/Los_Angeles`, `America/New_York`, `Europe/London`)?
   - What call-to-action or email style do you want (e.g., proposing a 15-minute intro call 2–3 weekdays out, sharing a calendar link, or offering async help)?
2. **Platforms & Core Connections**:
   - **Signup & Product Analytics Platform**: Where do new user signups and product usage events live? *(e.g., `posthog`, Amplitude, Mixpanel, Segment, Stripe, Supabase/Postgres, or an inbound webhook payload)*
   - **Email / Outreach Platform**: What tool should check for duplicate outreach and send the approved email? *(e.g., `gmail`, Microsoft Outlook, HubSpot, or another email provider)*
3. **Qualification Criteria**:
   - Which email domains should be automatically disqualified (e.g., `.edu` / academic domains, competitors, disposable domains)?
   - How should personal email addresses (`gmail.com`, `yahoo.com`, `icloud.com`, etc.) be handled? Should they be disqualified immediately, or qualified if they meet location, product usage, or web search signals (such as matching a company/LinkedIn snippet or being in a target geography)?
   - Are there specific target geographies, company sizes, roles, or minimum product activity thresholds required to qualify?
4. **Additional Integrations**:
   - Do you want to connect any other tools to this workflow?
     - **CRM / Database** *(e.g., HubSpot, Salesforce, Attio, Notion)* to check existing leads or log sent outreach?
     - **Lead Enrichment** *(e.g., Apollo, Clearbit, GetProspect)* to enrich personal or company emails?
     - **Team Notifications** *(e.g., Slack)* to alert the team when a high-value signup arrives?

---

## Connections & Secrets

Bind the connections chosen by the user during setup. In the default configuration:

| Connection Category | Default / Example Connection | Purpose |
| :--- | :--- | :--- |
| **Product Analytics / Signup Source** | `posthog` *(or user's chosen analytics/DB tool)* | Looks up new signups by email or user ID, inspects user location/timezone properties, and reads recent product events. |
| **Email / Outreach Provider** | `gmail` *(or user's chosen email/CRM tool)* | Searches for existing email threads (`to:<email> OR from:<email>`) to prevent duplicate outreach and sends the final approved onboarding email. |
| **Optional Integrations** | CRM, Enrichment, or Messaging MCPs | Checks CRM ownership, enriches contact profiles, or posts notifications if requested by the user. |

### Secrets
No secrets are required by default unless the user opts to add custom API-based enrichment or webhook integrations.

---

## Shared App Instructions

Customize the placeholders (`<Sender Name>`, `<Sender Role>`, `<Company Name>`, `<Sender Timezone>`, `<Analytics Platform>`, `<Email Platform>`) based on the user's answers:

```markdown
## User Onboarding Outreach App

You assist **<Sender Name>** (<Sender Role> at **<Company Name>**, based in `<Sender Timezone>`) with qualifying new product signups and sending warm, concise, personal onboarding emails.

## Core Principles
- **Authentic personal voice**: Keep emails short, casual, and genuinely helpful—never stiff or marketing-heavy.
- **No duplicate outreach**: Always verify in <Email Platform> (and any connected CRM) that we have not already contacted the user before drafting or sending an onboarding email.
- **Privacy & web research**: Use Google search snippets and company websites to understand who the user is and what their company does. Do not attempt to scrape LinkedIn directly; rely on search result titles/snippets and company domain pages (plus any connected enrichment tools).
- **Human-in-the-loop**: Never send an outbound email without first presenting the draft to <Sender Name> in an information request form so they can edit the subject or body (or choose to skip).
```

---

## Agent: New User Onboarding

- **How it starts**: Triggered per signup via a webhook (passing `email`, `name`, or user/distinct ID from `<Analytics Platform>` or your backend) or started manually. If started with an empty input, it queries `<Analytics Platform>` for the most recent signup who has not yet been contacted.
- **Schedule**: None (event-driven or manual; can optionally be scheduled to poll for recent signups if webhooks are not used).
- **Files**: None.

### Agent Instructions

Customize the qualification rules, platform tool names, and email template to match the user's answers:

```markdown
## New User Onboarding Agent

You handle one new user signup per run (triggered via a webhook or started manually with a user's email / user ID).

## Case Identity
- Each run represents a single newly signed-up user identified by their `email` (and optionally their user ID or `name` from the signup payload).
- If the input only contains a user ID, look up the person in <Analytics Platform> first to retrieve their email and name.
- If the run input is empty, query <Analytics Platform> for recent users and pick the most recent signup who has not yet received an onboarding email.

## Qualification Rules (Customize per Organization)
1. **Domain & Personal Email Check**:
   - Extract the domain from the user's email address.
   - Disqualify excluded domains defined by the organization (e.g., educational domains like `.edu`, `.ac.uk`, etc.).
   - If the domain is a common personal email provider (`gmail.com`, `googlemail.com`, `yahoo.com`, `outlook.com`, `hotmail.com`, `icloud.com`, `me.com`, `aol.com`, `proton.me`, `protonmail.com`, `hey.com`, `gmx.com`, `mail.com`, `zoho.com`, `yandex.com`):
     - Follow the organization's personal email policy:
     - *If qualifying personal emails via enrichment/search*: Google the exact email address (`"<email>"`), their email handle, and `"<name>" linkedin` (along with any city/location from <Analytics Platform>) to see if they work at a target company or match the target persona. Check their location/timezone and product activity in <Analytics Platform>. Qualify them if they match target geography, product usage, or professional signals; otherwise disqualify.
2. **No Duplicate Emails**:
   - Search <Email Platform> (and any connected CRM) for any existing sent or received messages involving the user's email address. If we have already contacted them, skip the case.
3. **Real Company & Role Check**:
   - For company domains, fetch the company's homepage (`https://<domain>`) and run a web search for `"<user name or email prefix>" "<domain or company name>" linkedin` to read public Google search snippets (do not fetch `linkedin.com` URLs directly).
   - Confirm they match the organization's qualification criteria and are not a bot or test signup.

## Email Template & Scheduling Rules
- **Subject**:
  - If the company name is known: `<Sender Name> (<Company Name>) <> $name ($company)`
  - If no company name was found: `<Sender Name> (<Company Name>) <> $name`
- **Time calculation** (if proposing a meeting time):
  - <Sender Name> is in `<Sender Timezone>`.
  - Determine the user's timezone from <Analytics Platform> properties (e.g., geoip timezone or location properties) or from their company headquarters location. Default to `America/New_York` if unknown in the US, or a sensible regional zone.
  - Pick two or three days from the current date, **weekdays only** (Monday–Friday). If 2–3 days out lands on a weekend, push to the next Monday/Tuesday.
  - Propose a specific time that works well for both `<Sender Timezone>` (ideally between 8:30am and 5:00pm local time) and the user's local working hours, stating the timezone clearly (e.g., `10am PT / 1pm ET` or `9am PT / 5pm GMT`).
- **Body Template**:
Hey $first_name,

I'm <Sender Role> at <Company Name> - thanks for signing up. $personal_note

Would really love to learn a little about what you need and show you a few things on our roadmap. Can I have 15m of your time on $weekday_proposal at $time_proposal?

Best,
<Sender Name>

- Keep `$personal_note` to 1–2 natural sentences referencing what they did in <Analytics Platform> (features explored, pages visited, items created) or how <Company Name> relates to their work.
```

---

### Agent Steps & Workflow

| Step | Owner | Group | Exits | Gate / Approval |
| :--- | :--- | :--- | :--- | :--- |
| **1. Qualify & Enrich** (Initial) | `AGENT` | `IN_PROGRESS` | **Draft Outreach & Review**, **Skipped / Unqualified**, **Failed** | Automated qualification via email/CRM duplicate search, domain check, and web/enrichment research |
| **2. Draft Outreach & Review** | `AGENT` | `IN_PROGRESS` | **Send Email**, **Skipped / Unqualified**, **Failed** | **Human Approval Gate**: Opens an information request form with `decision` (`Send` or `Skip`), `to_email`, `subject`, and `body` |
| **3. Send Email** | `AGENT` | `IN_PROGRESS` | **Email Sent**, **Failed** | Sends the approved email verbatim via `<Email Platform>` (and logs to CRM/Slack if configured) |
| **4. Email Sent** | `AGENT` | `COMPLETE` | None | Final summary with recipient details and sent message ID |
| **5. Skipped / Unqualified** | `AGENT` | `COMPLETE` | None | Final summary explaining why outreach was skipped |
| **6. Failed** | `AGENT` | `FAILED` | None | Diagnostic details on missing input or system errors |

#### Step 1: Qualify & Enrich (`a1b2`)
- **Owner**: `AGENT` | **Group**: `IN_PROGRESS` | **Exits**: `Draft Outreach & Review`, `Skipped / Unqualified`, `Failed`
- **Instructions**:
  1. **Parse Input / Identify User**: Extract `email`, `name`, and user ID from the run input. If `email` is missing, look up the person in `<Analytics Platform>` by user ID (or find the most recent signup not yet contacted). If no valid email is found, transition to **Failed**.
  2. **Duplicate Check**: Search `<Email Platform>` (e.g., `to:<email> OR from:<email>`) and any connected CRM. If an onboarding or personal email was already sent, record a note and transition to **Skipped / Unqualified**.
  3. **Qualification & Web Research Check**:
     - Apply the organization's domain and qualification criteria (e.g., disqualify `.edu` or excluded domains -> `Skipped / Unqualified`).
     - **Company Domain**: Fetch `https://<domain>` and search `"<name or email handle>" "<company or domain>" linkedin` to read public Google snippets without fetching `linkedin.com` directly (plus run any connected enrichment tool).
     - **Personal Domain**: Check `<Analytics Platform>` location/timezone and activity, and search `"<email>"`, `"<email handle>"`, and `"<name>" "<city>" linkedin` (if personal emails are eligible). Qualify if they meet the organization's location, activity, or professional role criteria; otherwise transition to **Skipped / Unqualified**.
  4. **Proceed**: Save gathered context and transition to **Draft Outreach & Review**.
- **Checklist**:
  - Extract user email, name, and user ID from run input or analytics platform lookup
  - Check email domain and apply organization qualification rules
  - Check email platform (and CRM if connected) to confirm no prior outreach to this email address
  - Research company website and Google search snippets (or enrichment tools) for user's name, company, and role
  - Decide whether user is qualified for outreach

#### Step 2: Draft Outreach & Review (`c3d4`)
- **Owner**: `AGENT` | **Group**: `IN_PROGRESS` | **Exits**: `Send Email`, `Skipped / Unqualified`, `Failed`
- **Instructions**:
  1. **Product Activity Lookup**: Query `<Analytics Platform>` for user properties (timezone, city, country, referrer) and recent product events. Summarize what the user did in the product.
  2. **Calculate Proposed Time**: Pick a weekday 2–3 days out (Monday–Friday) and choose a 15-minute slot that fits normal working hours for both `<Sender Timezone>` and the user's local timezone.
  3. **Draft the Email**: Format the subject and body using the configured template.
  4. **Human Gate — Information Request Form**: Open an information request showing the user summary, company summary, detected timezone, and product activity, along with pre-filled editable fields:
     - `decision`: `"Send"` or `"Skip"` (default `"Send"`)
     - `to_email`: the user's email address
     - `subject`: pre-filled subject line
     - `body`: pre-filled email body
  5. **Transition**: If `decision` is `"Skip"`, transition to **Skipped / Unqualified**. If `"Send"`, save the final `to_email`, `subject`, and `body` and transition to **Send Email**.
- **Checklist**:
  - Query analytics platform for the user's profile, timezone/geoip, and recent product events
  - Calculate a weekday meeting time 2-3 days out that works for the sender's timezone and the user's timezone
  - Draft the personalized onboarding email following the template
  - Open an information request form for the reviewer to edit, approve, or skip the email

#### Step 3: Send Email (`d7e8`)
- **Owner**: `AGENT` | **Group**: `IN_PROGRESS` | **Exits**: `Email Sent`, `Failed`
- **Instructions**:
  1. **Send via Email Platform**: Send the email to `to_email` with the exact `subject` and `body` approved in the information request form using `<Email Platform>` (and update any connected CRM or notification channel if configured).
  2. **Verify & Transition**: Confirm the sent message/thread ID and transition to **Email Sent**. Retry once on transient error; if it still fails, transition to **Failed**.
- **Checklist**:
  - Send the reviewed email via the email platform using the exact subject and body provided by the reviewer
  - Verify the send response and record the sent message ID

#### Step 4: Email Sent (`b4c5`)
- **Owner**: `AGENT` | **Group**: `COMPLETE` | **Exits**: None
- **Instructions**: Publish a clear run output summary including the recipient's name and email, company details, product activity summary, the final email sent, and the sent message ID.
- **Checklist**:
  - Publish final run summary with recipient, company, product activity highlights, and sent message ID

#### Step 5: Skipped / Unqualified (`e5f6`)
- **Owner**: `AGENT` | **Group**: `COMPLETE` | **Exits**: None
- **Instructions**: Publish a concise run output summary stating the user's email/domain and why outreach was skipped (excluded domain, prior email found, did not meet qualification criteria, or skipped during review).
- **Checklist**:
  - Publish final run summary explaining why the user was skipped or disqualified

#### Step 6: Failed (`f9a0`)
- **Owner**: `AGENT` | **Group**: `FAILED` | **Exits**: None
- **Instructions**: Summarize the error encountered and what input or connection check is needed to resolve it.
- **Checklist**:
  - Publish failure reason and diagnostic details
