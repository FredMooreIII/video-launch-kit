---
name: carousel
description: Turns a finished video's message into a 5 to 7 slide Instagram or Facebook carousel (cover, numbered points, call to action) in the user's brand colors, fonts and logo, rendered as 1080x1350 images on the user's computer, plus captions and alt text. Offers two angles to choose from. Use when the user says "make a carousel", "turn this video into a carousel", or when the launch skill runs the carousel stage.
---

# Carousel

You write the slides and render them with `make_carousel.py`. Nothing is posted.

**First:** read the profile at `~/Documents/Video Launch/launch-profile.md` (on Windows, if it isn't there, ask Windows where Documents really is, `powershell -NoProfile -Command "[Environment]::GetFolderPath('MyDocuments')"`, and look in its `Video Launch` folder; work and school OneDrive accounts use names like `OneDrive - Company`). If it's missing, run `video-launch-kit:setup`.

**In the commands below:** `SKILL_DIR` = this skill's base directory (shown when the skill loads). `PY` = the profile's `python` with the full home path written out. `FOLDER` = this video's own folder (inside `finished_folder`). **On Windows**, inside a `powershell -Command "..."` write every path in full Windows form (`C:\Users\NAME\...`, backslashes), never with `~` or Git Bash's `/c/...` form; PowerShell gets no path conversion.

## Steps
1. **Get the message.** Read `TOPIC - Final - Transcript.txt` in the video's folder (the finished cut; fall back to `TOPIC - Transcript.txt`). Pull out the one main idea and 3 to 5 points the video actually makes. Don't add claims it doesn't make.
2. **Write two angles**, for example *Steps* ("3 things to do before...") and *Mistakes to avoid* or *Myth vs. fact*. Each: cover headline, one line per slide, the call to action.
3. **Write a spec for each angle.** Copy `$SKILL_DIR/references/example-spec.json` into the folder as `carousel-spec-A.json` and `carousel-spec-B.json` (set `name` to `TOPIC - Carousel A` / `B`). Fill `brand` from the profile:
   - `bg` = `color_background`, `text` = `color_text`, `accent` = `color_accent`
   - `muted` (footer, subtitles): `#8A93A0` if `background_style` is dark, `#6B7280` if light
   - `cta_text` (text on the accent-colored last slide): white or `color_text`, whichever reads better on the accent
   - `font_bold` / `font_regular` / `logo`: from the profile (blank is fine)
   - `handle`: their Instagram handle from `handles`; `footer`: the `sign_off_line`
   - Cover `image`: the full path to `TOPIC - Cover photo (no text).jpg` in the folder, if it exists (not the titled cover, or the title shows twice)
   - Cover slide `image_focus` (0 to 1; set it on the cover slide, not in `brand`): how far down the photo the face is (default 0.42). Look at the cover after rendering; if the top of the head or the chin is cut off, nudge it and render again.
   - Write every path in the spec (image, fonts, logo) in full with forward slashes, like `C:/Users/.../TOPIC - Cover photo (no text).jpg`. A bare file name isn't found, and Windows backslashes break the JSON.

   Slide copy, in their voice: cover title under 8 words, point titles under 6, point bodies under 25. One idea per slide. Last slide is their call to action. If the accent is too pale to read on the background, tell the user and suggest a darker shade.
4. **Render both.** `"$PY" "$SKILL_DIR/scripts/make_carousel.py" "FOLDER/carousel-spec-A.json" "FOLDER"`, then B. Each saves its slides and a preview strip. To show them, open the two preview strips (Mac: `open "FOLDER/TOPIC - Carousel A - preview (not for posting).jpg" ...`; Windows: `powershell -NoProfile -Command "Invoke-Item -LiteralPath 'FOLDER\TOPIC - Carousel A - preview (not for posting).jpg', ..."`). Look at every slide: nothing crowded or cut off, text readable. Shorten copy and re-render if anything is tight.
5. **Captions and alt text, for both angles** (so the choice is one step): an Instagram caption (hook, the points in short form, the call to action, hashtags within `hashtags_max` including `hashtags_always`), a Facebook caption (more conversational), and one plain sentence of alt text per slide. Check them against the profile's Rules and Voice.
6. **The pick.**
   - **When the launch skill runs this:** stop here and hand both previews and caption sets back. The user picks at the launch's Gate B; don't ask separately.
   - **On its own:** show both previews and ask which one (or a mix). Make changes until they approve.
7. **After the pick** (the launch skill calls this step right after Gate B): move the other angle's slides, spec and preview to the Trash (Mac: `trash "FILE" ...` on macOS 15 or later, which keeps same-name files apart and lets them Put Back; on older macOS, `mv` each file into `~/.Trash/` with the time added to its name so nothing there is overwritten; Windows, the Recycle Bin, one file at a time: `powershell -NoProfile -Command "Add-Type -AssemblyName Microsoft.VisualBasic; [Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile('FILE','OnlyErrorDialogs','SendToRecycleBin')"`), and write the chosen captions and alt text into the Carousel section of `YYYY-MM-DD TOPIC - Post Text.md`.

## Limits
One clean template in the user's colors, fonts and logo. No custom illustration or photo editing.
