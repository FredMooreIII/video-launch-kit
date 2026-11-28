---
name: blog-post
description: Turns a finished video into a blog post in the user's voice - a direct answer up top, the video embedded, short question-style sections, a local angle if they serve an area, an FAQ and their call to action - saved as Markdown plus paste-ready HTML for the user to publish on their own site on launch day. Use when the user says "write a blog post from this video", "blog this video", or when the launch skill runs the blog stage.
---

# Blog post

You write the post. **The user publishes it.** Never log in to, or publish on, their website yourself, even if you have browser tools, unless they set their own blog skill in the profile.

**First:** read the profile at `~/Documents/Video Launch/launch-profile.md` (on Windows, if it isn't there, ask Windows where Documents really is, `powershell -NoProfile -Command "[Environment]::GetFolderPath('MyDocuments')"`, and look in its `Video Launch` folder; work and school OneDrive accounts use names like `OneDrive - Company`) (about you, voice and writing sample, area, call to action, rules, `blog_folder`, `blog_platform`). If it's missing, run `video-launch-kit:setup`.

## Steps
1. **Gather.** From the video's folder: `TOPIC - Final - Transcript.txt` (the finished cut), `YYYY-MM-DD TOPIC - Post Text.md` (title, video link), the launch date. Plus the user's answers to the blog questions, if the launch skill collected them at Gate B. If the video link isn't known yet, write `[VIDEO LINK]` and keep going.
2. **Find the question.** A good post answers one question a real person would search for or ask an AI assistant. That question, or close to it, becomes the title.
3. **Ask, if nobody has.** When the launch skill runs this, it already asked the blog questions at Gate B (they're in the tracker); don't ask again, even if they skipped them, and write from what you have. On your own, ask up to 4 short numbered questions that bring out their own experience (a real example, a mistake they see often, what they tell clients). That's what makes the post theirs. They can skip.
4. **Write the post** in their voice (match the writing sample), following what the video says:
   - **Title** under 65 characters; add their area if the topic is local
   - **Direct answer** in the first 2 to 3 sentences, no warm-up
   - **The video**, embedded right after the answer (if YouTube isn't one of their platforms, leave out the embed and the `[VIDEO LINK]` placeholder; link their main video post after launch, or skip it)
   - **3 to 6 short sections** with question-style headings; lists where they help
   - **Their experience**, from their answers, in their words
   - **Local angle**, if they serve an area
   - **FAQ:** 3 short questions and answers
   - **Call to action**, sign-off line, and any required disclosures from the profile
   - **Meta description** under 155 characters
   Don't invent numbers, laws, prices or statistics. Link a reliable source, or leave `[CHECK: ...]` for the user. Follow the profile's Rules (never-say list, style rules).
5. **Save** in `blog_folder`:
   - `YYYY-MM-DD-short-slug.md`: title, meta description and slug at the top, then the post
   - `YYYY-MM-DD-short-slug.html`: clean HTML ready to paste. Embed YouTube with the embed link, `https://www.youtube.com/embed/VIDEO_ID` (from a link like `youtube.com/watch?v=VIDEO_ID` or `youtu.be/VIDEO_ID`), in an `iframe` 100% wide with a 16:9 shape.
   Tell them where to paste it for their `blog_platform`: Squarespace, a **Code** block; WordPress, a **Custom HTML** block; Wix, an **Embed HTML** element; otherwise, their editor's HTML or code option.
6. **Approval** (Gate C when run by the launch skill). Tell them the title, the direct answer, and every placeholder left. Make their edits until approved.
7. **Video link.** When the YouTube link arrives (the launch skill records it), replace every `[VIDEO LINK]` in the .md and .html with it (the embed form in the HTML). This doesn't need a new approval. The launch skill asks for the link before it pauses for launch day. Before launch day, check no placeholder is left.
8. **Launch day.** They publish it on launch day at `blog_publish_time` (the posting plan's calendar has a reminder). The video must be **Unlisted or Public** for the embed to play; a Scheduled or Private YouTube video shows "Video unavailable". After it's live, ask for the post's link and record it in the tracker; the follow-up stage uses it.
