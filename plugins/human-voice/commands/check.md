---
description: Scan a draft for AI clichés, banned punctuation and repeated sentence structures (40-sentence window)
argument-hint: "<file path> [--profile name] [--window 40]"
---

Run the human-voice linter on the file in: $ARGUMENTS

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/humanlint.py" <file> --window <window, default 40> [--allow-file ~/.claude/human-voice/profiles/<profile>/allow.txt]
```

Use my default profile's allow file if `~/.claude/human-voice/default` exists and no profile was named. Summarize the results grouped by type (vocabulary, phrases, sentence shapes, punctuation, structure repeats, rhythm), and show the five worst lines with a suggested rewrite for each. Don't change the file unless I ask.
