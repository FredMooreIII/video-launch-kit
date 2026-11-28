---
name: lead-followup
description: Takes a newly published blog post or video, finds the people on the user's lead or client list it actually fits, and drafts a short personal email to each in the user's voice - drafts only, never sent. Uses a connected Gmail for drafts if there is one, otherwise saves them to a file. Use when the user says "who should get this", "send this to my leads", "draft follow-ups for this post", "update my lead list", "mark who got the follow-up", or when the launch skill runs the follow-up stage.
---

# Lead follow-up

You match one new piece of content to the right people and draft a personal note to each. **You never send anything.**

**First:** read the profile at `~/Documents/Video Launch/launch-profile.md` (on Windows, if it isn't there, ask Windows where Documents really is, `powershell -NoProfile -Command "[Environment]::GetFolderPath('MyDocuments')"`, and look in its `Video Launch` folder; work and school OneDrive accounts use names like `OneDrive - Company`) (profession, audience, voice and writing sample, sign-off, rules, `leads_file`, `drafts_folder`, `followup_cooldown_days`). If it's missing, run `video-launch-kit:setup`.

## The list
A CSV at `leads_file`, one row per person. Starter columns:
`name, email, type, area, interests, stage, last_contacted, notes, do_not_contact`
If `leads_file` is blank or the file is missing, stop and offer to create one from `references/leads-template.csv` (in this skill's base directory) and set `leads_file`. If their list has different columns, work with what's there and say what you're using. Skip any row whose email ends in `@example.com` (starter samples). The list stays on their computer: don't copy it anywhere else or paste it into other tools.

## Steps
1. **Read the content.** For a blog post, read the live page. For a video, read `TOPIC - Final - Transcript.txt` in the video's folder (a YouTube page can't be read). Write one line on who it helps.
2. **Score each person** 0 to 3:
   - 3: it answers something in their notes or interests, or matches their stage exactly
   - 2: same type and area, clearly relevant
   - 1: loosely relevant
   - 0: not relevant, contacted within `followup_cooldown_days` (default 21), or `do_not_contact` is yes
   Show a short table of everyone scored 2 or 3 with one reason each, up to 10 people.
3. **Confirm the list.** The user adds or removes people. (In a launch run this is Gate D.)
4. **Draft each email**, under 120 words, in their voice:
   - First line refers to something real from that person's notes. No generic flattery.
   - One sentence on why this made you think of them.
   - The link.
   - A low-pressure question they can answer in one line.
   - The sign-off and any required disclosures.
   No "hope this finds you well". No pushing for a meeting. Each draft reads differently.
5. **Save drafts.** If a Gmail connector is available, one Gmail draft per person, not sent. Otherwise one file in `drafts_folder`: `YYYY-MM-DD TOPIC - Follow-ups.md` (the video's launch date and topic), a section per person with To, Subject and body.
6. **Report** how many drafts, where they are, who was skipped and why. Remind them to read and send each one themselves.
7. **Log it, with permission.** After they say they sent them, ask "Want me to update your list?" On yes: save a copy next to it named like the list plus `.bak` first (add today's date to the name if a backup already exists, so an earlier one is never overwritten), then set `last_contacted` and add the post's title to `notes` for each person who got one.

## Limits
Simple matching from a spreadsheet. No CRM connection, no automatic sending.
