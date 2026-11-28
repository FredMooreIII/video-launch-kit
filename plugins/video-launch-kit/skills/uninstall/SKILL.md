---
name: uninstall
description: Removes the Video Launch Kit from this computer - the plugin and its skills, its private Python environment and, if the user wants, their kit work (profile, finished videos, posts, drafts, trackers) - moving files to the Trash or Recycle Bin, never deleting permanently, and keeping raw videos and shared tools unless asked. Use when the user says "uninstall Video Launch Kit", "remove Video Launch Kit", "eject Video Launch Kit", "delete the video launch kit", or "get rid of the video launch kit".
---

# Uninstall the Video Launch Kit

Remove what the kit added, cleanly, with one confirmation. **Nothing is deleted permanently**: files go to the Trash (Mac) or Recycle Bin (Windows), where the user can restore them until they empty it. Touch only what this kit created; never other plugins, skills or apps.

`SKILL_DIR` = this skill's base directory. Mac: `bash "$SKILL_DIR/scripts/uninstall.sh" COMMAND`. Windows: `powershell -NoProfile -ExecutionPolicy Bypass -File "SKILL_DIR/scripts/uninstall.ps1" COMMAND` (full `C:\...` paths inside it). `uname -s` says which (`Darwin` = Mac).

## 1. Show what's there
Run `list`. It changes nothing. Summarize it in plain words, with sizes, in three groups:
- **Kit files:** the plugin, its Python environment, and the speech-to-text model.
- **Your work:** the profile and everything the launches made (finished videos, covers, carousels, blog posts, email drafts, trackers), in `Documents/Video Launch` and any other folders the profile names.
- **Kept no matter what:** the raw-video folder, the lead list if it's their own file, and shared tools (ffmpeg, Python, Homebrew), because other apps may use them.

## 2. One question
Ask, numbered:
1. **Remove the kit, keep my work** (recommended): the plugin and the Python environment. Your profile, videos and posts stay where they are.
2. **Remove the kit and my work**: also moves your profile and everything the launches made to the Trash. Raw videos are kept.
3. **Cancel.**

Also ask, in the same message: "Remove the speech-to-text model too (about 150 MB)? Other apps that transcribe video can use the same file, so say yes only if nothing else of yours does."

For option 2, before moving anything, repeat back exactly which folders go and get a clear yes ("yes, remove my work"). If they want the raw videos or the lead list gone too, they must name them; then confirm those separately.

## 3. Remove, in this order
1. **Python environment:** `trash` with the kit folder from the list (Mac `~/Library/Application Support/Video Launch`, Windows `%LOCALAPPDATA%\Video Launch`).
2. **Speech model** (only if they said yes): `trash` with each `models--Systran--faster-whisper-*` folder from the list.
3. **Their work** (option 2 only): `trash-work`. It skips the raw-video folder by itself.
4. **The plugin, last** (this skill stops working once it's gone, so do everything else first):
   ```
   claude plugin uninstall video-launch-kit@video-launch-kit-marketplace
   claude plugin marketplace remove video-launch-kit-marketplace
   ```
   If the `claude` command isn't found, ask them to type `/plugin uninstall video-launch-kit@video-launch-kit-marketplace`, then `/plugin marketplace remove video-launch-kit-marketplace`. If they installed it by uploading the zip, they remove it in **Customize > Plugins** instead; walk them there.
5. **The plugin's cached copy, very last:** `trash` with the `plugin cache` path from the list (Mac `~/.claude/plugins/cache/video-launch-kit-marketplace`, Windows `%USERPROFILE%\.claude\plugins\cache\video-launch-kit-marketplace`). Claude keeps this copy after an uninstall; it's inactive, but removing it means no kit files are left.

The helper refuses anything that isn't safe to remove (the home folder, Documents, Desktop, a cloud drive's root, anything outside the home folder). If it refuses or fails, say so plainly and stop that item; don't remove it another way.

## 4. Wrap up
Say what went to the Trash or Recycle Bin (they can restore it with Put Back / Restore until they empty it), and what's still there:
- **Kept:** raw videos, the lead list, and shared tools. If they want those gone too, they remove them themselves: Mac `brew uninstall ffmpeg-full`; Windows `winget uninstall --id Gyan.FFmpeg` and, only if nothing else uses it, Python from Settings > Apps.
- **Outside this computer, not touched:** reminders already added to their calendar, Gmail drafts, and anything already posted or published.
- **To use it again:** reinstall the plugin and say "set up video launch".
Then tell them to start a new session (or run `/reload-plugins`) so the kit's skills disappear from the list.
