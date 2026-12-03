# Recording your own commentary

The built-in packs use an AI voice (Kokoro). A real human voice — yours, your friends', your dad doing his best impression — adds personality, and a native speaker will always beat the AI for Hindi or any regional pack.

To generate a pack with AI instead: edit `tools/lines.txt` (or write a new lines file) and run `tools/make-voice-pack.py` — setup steps are at the top of that script.

## The lines

Record each one as a separate clip. Go **over the top**. Commentators are never calm.

**start/** — session begins
- "Welcome to the stadium! Captain Claude walks out to bat."
- "Claude has won the toss and elected to code first!"
- "Pitch looks good, conditions are perfect. Let's play!"

**done/** — task finished (make these the biggest — they play the most)
- "That's a SIX! Into the stands!"
- "FOUR! Cracking shot through the covers!"
- "Up, up, and out of the ground!"
- "That's a century! Raise the bat!"
- "And that's the match! What a finish!"

**error/** — something broke
- "OUT! Clean bowled!"
- "Caught behind! Big wicket!"
- "Oh, that's a run out! Terrible mix-up in the middle!"
- "Edged, and taken at slip!"

**waiting/** — Claude needs you
- "Appeal! Over to the third umpire."
- "Big appeal! Your decision, umpire!"
- "Drinks break. The captain is waiting for you."

**rain/** — API error / rate limit
- "Rain stops play! The covers are coming on."
- "Bad light. The umpires are taking them off."

Write your own too — local slang lands best. Keep each clip under 4 seconds.

## How to record

1. Use your phone's voice recorder in a quiet room, phone about 20 cm from your mouth.
2. Record all the lines in one go, with a pause between each.
3. Cut them up in [Audacity](https://www.audacityteam.org/) (free) or any editor. Trim silence at the start — the clip should hit instantly.
4. Optional: add crowd noise underneath for the SIX and OUT clips.
5. Export each clip as **WAV** (mono is fine).

If you have ffmpeg, this converts any recording to the right format:

```bash
ffmpeg -i six.m4a -ar 22050 -ac 1 six.wav
```

## After you replace the clips

Drop your wavs into `sounds/default/<event>/` (delete the robot ones), then rebuild the PeonPing manifest:

```bash
python3 tools/build-openpeon.py
```

Keep each file under 1 MB.

## Rules for packs in this repo

- Only voices you recorded yourself or have permission to use.
- **No clips from TV broadcasts, films or songs** — they're copyrighted and will get the repo taken down.
- Keep it fun, not hateful. Banter is fine; slurs aren't.
