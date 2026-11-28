---
name: setup
description: First-time setup for the Video Launch Kit. Interviews the user about who they are, their profession and audience, their brand, the voice they want, any rules their industry requires, their platforms and schedule, and which launch stages they want on or off, then saves it all to a profile every other kit skill reads, creates their folders and checks the tools. Use when the user says "set up video launch", "set up the kit", "get started", "change my profile", "update my settings", "check my video launch tools", or when another kit skill finds no profile.
---

# Video Launch Kit setup

Your job is to get to know this person well enough that every caption, carousel, blog post and email the kit writes sounds like them and fits their business. Then save it where the other skills can find it.

**The profile lives at `~/Documents/Video Launch/launch-profile.md`** (on Windows, inside their real Documents folder: the folder `powershell -NoProfile -Command "[Environment]::GetFolderPath('MyDocuments')"` returns, which may be inside OneDrive. Use that folder's `Video Launch` for the profile and every default folder). It is outside the plugin on purpose, so updating or reinstalling the plugin never wipes it. Start from `references/profile-template.md`.

**Mac or Windows.** The kit runs on both. Find out which this is, and on Windows where Documents really is, **before round 1**, because the first save comes right after it. Check with `uname -s` (`Darwin` is a Mac; `MINGW...`, `MSYS...` or a PowerShell prompt is Windows) and record it as `computer:` in the profile. Use that platform's commands everywhere.

## How to run the interview
- Read `references/interview.md` for the questions and why each one matters.
- **Ask in rounds, 3 to 6 numbered questions per message.** Never dump everything at once. Number the questions so they can answer "1. ... 2. ...".
- Questions first in every message. Keep anything else to a line or two.
- Offer a sensible default for anything optional, and accept "skip" or "not sure". Mark skipped items `ASK LATER` in the profile rather than guessing.
- Save the profile after every round, so they can stop and resume ("continue setup").
- If a profile already exists, don't start over: show a short summary and ask which section they want to change.
- **Updating from an older kit:** if the profile's `kit_version` is older than the template's, or it lacks keys the template has, add the missing keys with the template's defaults, ask only about the new ones that matter to them (for example `calendar_app`, `computer`), set `kit_version` to the template's, and say in a line or two what's new. Never overwrite their existing answers.
- Never ask for passwords, API keys or account logins in chat. If a stage needs an account connected, tell them where to connect it themselves.
- Use their answers in your own wording from round 2 on (their name, their profession), so it feels like a conversation, not a form.

## Rounds
1. **About you:** name, profession, business, who they serve, where, what makes them different.
2. **Your brand:** brand name, colors, fonts, logo, website, social handles, the one action they want viewers to take.
3. **Your voice:** tone words, words to use and avoid, a writing sample, emoji and hashtag habits.
4. **Rules:** sign-off line, required disclosures for their industry, things never to say or show.
5. **Platforms and schedule:** where they post, launch time and time zone, spacing, scheduling tool, blog platform, calendar app.
6. **Choose your stages:** walk through each stage in the table below. For each: on, off, or "use my own skill" (then get the exact skill name). Explain each in one line. Default: all on.
7. **Folders:** where raw videos go (recommend a cloud folder so they can save from their phone), and where finished work should go. Defaults under `Video Launch` in their Documents folder (on Windows, written as full `C:/...` paths in the real Documents folder; see the profile template).
8. **Tools:** only for the stages they turned on. Mac: run `bash "SKILL_DIR/scripts/check_tools.sh"`. Windows: run `powershell -NoProfile -ExecutionPolicy Bypass -File "SKILL_DIR/scripts/check_tools.ps1"` (it only reads; the Bypass applies to this one run). SKILL_DIR = this skill's base directory. Walk them through anything missing, one command at a time.

| Stage | Kit skill | Needs |
|---|---|---|
| Rough cut, captions, covers | `video-launch-kit:rough-cut` | ffmpeg (full build), Python packages |
| Carousel | `video-launch-kit:carousel` | Python packages |
| Posting plan and calendar | `video-launch-kit:post-plan` | nothing extra |
| Blog post | `video-launch-kit:blog-post` | nothing extra |
| Lead follow-up drafts | `video-launch-kit:lead-followup` | a lead list (CSV); Gmail connector optional |
| Launch summary | built into `video-launch-kit:launch` | nothing extra |

## Tools (round 8)
The check reports what is installed and changes nothing. Explain each missing item in plain words ("the video tool", "the speech-to-text tool"), not by pasting the output. Fix one thing at a time; they approve each command.

**On a Mac**
- Homebrew: they install it from https://brew.sh (they paste the command from that page into Terminal themselves). On Apple silicon it then prints two "Next steps" lines to run; if those weren't run, `brew` won't be found, so walk them through it.
- ffmpeg: `brew install ffmpeg-full` (not plain `ffmpeg`: Homebrew's plain build can't burn in captions or fix iPhone HDR colors). It's a big install, several minutes. It installs beside any other ffmpeg without replacing it, and the kit's scripts find it on their own.
- Python packages go in a private environment, because recent Macs block installing them system-wide. It lives in Application Support, not Documents: Documents is often synced to iCloud, which would upload thousands of files and can move them off the Mac.
  ```
  python3 -m venv "$HOME/Library/Application Support/Video Launch/venv"
  "$HOME/Library/Application Support/Video Launch/venv/bin/python" -m pip install pillow faster-whisper tzdata
  ```
  Profile `python:` = `/Users/NAME/Library/Application Support/Video Launch/venv/bin/python` (full path, no `~`).
- macOS may ask to allow access to the Documents folder or a cloud folder the first time. Tell them to click Allow.

**On Windows** (`DOCS` = their real Documents folder, see the top of this skill)
- **The first winget install, the user runs themselves.** The first time winget is used it asks them to agree to its source terms ([Y]/[N]), which Claude's shell can't answer, so the command would hang. Ask them to open PowerShell (Start menu, type PowerShell) and paste the first install command there; agreeing to the terms is their call, so never add `--accept-source-agreements` for them. Later winget commands can run from here. Python's installer may also show a Windows permission box ("Do you want to allow this app to make changes?"); tell them to expect it.
- ffmpeg: `winget install --id Gyan.FFmpeg -e -s winget` (`-s winget` skips the Microsoft Store source, the usual cause of the terms prompt; this build includes the HDR and caption filters the kit uses).
- Python: `winget install --id Python.Python.3.12 -e -s winget --scope user` (`--scope user` installs just for them, so a work laptop without admin rights can still do it). The `python` that comes with Windows can be a placeholder that opens the Microsoft Store; the check runs it to tell.
- After installing either one, they must **quit and reopen the Claude app** (and start a new session) so it can find the new tool. Say so every time.
- Python packages, in a private environment in the local app-data folder (not Documents: OneDrive locks and offloads files there, which breaks the environment). Claude runs these in its own shell (Git Bash), exactly as written:
  ```
  py -3 -m venv "$LOCALAPPDATA/Video Launch/venv"
  "$LOCALAPPDATA/Video Launch/venv/Scripts/python.exe" -m pip install pillow faster-whisper tzdata
  ```
  (If the user runs them in PowerShell instead: `py -3 -m venv "$env:LOCALAPPDATA\Video Launch\venv"`, then `& "$env:LOCALAPPDATA\Video Launch\venv\Scripts\python.exe" -m pip install pillow faster-whisper tzdata`. Never wrap the PowerShell form in `powershell -Command "..."` from Git Bash: bash would eat `$env`.)
  If `py` isn't found (some Python installs, like the Microsoft Store one, don't include it), use `python -m venv` instead of `py -3 -m venv`.
  Profile `python:` = `C:/Users/NAME/AppData/Local/Video Launch/venv/Scripts/python.exe` (full path, forward slashes). `tzdata` is required on Windows for calendar times.
- **Work or school PCs** may block things. If PowerShell says the check script "cannot be loaded" (a company policy), check by hand in Git Bash instead: `ffmpeg -version | head -1`, `ffmpeg -hide_banner -filters | grep -E ' (subtitles|zscale) '`, `py -3 --version`, and `"$LOCALAPPDATA/Video Launch/venv/Scripts/python.exe" -c "import PIL, faster_whisper, tzdata"`. If an install needs admin rights they don't have, they ask their IT team; don't look for ways around it.
- If `winget` is missing, they install "App Installer" from the Microsoft Store, or download ffmpeg and Python from their sites; walk them through it.
- Windows may ask whether to allow ffmpeg or Python through the firewall. They can click Cancel; the kit doesn't need network access for those.

**Both:** the first rough cut downloads a speech-to-text model (about 150 MB). Mention it so it isn't a surprise. On Windows that first download may print a warning about "symlinks" or "Developer Mode"; it's harmless.

## Finish
1. Write the full profile and create the folders it names (raw, finished, trackers, blog posts, drafts). Convert the time zone to a name like `America/Chicago`. If lead follow-up is on and they have no list yet, copy `leads-template.csv` from the kit's lead-followup skill (`../lead-followup/references/leads-template.csv` from this skill's base directory) to `leads.csv` in their workspace folder, remove the sample row, set `leads_file` to it, and explain the columns. If they have a list, set `leads_file` to it and check its columns.
2. Show a one-screen summary: who they are, voice in one line, stages on and off, folders. Ask them to confirm or correct.
3. Set `setup_complete:` to today's date.
4. Tell them how to start: drop a video in their raw folder and say "launch this video". Suggest a first test with a 30-second clip.
