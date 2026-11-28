---
name: rough-cut
description: Edits a talking-head video on the user's Mac or Windows PC with ffmpeg - transcribes it, keeps the best take, trims pauses and dead air, evens out the audio, crops to vertical 9:16, burns in captions, and makes a vertical cover and a YouTube thumbnail in the user's brand colors. No editing app needed. Use when the user says "edit this video", "rough cut", "cut my raw footage", "make a short from this clip", or when the launch skill runs the rough-cut stage.
---

# Rough cut

You edit the video yourself with `rough_cut.py`. Nothing is uploaded or posted.

**First:** read the profile at `~/Documents/Video Launch/launch-profile.md` (on Windows, if it isn't there, ask Windows where Documents really is, `powershell -NoProfile -Command "[Environment]::GetFolderPath('MyDocuments')"`, and look in its `Video Launch` folder; work and school OneDrive accounts use names like `OneDrive - Company`). If it's missing, run `video-launch-kit:setup`.

**In the commands below:**
- `SKILL_DIR` = this skill's base directory (shown when the skill loads). The script is `"$SKILL_DIR/scripts/rough_cut.py"`.
- `PY` = the profile's `python`, written with the full home path (for example `/Users/jamie/Library/Application Support/Video Launch/venv/bin/python` on a Mac, `C:/Users/jamie/AppData/Local/Video Launch/venv/Scripts/python.exe` on Windows); `~` doesn't work inside quotes.
- `OUT` = the video's folder. When the launch skill runs this, it gives you this video's folder. Otherwise make `finished_folder/YYYY-MM-DD TOPIC/` with today's date.
- `MODEL` = the profile's `whisper_model` (default `base`).
- `TOPIC` = a short topic name, letters, numbers, spaces and hyphens only: no apostrophes, quotes or `? : * < > | / \` (they break Windows file names and the open commands) (for example `Nervous Patients`).
- **On Windows**, inside a `powershell -Command "..."` write every path in full Windows form (`C:\Users\NAME\...`, backslashes), never with `~` or Git Bash's `/c/...` form; PowerShell gets no path conversion.
- `FONT` = the profile's `caption_font` (default Arial).

If ffmpeg or a package is missing, the script says so; say "let's fix that" and run the tool check from the setup skill rather than pasting commands at the user.

## Steps
1. **Make sure the file is really on this computer.** Raw videos in iCloud Drive, Google Drive or OneDrive can be cloud-only placeholders. If ffmpeg can't read it, ask the user to open the folder (Finder on a Mac, File Explorer on Windows), right-click the video and choose "Download Now" (iCloud on a Mac), "Always keep on this device" (OneDrive, or iCloud for Windows) or "Available offline" (Google Drive).
2. **Transcribe.** `"$PY" "$SKILL_DIR/scripts/rough_cut.py" transcribe "RAW.mp4" --out "$OUT" --name "TOPIC" --model MODEL`
   Read `TOPIC - Transcript.txt` (the raw take, with timings; never overwrite it). Each line shows its start and end in seconds. If the launch skill already made it, skip this.
3. **Pick what to keep.** The cleanest full take of each line. Drop false starts, repeated takes, "let me start over", and anything before or after the real video. If there's a script, follow it. Write the keep list in seconds: `3.2-18.5,22.0-41.7`.
4. **Cut.** `"$PY" "$SKILL_DIR/scripts/rough_cut.py" cut "RAW.mp4" --out "$OUT" --name "TOPIC" --keep "RANGES" --vertical --captions --model MODEL --caption-font "FONT"`
   Trims silences inside the kept ranges, evens out loudness, makes it 1080x1920 (and fixes iPhone HDR colors), burns in short captions, and also saves an uncaptioned copy and `TOPIC - Subtitles.srt`.
   - Too choppy: try `--pad 0.25` (default 0.15) or `--min-silence 0.9` (default 0.6). Words clipped: try `--silence-db -40` (default -35).
   - Filmed sideways (wide)? The crop keeps the middle. If the speaker is off to one side, set `--crop-x` (0 = left, 1 = right).
5. **Check your work.** The cut step already saved the finished cut's transcript as `TOPIC - Final - Transcript.txt` (if you cut without `--captions`, make it with `... transcribe "$OUT/TOPIC - Rough Cut (no captions).mp4" --out "$OUT" --name "TOPIC - Final" --model MODEL`). Read it: no repeated sentences, nothing cut mid-word, the ending lands. This final transcript is what captions, the carousel and the blog are written from. Speech-to-text can mishear words, especially names and jargon from the user's profession. To fix a word, edit `TOPIC - Subtitles.srt` (only the text lines) and the final transcript, then burn it in again without re-transcribing:
   `"$PY" "$SKILL_DIR/scripts/rough_cut.py" burn "$OUT/TOPIC - Rough Cut (no captions).mp4" --srt "$OUT/TOPIC - Subtitles.srt" --out "$OUT/TOPIC - Rough Cut.mp4" --caption-font "FONT"`
6. **Covers.** Pick a frame where the person looks natural (eyes open, mouth closed or smiling). Don't guess a time: make a contact sheet, `"$PY" "$SKILL_DIR/scripts/rough_cut.py" frames "$OUT/TOPIC - Rough Cut (no captions).mp4" --out "$OUT/frames.jpg"`, look at it, and use the best tile's time for `--at` (run it again with `--count 24` for more choices). Delete `frames.jpg` when the covers are approved. If `font_bold` is blank, leave out `--font` (the default font is used). Make the sizes in the profile's `cover_sizes` (normally both below), with its `color_accent` and `font_bold`:
   - `... cover "$OUT/TOPIC - Rough Cut (no captions).mp4" --at SECONDS --size 1080x1920 --title "SHORT HOOK" --accent "#HEX" --font "FONT_FILE" --out "$OUT/TOPIC - Cover (vertical).jpg"`
   - Same with `--size 1280x720 --tint "COLOR_BACKGROUND" --out "$OUT/TOPIC - YouTube Thumbnail.jpg"` (`--tint` = the profile's `color_background`; it colors the blurred side of the thumbnail and is ignored if it's too light for white text)
   - Also save a clean frame for the carousel: same `--size 1080x1920` with no `--title`, `--out "$OUT/TOPIC - Cover photo (no text).jpg"`.
   Title 3 to 6 words. If a head is cut off, change `--face` (0 to 1, how far down the frame the face is; default 0.38). Vertical footage on a wide thumbnail gets a split layout automatically. Look at every image before showing it.
7. **Hand off for approval** (Gate A when run by the launch skill). Open the covers and show the video in its folder for them. Mac: `open "$OUT/TOPIC - Cover (vertical).jpg" "$OUT/TOPIC - YouTube Thumbnail.jpg"` and `open -R "$OUT/TOPIC - Rough Cut.mp4"`. Windows: `powershell -NoProfile -Command "Invoke-Item -LiteralPath 'OUT\TOPIC - Cover (vertical).jpg','OUT\TOPIC - YouTube Thumbnail.jpg'"` and `powershell -NoProfile -Command "Invoke-Item -LiteralPath 'OUT'"` to open the folder with the video (OUT in full `C:\...` form), and say in plain words how long it is, what you removed, and anything you weren't sure about.

## Files this makes (in `OUT`)
`TOPIC - Rough Cut.mp4` (captions burned in: for Reels, Facebook, TikTok) · `TOPIC - Rough Cut (no captions).mp4` (for YouTube, with the subtitles file) · `TOPIC - Subtitles.srt` · `TOPIC - Transcript.txt` (raw take) · `TOPIC - Final - Transcript.txt` (the finished cut) · `TOPIC - Cover (vertical).jpg` · `TOPIC - YouTube Thumbnail.jpg` · `TOPIC - Cover photo (no text).jpg` · `TOPIC - Cut list.txt` (the kept ranges, for reference)

## Limits
Straight cuts, captions and covers. No b-roll, music, zooms or transitions. Best with vertical footage of one person talking. 4K camera footage works (it's cropped to vertical) but renders a few times slower than phone video; tell the user to expect a minute or two. Say so plainly if the user asks for more.
