#!/bin/bash
# Video Launch Kit uninstall helper (Mac). Nothing is deleted permanently: items go to the Trash.
#   uninstall.sh list            show what the kit put on this Mac, with sizes (changes nothing)
#   uninstall.sh trash PATH...   move these paths to the Trash (refuses anything that isn't safe to remove)
#   uninstall.sh trash-work      move your kit work to the Trash: everything in Documents/Video Launch and the
#                                profile's finished/trackers/blog/drafts folders, but never the raw-video folder
PROFILE="$HOME/Documents/Video Launch/launch-profile.md"
KITDIR="$HOME/Library/Application Support/Video Launch"
HFHUB="${HF_HOME:-$HOME/.cache/huggingface}/hub"
PCACHE="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/plugins/cache/video-launch-kit-marketplace"
size() { du -shL "$1" 2>/dev/null | cut -f1; }
key() { grep -m1 "^- $1:" "$PROFILE" 2>/dev/null | sed "s/^- $1:[[:space:]]*//; s/[[:space:]]*(.*$//; s|^~|$HOME|"; }
# Never remove the home folder, standard folders, or the root of a cloud drive; only things inside the home folder.
is_safe() {
  local r="$1" H; H="$(cd "$HOME" && pwd -P)"
  case "$r" in "$H"/*) ;; *) return 1 ;; esac
  case "$r" in
    "$H/Documents"|"$H/Desktop"|"$H/Downloads"|"$H/Movies"|"$H/Pictures"|"$H/Library"|"$H/Library/Application Support"|\
    "$H/Library/Mobile Documents"|"$H/Library/Mobile Documents/com~apple~CloudDocs"|"$H/Library/CloudStorage") return 1 ;;
  esac
  local rel="${r#$H/Library/CloudStorage/}"
  if [ "$rel" != "$r" ]; then  # inside a cloud drive: refuse its root and its top folder (like "My Drive")
    case "$rel" in */*/*) ;; *) return 1 ;; esac
  fi
  return 0
}
show() { if [ -e "$2" ]; then printf "  %-22s %-7s %s\n" "$1" "$(size "$2")" "$2"; fi; }

case "$1" in
list)
  echo "KIT FILES (safe to remove)"
  show "python environment" "$KITDIR"
  for m in "$HFHUB"/models--Systran--faster-whisper-*; do [ -e "$m" ] && show "speech model (shared)" "$m"; done
  echo "YOUR WORK (kept unless you choose to remove it)"
  show "workspace" "$HOME/Documents/Video Launch"
  for k in finished_folder trackers_folder blog_folder drafts_folder leads_file; do
    p="$(key $k)"; case "$p" in ""|"$HOME/Documents/Video Launch"/*) ;; *) show "$k" "$p";; esac
  done
  echo "KEPT (never removed by the kit)"
  p="$(key raw_folder)"; [ -n "$p" ] && show "raw videos" "$p"
  for d in /opt/homebrew/opt/ffmpeg-full /usr/local/opt/ffmpeg-full; do [ -e "$d" ] && show "ffmpeg-full (Homebrew)" "$d"; done
  echo "PLUGIN"
  show "plugin cache" "$PCACHE"
  out="$(claude plugin list 2>/dev/null | grep -A3 "video-launch-kit@")"
  if [ -n "$out" ]; then echo "$out" | sed 's/^/  /'; else echo "  not found through the claude command (if it was uploaded, it's in Customize > Plugins)"; fi
  ;;
trash)
  shift; rc=0
  for p in "$@"; do
    [ -e "$p" ] || { echo "not found (skipped): $p"; continue; }
    r="$(cd "$(dirname "$p")" && pwd -P)/$(basename "$p")"
    if ! is_safe "$r"; then echo "REFUSED (not safe to remove): $p"; rc=1; continue; fi
    if command -v trash >/dev/null 2>&1; then trash "$r" && echo "moved to Trash: $p" || { echo "FAILED: $p"; rc=1; }
    else dest="$HOME/.Trash/$(basename "$r") $(date +%H%M%S)"; mv "$r" "$dest" && echo "moved to Trash: $p" || { echo "FAILED: $p"; rc=1; }; fi
  done
  exit $rc ;;
trash-work)
  W="$HOME/Documents/Video Launch"; RAW="$(key raw_folder)"; RAWR=""
  [ -n "$RAW" ] && [ -e "$RAW" ] && RAWR="$(cd "$RAW" && pwd -P)"
  items=()
  if [ -d "$W" ]; then
    for f in "$W"/* "$W"/.[!.]*; do
      [ -e "$f" ] || continue
      fr="$(cd "$(dirname "$f")" && pwd -P)/$(basename "$f")"
      if [ -n "$RAWR" ] && { [ "$fr" = "$RAWR" ] || [ "${RAWR#$fr/}" != "$RAWR" ]; }; then echo "kept (raw videos): $f"; continue; fi
      items+=("$f")
    done
  fi
  for k in finished_folder trackers_folder blog_folder drafts_folder; do
    p="$(key $k)"; case "$p" in ""|"$W"/*) ;; *) [ -e "$p" ] && items+=("$p");; esac
  done
  [ ${#items[@]} -eq 0 ] && { echo "nothing to remove"; exit 0; }
  exec "$0" trash "${items[@]}" ;;
*) sed -n 2,6p "$0" | sed 's/^# //'; exit 2 ;;
esac
