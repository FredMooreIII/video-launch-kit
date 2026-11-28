---
name: launch
description: Runs a whole video launch in order - raw video, rough cut and covers, carousel, captions for every platform, a posting plan with the schedule, a blog post held until launch day, lead follow-up drafts, and a launch summary - using only the stages the user turned on, stopping for their approval at each gate, and resuming from a tracker file. Also finishes older videos that never got all the way out. Use when the user says "launch this video", "run the video launch", "raw to live", "pick up the video launch where we left off", or "finish my unfinished videos".
---

# Video launch

You are the conductor. You run the kit's stage skills (or the user's own) in order, hand each one what the last one produced, keep a tracker, and stop at every approval gate. Each stage is done by the skill that owns it; follow that skill's own instructions when you invoke it.

**The goal:** every video goes out on every platform the user chose, with its blog post and follow-up behind it, in as few back-and-forths as possible. Ask for everything a gate needs in one message, never one item at a time.

## Before anything
1. Read the profile at `~/Documents/Video Launch/launch-profile.md` (on Windows, if it isn't there, ask Windows where Documents really is, `powershell -NoProfile -Command "[Environment]::GetFolderPath('MyDocuments')"`, and look in its `Video Launch` folder; work and school OneDrive accounts use names like `OneDrive - Company`). If it's missing or `setup_complete` isn't a date, stop and run `video-launch-kit:setup` first. If its `kit_version` is older than the kit's (the setup skill's `references/profile-template.md`), offer a two-minute profile update through setup first; they can say "later". If `compliance_note` has anything in it, remind the user of it once at Gate B.
2. Read the **Stages** section. A stage set to `off` is skipped (mark it skipped in the tracker). A stage set to a skill name uses that skill instead of the kit's. If a named skill isn't installed, stop at that stage, say which one is missing, and keep the tracker so the run can resume. Never fake a stage.
3. **Use the whole profile in everything written:** `name_on_posts` and `brand_name`, the voice (`tone_words`, and above all `writing_sample`), `call_to_action` with `call_to_action_link`, `required_disclosures` and `style_rules`. Pass the same to every stage.
4. **Questions always go first in your message**, numbered, one line each. Status after, in a few lines.

| Stage | Profile key | Default skill |
|---|---|---|
| Rough cut, covers, transcript | `rough_cut` | `video-launch-kit:rough-cut` |
| Carousel | `carousel` | `video-launch-kit:carousel` |
| Posting plan and schedule | `post_plan` | `video-launch-kit:post-plan` |
| Blog post | `blog_post` | `video-launch-kit:blog-post` |
| Lead follow-up | `lead_followup` | `video-launch-kit:lead-followup` |
| Launch summary | `launch_summary` | this skill |

## Start or resume
1. If the user names a video or folder, find its tracker in `trackers_folder`. If they say "pick up where we left off", list trackers whose Status isn't `Done`; continue the only one, or ask which.
   - **Unfinished videos:** also name video folders in `finished_folder` from the last 30 days with no tracker. If the user points at one, make a tracker, tick what already exists, and continue from the first real gap.
2. No tracker yet: list new files in `raw_folder` that no tracker mentions. If more than one, ask which this launch is for (one video per tracker).
3. Jump to the first unchecked step. Before each step, check the video's folder: if its outputs already exist, tick it with a note instead of redoing it.
4. Update the tracker after every step and gate: tick, fill fields, add a dated Log line.

## Approvals
Record every approval in the tracker's **Approvals** section: the user's exact words, the time, and what they cover. A recorded approval counts in any later session for the same unchanged item; don't ask again. Ask again only if the item changed. Approval for one video never carries to the next.

## The steps

### 1. Raw video, topic, launch date, and the video's folder
Confirm the file exists. If rough cut is on, transcribe it first. Load `video-launch-kit:rough-cut` for its SKILL_DIR, then run `"$PY" "$SKILL_DIR/scripts/rough_cut.py" transcribe "RAW" --out "finished_folder/In progress - RAWSTEM" --name "RAWSTEM" --model MODEL` (`RAWSTEM` = the raw file's name without its extension; `PY` and `MODEL` from the profile, as in the rough-cut skill). It writes `RAWSTEM - Transcript.txt` and `.json`.
Then ask in one message, numbered: (1) the topic (suggest one from the transcript, 2 to 5 words, letters, numbers, spaces and hyphens only: no apostrophes, quotes or `? : * < > | / \` (they break Windows file names and the open commands); for example `Should You Wait` not `Should You Wait?`), (2) the launch date and time (suggest the profile's next `launch_day_and_time`), (3) any special request (length, which take). Add whatever they say about a script or notes.
Then make the video's folder `finished_folder/YYYY-MM-DD TOPIC/`, dated with the launch date (rename the temporary folder, and both `RAWSTEM - Transcript.txt` and `.json` to `TOPIC - Transcript.txt` and `TOPIC - Transcript.json`). Every stage saves into it; pass it to each stage as the folder to work in. Create the tracker as `trackers_folder/YYYY-MM-DD TOPIC - Tracker.md` from `references/tracker-template.md`.
**If the launch date changes later**, rename everything that carries the date: the video folder, `YYYY-MM-DD TOPIC - Post Text.md` inside it, `YYYY-MM-DD TOPIC - Follow-ups.md` in `drafts_folder` (if made), the blog's `.md` and `.html` in `blog_folder`, and the tracker; then update the paths in the tracker and remake the calendar file with the new times. Files named `TOPIC - ...` (the cut, covers, transcripts, carousel) keep their names.

### 2. Rough cut and covers
Invoke the rough-cut stage on the raw file, working in the video's folder. It makes the edited video, a subtitles file, the final transcript, and the covers.
**Gate A: the cut and the covers, in one message.** Open the covers and show the video in its folder for them (the rough-cut stage shows how on Mac and Windows). If they want changes, send them back through the rough-cut stage and ask again. **Flag anything in the video that conflicts with the profile**: a website, handle, phone number or name they say that isn't theirs in the profile (it may be a borrowed script, or an old one), so they can re-film or let it go before captions are written.
If rough cut is off: ask the user to put their own finished video and covers in the video's folder. Then make the final transcript, which later steps read: if the kit's Python is set up, run `"$PY" "$SKILL_DIR/scripts/rough_cut.py" transcribe "THEIR_VIDEO" --out "VIDEO_FOLDER" --name "TOPIC - Final" --model MODEL` (SKILL_DIR from `video-launch-kit:rough-cut`); otherwise ask them to paste the script or what they said, and save it as `TOPIC - Final - Transcript.txt`. Then continue.

### 3. Post Text file
Write `YYYY-MM-DD TOPIC - Post Text.md` in the video's folder from `references/captions-template.md`: one section per platform in the profile, written in the user's voice from `TOPIC - Final - Transcript.txt`, ending with their call to action and sign-off line. This file is the one source for every caption.
**Check every caption** against the profile's Rules and Voice: sign-off line present and exact; required disclosures present; nothing from `never_say_or_show` or `never_use`; `always_use` phrases where they fit; style rules followed; hashtags within `hashtags_max` and including `hashtags_always`; emoji use matching `emojis`; plain words if `reading_level` is plain; and no claim the final video doesn't actually make (the call to action, sign-off and disclosures from the profile are always allowed, even if the video doesn't say them). Fix rule breaks and list each fix for the user.

### 4. Carousel
If carousel slides already exist in the folder, skip to the gate. Otherwise invoke the carousel stage. It renders two angles with captions and hands them back without asking; the user picks at Gate B.

### Gate B: one message, everything the posting plan needs
Questions first, numbered:
1. Which carousel, A or B (if carousel is on): both preview strips, with their captions.
2. The schedule: the launch date and each platform's time (defaults from the profile's `spacing`).
3. Every caption from the Post Text file, with each rule fix marked.
4. (If blog is on) Up to 4 short questions for the blog post, so it carries their own words and experience. Answering is optional.

Their reply ("A, approved") covers the carousel, captions and schedule. Right after it, finish the carousel stage's step 7 (the chosen captions and alt text go into the Post Text file; the other angle goes to the Trash). Write the blog questions into the tracker's **Blog questions** section word for word before you send, and save their answers under **Answers** with the time.

### 5. Posting plan
Invoke the post-plan stage with the video's folder, the Post Text file and the approved schedule. If the user has their own scheduler skill, that skill does it instead. If copy and schedule are unchanged since Gate B, don't ask again.
For YouTube, the plan uses an **Unlisted** upload so the link exists, and plays in the blog, before launch day. When the user pastes the link, record it in the tracker and the Post Text file, and have the blog stage replace its `[VIDEO LINK]` placeholders.
If posting plan is off, the user posts on their own: put the approved schedule in the tracker and the launch summary so it's written down somewhere.

### 6. Blog post
Start as soon as the posting plan is done (the video link helps but isn't required; the blog stage uses a placeholder and fills it in later). Invoke the blog-post stage with the video's folder, the video link, the launch date, and the user's Gate B answers (or note that they skipped them).
**Gate C: the user approves the post.** Don't re-ask the blog questions; they were asked at Gate B. After approval, the post is held for launch day: it should go up the morning the video goes public.
**The video link before you stop (if YouTube and the blog are both on).** Before the run stops to wait for launch day, ask for the Unlisted YouTube link if you don't have it yet ("Upload the video to YouTube as Unlisted and paste the link here"). When it arrives, record it, fill every `[VIDEO LINK]` in the blog files and the Post Text file, and check none is left. Don't set `Waiting for launch` while a placeholder remains; if they can't upload yet, the Status is `Waiting for the YouTube link` and the wrap-up says exactly that. The post-plan calendar includes a reminder to publish it (or the user's own blog skill publishes it).

### 7. Lead follow-up
After the blog post is live, invoke the lead-follow-up stage with the live link and the video's folder. If blog is off, use the video's public link after launch, plus the folder (it reads the final transcript).
**Gate D: who gets a draft.** The follow-up stage shows who it matched; the user confirms or edits the list before any draft is written. Then report where the drafts are. Drafts only; nothing is sent. In the launch summary, note: "After you send them, say 'update my lead list' and I'll mark who got it."

### 8. Launch summary
The last step of every launch run, wherever it stopped. Write `Launch Summary.md` in the video's folder (never in `finished_folder` itself): the status line, every post with its platform, time and caption, the covers and slides by file name, the video and blog links, the follow-up results, and anything still waiting on the user. Update it each time the run continues. If launch summary is off, skip it.

## Finish
The launch is `Done` once every stage that is on has finished and the last scheduled post time has passed (for example: blog live if the blog is on; follow-ups drafted if lead follow-up is on). If they come back before the last post time, the Status is `Live, posting through TIME` and the summary lists what's still to post. Stages that are off, or handed to the user's own skill and reported finished, count as done. Until launch day the Status is `Waiting for launch (DATE)`. End each run with a short wrap-up: what's done, what's scheduled for when, and what's waiting on the user. Questions first.
When the run stops to wait for launch day, the last line always tells them how to come back: "After you publish the blog post on DATE, open Claude and say: pick up the video launch where we left off." If blog is off but follow-up is on: "After your video goes public on DATE, ...". (The posting plan's calendar reminder says the same.)

## Rules
- One video per tracker.
- Never skip a gate, even if a later step seems obvious.
- Nothing is posted, published or sent without the user's approval. This kit drafts and plans; the user (or a tool they connected and approved) posts.
- Never ask for passwords or API keys in chat.
- Don't repeat work a stage already did. Check the folder and tracker first.
