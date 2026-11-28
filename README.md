# Video Launch Kit, a plugin for Claude

Film one video. Claude edits it, writes everything that goes with it, and plans the launch. You approve each step.

**One raw video in:**
- Rough cut with captions, a vertical cover and a YouTube thumbnail
- A 5 to 7 slide carousel in your brand colors
- Captions for every platform you use
- A posting plan with calendar reminders
- A blog post in your voice
- Follow-up email drafts for your leads

It starts with a short interview about you, your brand and your voice, so everything sounds like you. Every stage is optional. **Nothing is posted, published or sent without your approval.**

Works on **Mac** and **Windows**, in the Claude desktop app's **Code** tab (needs a paid Claude plan that includes Claude Code).

---

## Install (2 minutes)

**Easiest:** open the Claude desktop app, go to the **Code** tab, start a session in any folder, and paste this:

> Install the Claude plugin marketplace FredMooreIII/video-launch-kit and the video-launch-kit plugin from it, using the claude plugin commands.

Claude runs the install for you. Then type `/reload-plugins` (or quit and reopen the app) and say:

> **set up video launch**

**Or type it yourself** in the Code tab:

```
/plugin marketplace add FredMooreIII/video-launch-kit
/plugin install video-launch-kit@video-launch-kit-marketplace
/reload-plugins
```

**Or in a terminal:**

```
claude plugin marketplace add FredMooreIII/video-launch-kit
claude plugin install video-launch-kit@video-launch-kit-marketplace
```

## First run

1. Say **"set up video launch."** Claude interviews you (about 15 minutes) and helps install the free tools it needs (ffmpeg and a few Python packages). Expect one or two steps where you paste a command it gives you into Terminal (Mac) or PowerShell (Windows).
2. Put a short test video (30 to 60 seconds) in the raw-video folder you picked.
3. Say **"launch this video."**

The full setup guide (6 pages, Mac and Windows) is in [docs/Video Launch Kit Setup Guide.pdf](docs/Video%20Launch%20Kit%20Setup%20Guide.pdf).

## Updating

```
/plugin marketplace update video-launch-kit-marketplace
```

Then `/reload-plugins`. Your settings live outside the plugin (in `Documents/Video Launch/launch-profile.md`), so updates never touch them.

## Uninstall

Say **"uninstall Video Launch Kit."** Claude lists what the kit added, asks whether to keep your work (profile, videos, posts), moves files to the Trash or Recycle Bin (nothing is deleted permanently), and removes the plugin last. Raw videos and shared tools like ffmpeg are kept.

## Good to know

- **Check what it writes.** Claude and speech-to-text can get things wrong. Read every caption, post and email before it goes out.
- **Your industry's rules are yours.** The kit adds the disclosures you give it, but it isn't legal or compliance advice.
- **Your lead list is a file on your computer.** Claude reads it during a launch to pick who gets a follow-up; the kit doesn't send it anywhere else. Emails are drafts only.

## License

Free to use and share, as is, with no warranty. See [LICENSE.txt](LICENSE.txt). An independent plugin, not made, endorsed or supported by Anthropic.
