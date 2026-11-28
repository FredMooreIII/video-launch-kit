#!/bin/bash
# Video Launch Kit: report which tools are installed (Mac). Changes nothing. Windows uses check_tools.ps1.
# Kept out of Documents, which iCloud may sync
VENV="$HOME/Library/Application Support/Video Launch/venv"
ok() { printf "  OK       %s\n" "$1"; }
miss() { printf "  MISSING  %s  ->  %s\n" "$1" "$2"; }

# Homebrew lives in /opt/homebrew (Apple silicon) or /usr/local (Intel); a new install may not be on PATH yet
for d in /opt/homebrew/bin /usr/local/bin; do case ":$PATH:" in *":$d:"*) ;; *) [ -d "$d" ] && PATH="$d:$PATH";; esac; done

echo "Video Launch Kit tool check"
echo "Mac: $(sw_vers -productVersion 2>/dev/null || echo unknown) on $(uname -m)"

if command -v brew >/dev/null 2>&1; then ok "Homebrew"; else miss "Homebrew" "install from https://brew.sh, then run the two \"Next steps\" lines it prints"; fi
# Homebrew's plain ffmpeg lacks the caption (libass) and HDR (zimg) filters; ffmpeg-full has them but stays off PATH
for d in /opt/homebrew/opt/ffmpeg-full/bin /usr/local/opt/ffmpeg-full/bin; do [ -x "$d/ffmpeg" ] && { PATH="$d:$PATH"; break; }; done
if command -v ffmpeg >/dev/null 2>&1; then
  ok "ffmpeg ($(ffmpeg -version | head -1 | awk '{print $3}'), $(command -v ffmpeg))"
  FL=$(ffmpeg -hide_banner -filters 2>/dev/null)
  if echo "$FL" | grep -q " subtitles "; then ok "ffmpeg captions filter"; else miss "ffmpeg captions filter" "brew install ffmpeg-full"; fi
  if echo "$FL" | grep -q " zscale "; then ok "ffmpeg HDR filter"; else miss "ffmpeg HDR filter (iPhone HDR colors)" "brew install ffmpeg-full"; fi
else miss "ffmpeg" "brew install ffmpeg-full"; fi
# On a fresh Mac, /usr/bin/python3 is a placeholder that asks to install Apple's developer tools,
# so actually run it instead of just checking that the command exists.
PYV=$(python3 -c 'import sys; print(sys.version.split()[0])' 2>/dev/null)
if [ -n "$PYV" ]; then ok "python3 ($PYV)"; else miss "python3" "xcode-select --install  (or: brew install python)"; fi

if [ -x "$VENV/bin/python" ]; then
  ok "kit Python environment ($VENV)"
  for pkg in PIL faster_whisper tzdata; do
    if "$VENV/bin/python" -c "import $pkg" >/dev/null 2>&1; then ok "python package $pkg"
    else miss "python package $pkg" "\"$VENV/bin/python\" -m pip install pillow faster-whisper tzdata"; fi
  done
else
  miss "kit Python environment" "python3 -m venv \"$VENV\" && \"$VENV/bin/python\" -m pip install pillow faster-whisper tzdata"
fi

if [ -f "$HOME/Documents/Video Launch/launch-profile.md" ]; then ok "profile"; else miss "profile" "say: set up video launch"; fi
