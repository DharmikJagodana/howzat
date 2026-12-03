# 🏏 Howzat

**Cricket commentary for Claude Code.**

Your agent finishes a task → *"That's a SIX! Into the stands!"*
A command fails → *"OUT! Clean bowled!"*
It needs your approval → *"Appeal! Over to the third umpire."*

<!-- Put your demo GIF/video here — this is the most important line in the README -->
![demo](assets/demo.gif)

## Install (30 seconds)

Inside Claude Code:

```
/plugin marketplace add DharmikJagodana/howzat
/plugin install howzat@howzat
```

Or from your terminal:

```bash
claude plugin marketplace add DharmikJagodana/howzat && claude plugin install howzat@howzat
```

Restart Claude Code. Play!

**Already use [PeonPing](https://github.com/PeonPing/peon-ping)?** Howzat is also a CESP sound pack:

```bash
git clone https://github.com/DharmikJagodana/howzat && peon packs install-local ./howzat
```

## When it plays

| Moment in Claude Code | Hook | Commentary |
|---|---|---|
| Session starts | `SessionStart` | "Welcome to the stadium! Captain Claude walks out to bat." |
| Task finished | `Stop` | SIX, FOUR, century, out of the ground… |
| A tool or command failed | `PostToolUseFailure` | Bowled, caught behind, run out… |
| Needs your input/approval | `Notification` | Appeal to the third umpire, drinks break… |
| API error / rate limit | `StopFailure` | Rain stops play, bad light… |

A random clip plays each time, in the background, so Claude never waits for the commentary.

## Settings

All optional — set them in your shell profile.

| Variable | Default | What it does |
|---|---|---|
| `HOWZAT_PACK` | `default` | Which sound pack to use |
| `HOWZAT_PACKS_DIR` | `~/.howzat/packs` | Where your own packs live |
| `HOWZAT_COOLDOWN` | `15` | Seconds before the same event can play again |
| `HOWZAT_VOLUME` | `1.0` | Volume, 0.0–1.0 (macOS) |

**Mute:** `mkdir -p ~/.howzat && touch ~/.howzat/muted` · **Unmute:** `rm ~/.howzat/muted`

## Packs included

| Pack | Voice | Use it |
|---|---|---|
| `default` | English, British broadcast style | on by default |
| `hindi` *(beta)* | हिंदी कमेंट्री — "छक्का! गेंद सीधे स्टैंड्स में!" | `export HOWZAT_PACK=hindi` |

Both are generated with [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M), an open-source (Apache 2.0) text-to-speech model, with a stadium crowd mixed in. Regenerate or add languages with `tools/make-voice-pack.py`.

## Make your own pack 🎙️

A pack is just folders of `.wav` files:

```
~/.howzat/packs/my-pack/
├── start/     any number of .wav files
├── done/
├── error/
├── waiting/
└── rain/
```

Then `export HOWZAT_PACK=my-pack`. Any folder you leave out falls back to the default pack.
See [RECORDING.md](RECORDING.md) for the lines and how to record them.

**Packs wanted:** Hindi · Tamil · Telugu · Bengali · IPL hype-man · Test-match calm · Aussie sledging · your mom's commentary. Open a PR adding `sounds/<pack-name>/` and it ships to everyone.

## Works on

- **macOS** — `afplay` (built in)
- **Windows** — via Git Bash (which Claude Code uses) + PowerShell, nothing to install
- **WSL** — plays through Windows
- **Linux** — `paplay`, `pw-play`, `aplay` or `ffplay`, whichever you have

No network, no telemetry, nothing but a ~90-line bash script and some wav files. Read [scripts/play.sh](scripts/play.sh) before you install — you should do that with any plugin.

## Credits

Inspired by [PeonPing](https://github.com/PeonPing/peon-ping)'s Warcraft peons. Built with Claude Code, obviously.

Voices: [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) by hexgrad (Apache 2.0).

Not affiliated with Anthropic, the ICC, or any broadcaster. All commentary lines are original.

MIT License.
