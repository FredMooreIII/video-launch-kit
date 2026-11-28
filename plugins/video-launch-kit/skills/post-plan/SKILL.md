---
name: post-plan
description: Turns an approved video launch into a posting plan - exactly what to post on each platform, when, with which file, caption, cover and alt text - plus a calendar file with a reminder for every post, for making the YouTube video public, and for publishing the blog. Works with posting by hand or any scheduling tool. Use when the user says "make a posting plan", "what do I post where", "schedule this launch", or when the launch skill runs the posting stage.
---

# Posting plan

You don't post anything. You make posting take a few minutes: everything in one checklist, and a calendar reminder at each time.

**First:** read the profile at `~/Documents/Video Launch/launch-profile.md` (on Windows, if it isn't there, ask Windows where Documents really is, `powershell -NoProfile -Command "[Environment]::GetFolderPath('MyDocuments')"`, and look in its `Video Launch` folder; work and school OneDrive accounts use names like `OneDrive - Company`) (platforms, `time_zone`, `spacing`, `scheduler`, `blog_platform`, `blog_publish_time`, stages). If it's missing, run `video-launch-kit:setup`.

**In the commands below:** `SKILL_DIR` = this skill's base directory (shown when the skill loads). `FOLDER` = this video's own folder (inside `finished_folder`), never `finished_folder` itself. `PY` = the profile's `python` (full path). Use it for the calendar script too: it has the time zone data Windows needs. **On Windows**, inside a `powershell -Command "..."` write every path in full Windows form (`C:\Users\NAME\...`, backslashes), never with `~` or Git Bash's `/c/...` form; PowerShell gets no path conversion.

## Inputs
The video's folder (videos, covers, carousel slides, `YYYY-MM-DD TOPIC - Post Text.md`) and the approved launch date and times (from the launch skill's Gate B, or ask).

## Steps
1. **Write `Posting Plan.md`** in `FOLDER`. One section per platform in the profile, in time order:
   - Time, with the time zone
   - Which file to upload:
     - **YouTube:** `TOPIC - Rough Cut (no captions).mp4`, with `TOPIC - Subtitles.srt` as its subtitles (the captioned file would show captions twice)
     - **Instagram, Facebook, TikTok:** `TOPIC - Rough Cut.mp4` (captions burned in)
     - **Carousel:** the slides in order
   - Cover or thumbnail file, the caption copied exactly from the Post Text file, and alt text
   - Short platform tips:
     - **YouTube, do this today:** upload in YouTube Studio as **Unlisted** (not Scheduled: a scheduled video can't be embedded in the blog yet). Add the thumbnail under Details (a vertical video under 3 minutes is a Short, and YouTube may not offer a thumbnail upload for it; if not, skip it, or pick a cover frame in the YouTube app), and the subtitles under Subtitles > Add language > Upload file > choose `TOPIC - Subtitles.srt`. Copy the video link and paste it to Claude, so the blog post can embed it. At launch time, change Visibility to **Public** (there's a calendar reminder).
     - **Instagram and Facebook:** Meta Business Suite can schedule both ahead of time. Pick the cover for reels; alt text is under Advanced settings.
     - **Other platforms:** the user's scheduler, or post at the time.
   - If the profile names a `scheduler`, write the steps for that tool instead of Meta Business Suite.
2. **Make the calendar file.** Convert every time to 24-hour `YYYY-MM-DD HH:MM` in the profile's `time_zone` (for example "7:00 PM" becomes `19:00`). Write `FOLDER/events.json` (give every event a different title), a list like:
   ```json
   [{"title": "Make YouTube video public", "start": "2026-12-08 19:00", "minutes": 10, "description": "YouTube Studio > Content > Visibility > Public"},
    {"title": "Post Instagram reel", "start": "2026-12-08 19:00", "minutes": 15, "description": "File: ...\nCaption: ..."}]
   ```
   Include one event per post and, if YouTube is one of their platforms, one to make the YouTube video public at launch. If blog is on, add **"Publish blog post"** on launch day at `blog_publish_time` (default 08:00) with: "Paste the HTML into your site and publish. Check the video plays first and no [VIDEO LINK] is left in the post. Then tell Claude: pick up the video launch where we left off." If blog is off but lead follow-up is on, put "Then tell Claude: pick up the video launch where we left off" in the make-public event instead (or in the first post's event if there's no YouTube). Then run:
   `"$PY" "$SKILL_DIR/scripts/make_ics.py" "FOLDER/events.json" "FOLDER/Posting Plan.ics" --tz "TIME_ZONE" --id "FOLDER_NAME"`
   (`--id` = the video folder's name the first time; record it in the tracker as `Calendar id:` and reuse that same value on every re-make, even after a date change renames the folder. It lets a re-made calendar update the same reminders instead of adding duplicates. If the schedule changes, re-make the file and open it again.)
   `time_zone` must be a name like `America/Chicago`. Each event gets a reminder 15 minutes before.
3. **Show the plan** in a short table (platform, time, file). Get the reminders onto the calendar in the profile's `calendar_app`:
   - **apple** (Mac): `open "FOLDER/Posting Plan.ics"` adds it to Calendar after they click OK.
   - **outlook**: Mac: `open "FOLDER/Posting Plan.ics"`; Windows: `powershell -NoProfile -Command "Invoke-Item -LiteralPath 'FOLDER\Posting Plan.ics'"`. On Windows this may open the new Outlook and ask them to sign in; that's expected.
   - **google**: don't open the file (it would land in the wrong app). Open the folder instead (Mac: `open "FOLDER"`; Windows: `powershell -NoProfile -Command "Invoke-Item -LiteralPath 'FOLDER'"`) and walk them through calendar.google.com > Settings (gear) > Import & export > Import > choose `Posting Plan.ics`. **Google ignores a file's own reminders**, so the events arrive without the pop-up; tell them to set a default notification on that calendar (Settings > their calendar > Event notifications) or add one to each event. If a Google Calendar connector is connected here, offer instead to create the events directly, after they approve the list, with a notification on each.
   - **other** or blank: open the file as for Outlook and tell them to import it into their calendar app; check the times look right.
   Whatever the app, confirm the launch-day "come back" reminder made it in, because that's how the launch gets finished.

If the user has their own scheduling skill set in the profile, the launch skill calls that instead.
