#!/usr/bin/env bash
# Regenerates the robot-voice placeholder pack in sounds/default from tools/lines.txt.
# Needs: espeak-ng, ffmpeg. You only need this if you change the lines —
# for the real thing, record your own voice (see RECORDING.md).
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

grep -v '^#' "$root/tools/lines.txt" | while IFS='|' read -r event name line crowd; do
  [ -z "$event" ] && continue
  out="$root/sounds/default/$event/$name.wav"
  mkdir -p "$(dirname "$out")"
  espeak-ng -v en+m3 -s 150 -p 60 -a 180 -w "$tmp/voice.wav" "$line"
  if [ "${crowd:-}" = "crowd" ]; then
    dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$tmp/voice.wav")
    total=$(awk -v d="$dur" 'BEGIN{printf "%.2f", d+1.2}')
    fadeout=$(awk -v t="$total" 'BEGIN{printf "%.2f", t-0.8}')
    # Stadium roar: filtered pink noise that swells in and fades out under the voice.
    ffmpeg -nostdin -loglevel error -y \
      -f lavfi -i "anoisesrc=color=pink:amplitude=0.5:duration=${total}" \
      -i "$tmp/voice.wav" \
      -filter_complex "[0]lowpass=f=1800,highpass=f=200,volume=0.35,afade=t=in:d=0.4,afade=t=out:st=${fadeout}:d=0.8[crowd];[1]adelay=150|150,volume=1.6[v];[crowd][v]amix=inputs=2:duration=longest:normalize=0[m]" \
      -map "[m]" -ar 22050 -ac 1 "$out"
  else
    ffmpeg -nostdin -loglevel error -y -i "$tmp/voice.wav" -ar 22050 -ac 1 "$out"
  fi
  echo "made $out"
done
