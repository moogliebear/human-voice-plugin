# Human Voice: a Claude plugin for writing that sounds like you

Human Voice makes Claude write articles that read as if a person wrote them. Ideally, that person is you.

It does three things:

1. **Bans AI clichés.** About 300 words, phrases, sentence shapes and punctuation habits that give AI writing away (delve, tapestry, "It's not X, it's Y", "The result? Chaos.", em dashes, ", ensuring that...", reflexive lists of three, and more).
2. **Stops repeated sentence structures.** No two sentences within any 40-sentence span may share the same grammatical skeleton or open with the same two words.
3. **Learns your voice.** You give it samples of your own writing. It measures your rhythm, vocabulary and punctuation, reads for tone and signature moves, and saves a style guide that every future writing task follows.

A linter script (`humanlint.py`) checks every draft, and Claude revises until the draft shows zero errors.

## Install

In Claude Code:

```
/plugin marketplace add /path/to/human-voice-marketplace
/plugin install human-voice@human-voice-marketplace
```

Or push this folder to a GitHub repo and run `/plugin marketplace add your-name/your-repo`.

It needs Python 3.8 or newer and nothing else. If spaCy and `en_core_web_sm` are installed, the structure checker uses them for more accurate grammar tags. Otherwise it uses a built-in tagger.

## Use

| Command | What it does |
|---|---|
| `/human-voice:build-voice [name] [files]` | Learn your voice from your own writing and save a profile |
| `/human-voice:write <brief>` | Write a new article in your voice, linted to zero errors |
| `/human-voice:humanize <file>` | Rewrite existing text in your voice, keeping all facts |
| `/human-voice:check <file>` | Report problems without changing anything |

The skills also trigger on their own when you ask, for example, "write a blog post about..." or "here are some of my essays, learn how I write".

### Typical first run

```
/human-voice:build-voice me ~/writing/essays/
/human-voice:write 900 words for my newsletter on why I stopped using to-do apps
```

## Where your profile lives

```
~/.claude/human-voice/
  default                  # name of the profile to use when none is given
  profiles/<name>/
    profile.md             # the style guide (edit it by hand anytime)
    allow.txt              # banned words/rules you genuinely use, so they're permitted
    stats.json             # measured numbers from your samples
    samples/               # your original writing
```

You can keep several profiles (work, personal, ghostwriting for a client) and pick one with `--profile name`.

## Running the linter yourself

```bash
python3 plugins/human-voice/scripts/humanlint.py draft.md
python3 plugins/human-voice/scripts/humanlint.py draft.md --window 40 --allow-file ~/.claude/human-voice/profiles/default/allow.txt
python3 plugins/human-voice/scripts/humanlint.py draft.md --json
```

It exits with 1 when there are errors, so you can use it in CI or a pre-commit hook.

Options:
- `--window N`: how far back to look for repeated structures (default 40)
- `--similarity 0.88`: how close two skeletons must be to count as a repeat (1.0 means exact matches only)
- `--allow WORD` / `--allow-file`: permit specific words, phrases or rule ids (`semicolon`, `tricolon`, `openers`, `fragments`, `exclamations`, `uniform`, `headings`, `questions`, or any rule id in the patterns file)

## Customizing the banned list

Edit `plugins/human-voice/data/ai-patterns.json`. Words ending in `*` match any ending (`leverag*` catches leverage, leveraging, leveraged). Every entry is either `error` (must fix) or `warn` (fix unless your profile allows it).

## Limits worth knowing

- The structure check reduces sentences to word-class skeletons. It is strict on purpose, and sometimes it will flag two sentences that feel different to the ear. A small reordering clears it.
- A clean lint means the text avoids known tells. It doesn't guarantee the text sounds like you. The voice profile does that part, and it gets better each time you correct an imitation.
- The plugin will not make up personal experiences for you. When a piece needs a real detail, Claude asks for one.
