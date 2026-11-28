#!/usr/bin/env python3
"""Starter rough-cut tool for talking-head videos.

Subcommands:
  transcribe  write a timestamped transcript of a raw video
  cut         keep chosen ranges, trim silences, even out audio, optional 9:16 crop and burned-in captions
  burn        burn an existing (corrected) .srt into a video without re-transcribing
  cover       pull a frame and add a title to make a cover or thumbnail
  frames      contact sheet of candidate cover frames, labeled with their times

Needs ffmpeg with captions support (Mac: brew install ffmpeg-full; Windows: winget install --id Gyan.FFmpeg -e -s winget). Transcripts and captions need faster-whisper; covers need Pillow.
Install both into the kit environment (the setup skill does this): pip install pillow faster-whisper tzdata
Paths may start with ~ (your home folder).
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile
import warnings
# faster-whisper's feature extractor trips a harmless numpy warning on some Macs; it alarms users
warnings.filterwarnings("ignore", category=RuntimeWarning, module="faster_whisper")
from pathlib import Path

# Mac: Homebrew's plain ffmpeg can't burn captions or convert HDR, so prefer ffmpeg-full (installed keg-only, off PATH)
for _d in ("/opt/homebrew/opt/ffmpeg-full/bin", "/usr/local/opt/ffmpeg-full/bin"):
    if os.path.isfile(os.path.join(_d, "ffmpeg")):
        os.environ["PATH"] = _d + os.pathsep + os.environ.get("PATH", ""); break

# ---------- helpers ----------
def X(p):
    """Path with ~ expanded (paths in the profile are written with ~)."""
    return Path(str(p)).expanduser()

def run(cmd, cwd=None):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=cwd)
    if r.returncode != 0:
        sys.exit("Command failed: " + " ".join(map(str, cmd)) + "\n" + r.stderr[-2500:])
    return r

def need_ffmpeg():
    for t in ("ffmpeg", "ffprobe"):
        if not shutil.which(t):
            sys.exit(f"{t} not found. Install it (Mac: brew install ffmpeg-full; Windows: winget install --id Gyan.FFmpeg -e -s winget, "
                     "then quit and reopen the Claude app), or say 'check my video launch tools' in Claude.")

def need_captions():
    f = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    if " subtitles " not in f:
        sys.exit("This ffmpeg can't burn in captions (it was built without libass). "
                 "Mac: brew install ffmpeg-full. Windows: winget install --id Gyan.FFmpeg -e -s winget. "
                 "Or say 'check my video launch tools' in Claude.")

def duration(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).stdout.strip())

TONEMAP = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:desat=0,"
           "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")

def hdr_filter(path):
    """iPhones record HDR (HLG) by default; without tone mapping the video and covers look washed out.
    Returns a filter chain to put first, or "" for normal footage."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer",
                        "-of", "csv=p=0", str(path)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.stdout.strip().strip(",") not in ("arib-std-b67", "smpte2084"):
        return ""
    f = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    if " zscale " not in f or " tonemap " not in f:
        print("Note: this is HDR footage and this ffmpeg can't convert it, so colors may look flat. "
              "Tip: on iPhone, Settings > Camera > Record Video > HDR Video off.")
        return ""
    return TONEMAP + ","

def stamp(t, srt=True):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}" if srt else f"{m:02d}:{s:02d}.{ms // 100}"

def whisper_model(name):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("Transcripts and captions need faster-whisper. Say 'check my video launch tools' in Claude, or run: "
                 'KIT_PYTHON -m pip install faster-whisper (KIT_PYTHON = the python in your profile)')
    try:  # hide ctranslate2's "experimental MPS backend" tip; it isn't actionable for users
        import logging, ctranslate2; ctranslate2.set_log_level(logging.ERROR)
    except Exception:
        pass
    return WhisperModel(name, device="cpu", compute_type="int8")

def transcribe_file(path, model):
    segs, _ = whisper_model(model).transcribe(str(path), word_timestamps=True, vad_filter=True)
    out = []
    for s in segs:
        out.append({"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip(),
                    "words": [{"start": round(w.start, 2), "end": round(w.end, 2), "word": w.word.strip()} for w in (s.words or [])]})
    return out

def write_srt(segments, path, max_words=4, max_len=2.5):
    """Short caption chunks (a few words each) read better on phones."""
    chunks, cur = [], []
    words = [w for s in segments for w in s["words"]]
    for w in words:
        ends_sentence = bool(cur) and cur[-1]["word"].rstrip('"\')').endswith((".", "?", "!"))  # start a new caption after a sentence ends
        if cur and (ends_sentence or len(cur) >= max_words or w["start"] - cur[-1]["end"] > 0.6 or w["end"] - cur[0]["start"] > max_len):
            chunks.append(cur); cur = []
        cur.append(w)
    if cur: chunks.append(cur)
    lines = []
    for i, c in enumerate(chunks, 1):
        text = " ".join(x["word"] for x in c).strip()
        lines += [str(i), f"{stamp(c[0]['start'])} --> {stamp(c[-1]['end'])}", text, ""]
    Path(path).write_text("\n".join(lines), encoding="utf-8")
    return len(chunks)

def parse_ranges(s, total):
    if not s:
        return [(0.0, total)]
    out = []
    for part in s.split(","):
        a, b = part.strip().split("-")
        out.append((max(0.0, float(a)), min(total, float(b))))
    return sorted(out)

def find_silences(path, db, min_dur):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", f"silencedetect=noise={db}dB:d={min_dur}", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    return list(zip(starts, ends))

def subtract(keep, silences, pad, min_piece=0.3):
    out = []
    for a, b in keep:
        cur = a
        for s, e in silences:
            s2, e2 = s + pad, e - pad
            if e2 <= s2 or e2 <= cur or s2 >= b:
                continue
            if s2 > cur:
                out.append((cur, s2))
            cur = max(cur, e2)
        if b > cur:
            out.append((cur, b))
    return [(a, b) for a, b in out if b - a >= min_piece]

# ---------- commands ----------
def save_transcript(segs, out, name):
    (out / f"{name} - Transcript.json").write_text(json.dumps(segs, indent=1), encoding="utf-8")
    txt = [f"[{stamp(s['start'], False)} - {stamp(s['end'], False)}]  ({s['start']}-{s['end']})  {s['text']}" for s in segs]
    (out / f"{name} - Transcript.txt").write_text("\n".join(txt), encoding="utf-8")

def cmd_transcribe(a):
    need_ffmpeg()
    src = X(a.input); out = X(a.out); out.mkdir(parents=True, exist_ok=True)
    name = a.name or src.stem
    segs = transcribe_file(src, a.model)
    save_transcript(segs, out, name)
    print(f"Transcript: {out / (name + ' - Transcript.txt')}  ({len(segs)} lines, {duration(src):.1f}s of video)")

def cmd_cut(a):
    need_ffmpeg()
    if a.captions: need_captions()
    src = X(a.input); out = X(a.out); out.mkdir(parents=True, exist_ok=True)
    name = a.name or src.stem
    total = duration(src)
    keep = parse_ranges(a.keep, total)
    ranges = keep if a.no_silence_trim else subtract(keep, find_silences(src, a.silence_db, a.min_silence), a.pad)
    if not ranges:
        sys.exit("Nothing left to keep. Loosen --silence-db or check --keep.")
    parts = []
    for i, (s, e) in enumerate(ranges):
        parts.append(f"[0:v]trim=start={s:.3f}:end={e:.3f},setpts=PTS-STARTPTS[v{i}];"
                     f"[0:a]atrim=start={s:.3f}:end={e:.3f},asetpts=PTS-STARTPTS[a{i}];")
    hdr = hdr_filter(src)
    graph = "".join(parts) + "".join(f"[v{i}][a{i}]" for i in range(len(ranges))) + f"concat=n={len(ranges)}:v=1:a=1[v][a];"
    # --crop-x: where the speaker is across a wide frame (0 = left edge, 0.5 = center, 1 = right edge)
    graph += (f"[v]{hdr}scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920:(iw-1080)*{a.crop_x}:(ih-1920)/2,setsar=1[vo];"
              if a.vertical else f"[v]{hdr}null[vo];")
    graph += "[a]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[ao]"
    clean = out / f"{name} - Rough Cut (no captions).mp4"
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src, "-filter_complex", graph,
         "-map", "[vo]", "-map", "[ao]", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", clean])
    kept = sum(e - s for s, e in ranges)
    (out / f"{name} - Cut list.txt").write_text("\n".join(f"{s:.2f}-{e:.2f}" for s, e in ranges), encoding="utf-8")
    print(f"Cut: {clean}\n  {len(ranges)} pieces kept, {kept:.1f}s of {total:.1f}s")
    if a.captions:
        srt = out / f"{name} - Subtitles.srt"
        segs = transcribe_file(clean, a.model)
        save_transcript(segs, out, f"{name} - Final")  # the finished cut's transcript; no second pass needed
        n = write_srt(segs, srt)
        final = out / f"{name} - Rough Cut.mp4"
        burn_in(clean, srt, final, a.caption_font, a.caption_size)
        print(f"Captioned: {final}\n  {n} caption chunks; SRT saved for YouTube: {srt}\n  Final transcript: {out / (name + ' - Final - Transcript.txt')}")

def burn_in(video, srt, final, font, size):
    """Burn captions into a video. Uses a temp copy named captions.srt so quotes, colons or commas
    in the topic name can't break ffmpeg's filter text."""
    style = (f"FontName={font},FontSize={size},Bold=1,PrimaryColour=&H00FFFFFF,"
             "OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=0,Alignment=2,MarginV=70")
    out = Path(final).resolve().parent
    tmp = out / "captions.srt"
    shutil.copyfile(srt, tmp)
    try:
        run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", Path(video).resolve(),
             "-vf", f"subtitles=captions.srt:force_style='{style}'", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
             "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", Path(final).resolve()], cwd=out)
    finally:
        tmp.unlink(missing_ok=True)

def cmd_burn(a):
    need_ffmpeg()
    need_captions()
    video, srt, final = X(a.input), X(a.srt), X(a.out)
    burn_in(video, srt, final, a.caption_font, a.caption_size)
    print(f"Captioned: {final} (from {srt.name})")

_WARNED = set()
FONT_CANDIDATES = ["/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/Library/Fonts/Arial Bold.ttf",
                   "/System/Library/Fonts/Helvetica.ttc", "C:/Windows/Fonts/arialbd.ttf"]

def load_font(path, size):
    from PIL import ImageFont
    if path and not X(path).exists() and path not in _WARNED:
        _WARNED.add(path); print(f"Font not found: {path} (using the default font)")
    for p in ([path] if path else []) + FONT_CANDIDATES:
        if p and X(p).exists():
            return ImageFont.truetype(str(X(p)), size)
    return ImageFont.load_default()

def wrap(draw, text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= width: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def split_thumbnail(a, src, W, H):
    """Wide thumbnail from vertical footage: blurred backdrop, the speaker on the right, the title on the left."""
    from PIL import Image, ImageDraw, ImageFilter
    s = W / src.width
    bg = src.resize((W, round(src.height * s)), Image.LANCZOS)
    t = int(min(max(bg.height * a.face - H / 2, 0), bg.height - H))
    bg = bg.crop((0, t, W, t + H)).filter(ImageFilter.GaussianBlur(28))
    tint = "black"
    if a.tint:  # brand background color, only if dark enough for white text to read on it
        try:
            from PIL import ImageColor
            r, g, b = ImageColor.getrgb(a.tint)[:3]
            if (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255 < 0.35: tint = a.tint
            else: print(f"Note: {a.tint} is too light behind white text; using a dark tint instead.")
        except ValueError:
            print(f"Note: couldn't read the color {a.tint}; using a dark tint.")
    bg = Image.blend(bg, Image.new("RGB", (W, H), tint), 0.62 if tint != "black" else 0.55)
    pw = int(W * 0.46)
    ps = max(pw / src.width, (H * 1.25) / src.height)  # zoom in a bit so the face fills the panel
    ph = src.resize((round(src.width * ps), round(src.height * ps)), Image.LANCZOS)
    pt = int(min(max(ph.height * a.face - H * 0.45, 0), ph.height - H))
    pl = (ph.width - pw) // 2
    bg.paste(ph.crop((pl, pt, pl + pw, pt + H)), (W - pw, 0))
    d = ImageDraw.Draw(bg)
    d.rectangle([W - pw - 8, 0, W - pw, H], fill=a.accent)
    if a.title:
        font = load_font(a.font, int(H * 0.13))
        tw = W - pw - int(W * 0.1)
        lines = wrap(d, a.title.upper(), font, tw)
        while len(lines) > 4 and font.size > 30:
            font = load_font(a.font, font.size - 6); lines = wrap(d, a.title.upper(), font, tw)
        lh = int(font.size * 1.1); y = (H - lh * len(lines)) // 2
        d.rectangle([W * 0.05, y - lh * 0.5, W * 0.05 + W * 0.1, y - lh * 0.5 + max(6, W // 120)], fill=a.accent)
        for ln in lines:
            d.text((W * 0.05, y), ln, font=font, fill="white"); y += lh
    out = X(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    bg.save(out, quality=92)
    print(f"Cover: {out} ({W}x{H}, split layout for vertical footage)")

def cmd_frames(a):
    """Contact sheet of N evenly spaced frames, each labeled with its time, for picking a cover frame by eye."""
    need_ffmpeg()
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        sys.exit("Needs Pillow. Say 'check my video launch tools' in Claude.")
    src = X(a.input); total = duration(src); n = max(2, a.count)
    times = [round(total * (i + 0.5) / n, 2) for i in range(n)]
    vf = hdr_filter(src)
    tiles = []
    with tempfile.TemporaryDirectory() as td:
        for i, at in enumerate(times):
            fp = Path(td) / f"f{i}.jpg"
            run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", str(at), "-i", src,
                 "-vf", vf + "scale=270:-2", "-frames:v", "1", "-q:v", "3", fp])
            im = Image.open(fp).convert("RGB"); d = ImageDraw.Draw(im)
            d.rectangle((0, 0, 92, 30), fill="black"); d.text((8, 7), f"{at:.1f}s", fill="white")
            tiles.append(im)
    cols = min(n, a.cols); rows = (n + cols - 1) // cols; tw, th = tiles[0].size
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * 8, rows * th + (rows + 1) * 8), "#222")
    for i, im in enumerate(tiles):
        sheet.paste(im, (8 + (i % cols) * (tw + 8), 8 + (i // cols) * (th + 8)))
    out = X(a.out); out.parent.mkdir(parents=True, exist_ok=True); sheet.save(out, quality=88)
    print(f"Frames: {out}  ({n} frames at " + ", ".join(f"{x:.1f}" for x in times) + " s)")

def cmd_cover(a):
    need_ffmpeg()
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        sys.exit("Covers need Pillow. Say 'check my video launch tools' in Claude, or run: "
                 'KIT_PYTHON -m pip install pillow (KIT_PYTHON = the python in your profile)')
    W, H = (int(x) for x in a.size.lower().split("x"))
    with tempfile.TemporaryDirectory() as td:
        frame = Path(td) / "frame.jpg"
        vf = hdr_filter(X(a.input)).rstrip(",")
        run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", str(a.at), "-i", X(a.input)]
            + (["-vf", vf] if vf else []) + ["-frames:v", "1", "-q:v", "2", frame])
        im = Image.open(frame).convert("RGB")
    if W > H and im.height > im.width * 1.2:
        return split_thumbnail(a, im, W, H)
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    # keep the face in frame: --face is how far down the source frame the face sits (0 = top, 1 = bottom)
    left = (im.width - W) // 2
    top = int(min(max(im.height * a.face - H * 0.42, 0), im.height - H))
    im = im.crop((left, top, left + W, top + H))
    if a.title:
        d = ImageDraw.Draw(im, "RGBA")
        band = int(H * 0.36)
        for y in range(band):  # soft dark fade at the bottom so text reads on any frame
            d.line([(0, H - band + y), (W, H - band + y)], fill=(0, 0, 0, int(200 * y / band)))
        font = load_font(a.font, int(W * (0.085 if H > W else 0.07)))
        lines = wrap(d, a.title.upper(), font, W * 0.86)
        lh = int(font.size * 1.12); y = H - int(H * 0.07) - lh * len(lines)
        d.rectangle([W * 0.07, y - lh * 0.45, W * 0.07 + W * 0.16, y - lh * 0.45 + max(6, W // 120)], fill=a.accent)
        for ln in lines:
            d.text((W * 0.07, y), ln, font=font, fill="white"); y += lh
    out = X(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, quality=92)
    print(f"Cover: {out} ({W}x{H})")

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("transcribe"); t.add_argument("input"); t.add_argument("--out", required=True); t.add_argument("--name")
    t.add_argument("--model", default="base", help="whisper model: tiny, base, small (bigger = slower, more accurate)")
    c = sub.add_parser("cut"); c.add_argument("input"); c.add_argument("--out", required=True); c.add_argument("--name")
    c.add_argument("--keep", help='ranges in seconds to keep, e.g. "3.2-18.5,22.0-41.7" (default: whole video)')
    c.add_argument("--silence-db", type=float, default=-35); c.add_argument("--min-silence", type=float, default=0.6)
    c.add_argument("--pad", type=float, default=0.15, help="seconds of breathing room left around each cut")
    c.add_argument("--no-silence-trim", action="store_true"); c.add_argument("--vertical", action="store_true")
    c.add_argument("--captions", action="store_true"); c.add_argument("--model", default="base")
    c.add_argument("--caption-font", default="Arial"); c.add_argument("--caption-size", type=int, default=14)
    c.add_argument("--crop-x", type=float, default=0.5, help="wide footage only: where the speaker is, 0 = left, 0.5 = center, 1 = right")
    b = sub.add_parser("burn"); b.add_argument("input", help="the uncaptioned cut"); b.add_argument("--srt", required=True)
    b.add_argument("--out", required=True); b.add_argument("--caption-font", default="Arial"); b.add_argument("--caption-size", type=int, default=14)
    v = sub.add_parser("cover"); v.add_argument("input"); v.add_argument("--out", required=True)
    v.add_argument("--at", type=float, default=1.0, help="seconds into the video to grab the frame")
    v.add_argument("--size", default="1080x1920"); v.add_argument("--title", default="")
    v.add_argument("--font"); v.add_argument("--accent", default="#F2A541")
    v.add_argument("--tint", help="wide thumbnails from vertical video: brand background color for the blurred side (dark colors only)")
    v.add_argument("--face", type=float, default=0.38, help="how far down the frame the face is, 0-1 (raise if heads get cut off at the bottom)")
    fr = sub.add_parser("frames", help="contact sheet of candidate cover frames, labeled with their times")
    fr.add_argument("input"); fr.add_argument("--out", required=True, help="the .jpg to write")
    fr.add_argument("--count", type=int, default=12); fr.add_argument("--cols", type=int, default=6)
    a = p.parse_args()
    {"transcribe": cmd_transcribe, "cut": cmd_cut, "burn": cmd_burn, "cover": cmd_cover, "frames": cmd_frames}[a.cmd](a)

if __name__ == "__main__":
    main()
