---
name: reply-angle-research
description: >-
  Use when someone wants comment or reply targets on X, Reddit or Hacker News
  with researched angles and draft replies in their own voice, never generic or
  from one-line summaries.
---
# Reply-angle research

Goal: for each post or thread, produce a researched angle plus a reply draft that the person would actually say. Read-only: never post, reply, like, vote, follow or change anything on the person's accounts. Posting happens only after the person's explicit approval, one at a time.

## Inputs
- Platform(s): X, Reddit, Hacker News.
- The person's voice and stances (load their voice skill if one exists, plus humanizer-extended as the last pass) and what they have really done (never invent experience, numbers or anecdotes; mark a gap as [person fills in]).
- Freshness limit (for X, usually under 15 minutes old; for Reddit/HN under ~60 minutes with few comments).
- Already-used targets list (skip threads already suggested or commented on).

## Steps per target
1. Find candidates. Reddit and Hacker News: use the Composio connector first (fall back to WebFetch on reddit .json listings or hn.algolia.com). X: use the X MCP search tools (load x-api-mcp-guide). Prefer targets in the person's niches with an early-reply window: few replies, some momentum, author roughly 2k-100k followers on X. Skip politics, rage-bait, crypto shills and anything the person can't add real value to.
2. Read in full. The whole post, all existing comments or replies, and any linked paper, repo, article or benchmark (open and read it). State only facts verified from the source. If a source could not be opened, say so. Never guess what a source says from the title.
3. Crowd search. What angles do existing comments take? What angles got upvotes or replies in 2-3 comparable recent threads on that platform?
4. Find the gap: an accurate angle nobody has said yet.
5. Fit to the person: pick the stance of theirs that genuinely applies, and say why they would like the angle. If no stance applies, say so and skip.
6. Draft the reply: 1-4 sentences, plain, first person, no links or product plugs unless the post describes the exact problem and then only without a link, no em dashes, no 'it's not X, it's Y', no hashtags, at most one emoji at the end on X, no generic praise or restating the post. Hacker News: substantive and technical, no promotion, no emoji. Reddit: helpful and specific, no asking for upvotes.
7. Output per target: link, age, 2-3 line verified summary, what others already said, the gap angle and why it fits, risk (filters, karma gates, pile-ons), and the draft.

## Delivery
Rank by expected visibility and freshness. Tell the person which to reply to first. Say plainly that nothing was posted. After the person approves specific replies, post one at a time and track the score afterwards, feeding what worked back into step 3.

## Quality bar
Wrong or unread-source claims are the worst failure: a confident reply that misreads the source gets the person downvoted and looks bad. When unsure, skip the target.
