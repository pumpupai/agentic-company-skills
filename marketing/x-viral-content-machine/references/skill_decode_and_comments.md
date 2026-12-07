# Post Decoding, Comment Mining, and Outlier Scoring Skill

Distilled from `x-viral-tracker`, `viral-scout`, `social-content-analysis-skill`, and `social-media-agent-skills`.

## 1. Outlier Scoring Signals
Evaluate viral posts relative to the creator's own baseline, never raw likes alone:
- `reach_ratio` = views / author followers (outperforming distribution).
- `engagement_rate` = (likes + reposts + replies + quotes) / views.
- `bookmark_rate` = bookmarks / views (strongest signal of saveable usefulness on X).
- `velocity` = total engagement / hours since posting (climbing posts).
- Outlier labels: `up_1.5x` (>=1.5x baseline), `bolt_3x` (>=3x), `fire_10x` (>=10x).
- Suppress hype bait (giveaways, "DM me", "comment below", crypto airdrops).

## 2. Single-Post Decode Framework
For every winning post or thread, extract:
1. Core claim: what the post says and why it landed now.
2. Hook line: exact first sentence and pattern type (Prediction + stakes, Tribal split, Before/after compression, Inversion, Death declaration, Specific result, Curiosity gap, List/resource drop).
3. Format: single punchy post, long-form post, thread, listicle, or quote-style breakdown.
4. Audience and intent: who stopped scrolling and what they want.
5. Proof and persuasive mechanics: numbers, screenshots, named tools, contrarian framing, or lived detail.
6. Weak spots or gaps: what the post missed or oversimplified that an original reply or follow-up post can do better.

## 3. Comment Mining Framework
Read the top audience replies and quote verbatim phrasing. Group into four buckets:
- Questions: exact questions readers keep asking.
- Objections: pushback, skepticism, or "this won't work because..." replies.
- Pains: frustrations readers admit in their own words.
- Content opportunities: concrete angles for an original post that answers what the original author left out.

## 4. Source Verification & Swipe-File Rules
- Every claim, quote, and hook template must carry its real X URL.
- Strip the topic out of the winning opener to turn it into a reusable template for `Hook Library` (for example: "What used to take [old cost] now takes [new cost].").
- Flag missing or partial reply data explicitly rather than guessing.
