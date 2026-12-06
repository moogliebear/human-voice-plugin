---
name: voice-profile
description: Analyze samples of a person's own writing and build a reusable voice profile (style, tone, voice, rhythm, vocabulary, punctuation habits) saved to ~/.claude/human-voice/profiles/. Use when the user shares their own writing and wants Claude to learn or match their style, says "learn my voice", "write like me", "here are some of my posts", "update my style guide", or runs /human-voice:build-voice. Also use to update or list existing profiles.
---

# Voice profile builder

Goal: produce a style guide precise enough that another writer could imitate this person from it alone, then save it for every future writing task.

## 1. Collect samples

Ask for 3 or more pieces the person wrote **themselves**, with no AI help or heavy editing. Aim for 1,500+ words total, and 5,000 or more is ideal. Accept file paths, pasted text, URLs to their own posts, or a folder. Mixed genres are fine. Note which piece is which genre, because voice shifts between an email and an essay.

If they give less than about 800 words, build the profile anyway and mark it `confidence: low` with a request for more.

Ask for a profile name (default: `default`).

Save each sample verbatim to `~/.claude/human-voice/profiles/<name>/samples/NN-<short-title>.md`. Create directories as needed.

## 2. Measure

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/voice_stats.py" ~/.claude/human-voice/profiles/<name>/samples/*.md --out ~/.claude/human-voice/profiles/<name>/stats.json --json
```

These numbers anchor the profile. Don't contradict them with impressions.

## 3. Read closely

Read every sample in full. The numbers can't capture voice, so look for:

- **Tone**: wry, earnest, blunt, warm, skeptical, playful, formal? Where does it change, and why?
- **Stance**: how they make claims (flat assertion, hedged, with evidence, through story); how they disagree; whether they use "I think".
- **Openings and endings**: how pieces and paragraphs actually begin and end. Quote real examples.
- **Signature moves**: recurring tricks such as asides in parentheses, one-line paragraphs, self-deprecation, lists, callbacks, specific kinds of metaphor, addressing the reader, dialogue.
- **Vocabulary**: register, favorite words, slang, regionalisms, jargon they use or avoid, swearing, British vs American spelling.
- **Humor**: whether it's present, what kind, and how often.
- **Rhythm**: how short and long sentences alternate, and where the fragments fall.
- **Things they never do**: as important as what they do.
- **Cliché words they really use**: `stats.json → cliche_words_the_writer_actually_uses`. If the writer uses a banned word naturally and more than once, it belongs to them. Put it in `allow.txt`. If it appears only once, leave it banned.

## 4. Write the profile

Write `~/.claude/human-voice/profiles/<name>/profile.md` using `references/profile-template.md`. Rules for writing it:

- Every claim should be backed by a quoted example from the samples or a number from `stats.json`.
- Give targets as numbers where possible ("median sentence 11 words; ~15% under 6 words; ~8% over 30").
- Include 8–15 short verbatim "voice anchor" passages that best show how they sound.
- Include a "Do / Don't" list that is specific to this person, not generic writing advice.
- Write the profile itself in plain language that follows the base rules (it should pass the linter too).

Write `~/.claude/human-voice/profiles/<name>/allow.txt` with one item per line. Items can be words, phrases, or rule ids such as `semicolon`, `tricolon` or `exclamations`. Add a rule id only if the writer clearly uses that pattern, and add a `# reason` comment after each item.

If this is the first profile, or the user says so, write the profile name into `~/.claude/human-voice/default`.

## 5. Verify by imitation

Write a 150–250 word paragraph on a neutral topic in the new voice and lint it with the profile's allow file. Show it to the user and ask what sounds off. Fold their corrections into the profile's "Corrections from the writer" section. Those corrections take priority over everything else in the profile.

## 6. Report

Tell the user where the profile was saved, the three or four most distinctive traits found, the confidence level, and that `/human-voice:write` will now use it automatically.

## Updating a profile

When the user adds samples or feedback: append the new samples, rerun step 2, and revise only the sections that change. Bump `version` and add a dated line to the changelog at the bottom. Never discard "Corrections from the writer".

## Listing profiles

`ls ~/.claude/human-voice/profiles/` and `cat ~/.claude/human-voice/default`.
