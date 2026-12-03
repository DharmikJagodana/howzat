#!/usr/bin/env bash
# Howzat — plays a random commentary clip for a Claude Code hook event.
# Usage: play.sh <start|done|error|waiting|rain>
#
# Settings (environment variables, all optional):
#   HOWZAT_PACK        sound pack name (default: "default")
#   HOWZAT_PACKS_DIR   where your own packs live (default: ~/.howzat/packs)
#   HOWZAT_VOLUME      0.0–1.0, macOS only (default: 1.0)
#   HOWZAT_COOLDOWN    seconds between repeats of the same event (default: 15)
#   HOWZAT_DRY_RUN=1   print the chosen clip instead of playing it
# Mute: create the file ~/.howzat/muted   (unmute: delete it)

# Drain the hook's JSON input so Claude Code never blocks on us.
cat >/dev/null 2>&1 || true

event="${1:-done}"
case "$event" in
  start|done|error|waiting|rain) ;;
  *) exit 0 ;;
esac

state_dir="${HOME}/.howzat"
[ -f "${state_dir}/muted" ] && exit 0

# Cloud / remote sessions have no speakers.
[ -n "${CLAUDE_CODE_REMOTE:-}" ] && [ -z "${HOWZAT_DRY_RUN:-}" ] && exit 0

# Cooldown so a burst of failing tool calls doesn't sound like a collapse of 9 wickets.
cooldown="${HOWZAT_COOLDOWN:-15}"
mkdir -p "$state_dir" 2>/dev/null
stamp="${state_dir}/.last-${event}"
now=$(date +%s)
if [ -f "$stamp" ]; then
  last=$(cat "$stamp" 2>/dev/null || echo 0)
  if [ $((now - last)) -lt "$cooldown" ]; then exit 0; fi
fi
echo "$now" >"$stamp" 2>/dev/null

# Find the pack: your own packs first, then the ones shipped with the plugin.
script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
plugin_root="${CLAUDE_PLUGIN_ROOT:-$(dirname "$script_dir")}"
pack="${HOWZAT_PACK:-default}"
packs_dir="${HOWZAT_PACKS_DIR:-${state_dir}/packs}"

dir=""
for candidate in "${packs_dir}/${pack}/${event}" "${plugin_root}/sounds/${pack}/${event}" "${plugin_root}/sounds/default/${event}"; do
  if [ -d "$candidate" ] && ls "$candidate"/*.wav >/dev/null 2>&1; then dir="$candidate"; break; fi
done
[ -z "$dir" ] && exit 0

clips=("$dir"/*.wav)
clip="${clips[$((RANDOM % ${#clips[@]}))]}"

if [ -n "${HOWZAT_DRY_RUN:-}" ]; then
  echo "$clip"
  exit 0
fi

volume="${HOWZAT_VOLUME:-1.0}"

play_clip() {
  case "$(uname -s)" in
    Darwin)
      afplay -v "$volume" "$clip"
      ;;
    MINGW*|MSYS*|CYGWIN*)
      win_path="$(cygpath -w "$clip" 2>/dev/null || echo "$clip")"
      powershell.exe -NoProfile -NonInteractive -Command "(New-Object Media.SoundPlayer '$win_path').PlaySync()"
      ;;
    Linux)
      if grep -qi microsoft /proc/version 2>/dev/null && command -v powershell.exe >/dev/null 2>&1; then
        win_path="$(wslpath -w "$clip" 2>/dev/null || echo "$clip")"
        powershell.exe -NoProfile -NonInteractive -Command "(New-Object Media.SoundPlayer '$win_path').PlaySync()"
      elif command -v paplay  >/dev/null 2>&1; then paplay "$clip"
      elif command -v pw-play >/dev/null 2>&1; then pw-play "$clip"
      elif command -v aplay   >/dev/null 2>&1; then aplay -q "$clip"
      elif command -v ffplay  >/dev/null 2>&1; then ffplay -nodisp -autoexit -loglevel quiet "$clip"
      fi
      ;;
  esac
}

# Play in the background so Claude never waits for the commentary to finish.
( play_clip >/dev/null 2>&1 & ) >/dev/null 2>&1
exit 0
