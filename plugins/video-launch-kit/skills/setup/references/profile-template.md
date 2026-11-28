# Launch profile

kit_version: 2.0.0
setup_complete:

## About you
- name_on_posts:
- profession:
- business_name:
- audience: (who you're trying to reach)
- area: (city or region, or "anywhere")
- what_makes_you_different:
- video_topics:

## Brand
- brand_name:
- color_background: (hex)
- color_accent: (hex)
- color_text: (hex)
- background_style: dark or light
- font_bold: (full path to the font file, or blank for the default)
- font_regular: (full path to the font file, or blank for the default)
- logo: (path to PNG, or blank)
- website:
- handles: (platform: handle, one per line; Instagram is used on carousels)
- call_to_action: (what viewers should do)
- call_to_action_link:

## Voice
- tone_words:
- always_use:
- never_use:
- writing_sample: |
    (their own words, pasted)
- emojis: none, few, or lots
- hashtags_max:
- hashtags_always:
- reading_level: plain or technical

## Rules (checked on every caption before anything is scheduled)
- sign_off_line:
- required_disclosures:
- never_say_or_show:
- style_rules: (for example: no long dashes, no all caps)
- compliance_note: (anything to double-check with their company or association)

## Platforms and schedule
- platforms:
- launch_day_and_time: (default for a new video)
- time_zone: (a name like America/Chicago; convert what the user says, e.g. Central = America/Chicago)
- spacing: (for example: reel 12:00, carousel 1:00)
- scheduler: (tool they use, or "by hand")
- calendar_app: (apple, outlook, google, or other)
- blog_platform: (or "none")
- blog_publish_time: 08:00 (launch-day reminder to publish the blog post)

## Stages (on, off, or the name of their own skill)
- rough_cut: on
- carousel: on
- post_plan: on
- blog_post: on
- lead_followup: on
- launch_summary: on

## Folders
(Mac: `~/...` is fine. Windows: write every folder as a full path with forward slashes inside the real Documents folder, for example `C:/Users/NAME/OneDrive - Company/Documents/Video Launch/Finished`; never `~` or `/c/...`, because on Windows `~/Documents` can be a different, hidden-from-view folder.)
- workspace: ~/Documents/Video Launch
- raw_folder:
- finished_folder: ~/Documents/Video Launch/Finished
- trackers_folder: ~/Documents/Video Launch/Trackers
- blog_folder: ~/Documents/Video Launch/Blog Posts
- drafts_folder: ~/Documents/Video Launch/Email Drafts
- leads_file:
- followup_cooldown_days: 21 (don't email the same person more often than this)

## Tools
- computer: (mac or windows)
- python: (full path, no ~. Mac: /Users/NAME/Library/Application Support/Video Launch/venv/bin/python  Windows: C:/Users/NAME/AppData/Local/Video Launch/venv/Scripts/python.exe)
- ffmpeg: (ok or missing)
- whisper_model: base
- caption_font: Arial (a font installed on this computer)
- cover_sizes: 1080x1920 vertical cover, 1280x720 YouTube thumbnail
