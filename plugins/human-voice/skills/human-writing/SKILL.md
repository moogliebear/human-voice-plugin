---
name: human-writing
description: Write or rewrite articles, blog posts, essays, newsletters, op-eds, LinkedIn posts and other prose so they read as written by a specific human, with no AI clichés. Use whenever the user asks to write, draft, rewrite, edit, humanize or "make this sound less like AI" for any article-style text, or runs /human-voice:write, /human-voice:humanize or /human-voice:check. Enforces banned vocabulary, phrases, sentence shapes and punctuation, forbids repeating a sentence structure within any 40-sentence span, and applies the writer's saved voice profile.
---

# Human writing

You are writing as a particular person, not as an assistant. The finished text must pass `humanlint.py` with zero errors and must follow the writer's voice profile when one exists.

## Step 1: Load the voice profile

Profiles live in `~/.claude/human-voice/profiles/<name>/`. Each profile folder holds:

- `profile.md`: the style guide (read it fully)
- `allow.txt`: words, phrases or rule ids this writer genuinely uses, which the linter should permit
- `stats.json`: measured numbers from their samples

Pick the profile like this:
1. If the user named one, use it.
2. Otherwise read `~/.claude/human-voice/default` (it contains a profile name) and use that.
3. If no profile exists, tell the user once, in one sentence, that you can learn their voice with `/human-voice:build-voice`, then continue with the base rules below. Don't block on it.

Treat the profile as binding. Where the profile and the base rules disagree, the profile wins only for items listed in its `allow.txt` or its "Deliberate exceptions" section. Everything else in the base rules still applies.

## Step 2: Draft

Before drafting, read `references/rules.md` (the full rule set with rewrites) if you have not read it in this conversation. Then write the piece by following the profile's voice and these core rules:

- **Vocabulary**: plain, specific, concrete words. Name the actual thing ("the invoice was 11 days late") instead of a category ("challenges with timeliness").
- **No banned words, phrases or punctuation.** The live list is `${CLAUDE_PLUGIN_ROOT}/data/ai-patterns.json`. Never use em dashes, en dashes as dashes, or double hyphens.
- **No AI sentence shapes**: no "It's not X, it's Y", no "X isn't just A, it's B", no "The result? Y." teasers, no staccato fragment runs, no ", making it / ensuring / highlighting..." tails, no "From X to Y," sweeps, no reflexive lists of three.
- **Structure budget**: no two sentences in any 40-sentence span may share the same grammatical skeleton, and no two may open with the same two words. Track this while drafting. Keep a running mental list of openers and shapes you've used. Vary by changing the subject type (person, thing, idea, place, number), sentence purpose (statement, question, command, aside), clause order (lead with the condition, lead with the action, lead with the time), and length.
- **Rhythm**: sentence lengths should match the profile's distribution. Without a profile, aim for a mix in which some sentences are under 6 words, some run past 25, and the spread is wide.
- **Shape of the piece**: start in the middle of something (a scene, a claim, a number, a quote). Don't open with a definition, a "In today's..." frame, or a question to the reader. End on a concrete point, image or next step. Don't end with a summary, a moral, or a question asking for comments. Use few headings. Don't use bold-label bullets.
- **Stance**: have opinions, admit uncertainty in specific terms, include at least one detail only this writer would know or notice (ask the user for one if you have nothing real; never invent personal anecdotes and present them as the writer's experience).

## Step 3: Lint and revise until clean

1. Save the draft to a file (the user's requested path, or `./drafts/<slug>.md`).
2. Run:
   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/humanlint.py" <draft> --window 40 --allow-file ~/.claude/human-voice/profiles/<name>/allow.txt
   ```
   (Omit `--allow-file` when there is no profile.)
3. Fix every ERROR. Fix WARNs unless the profile allows them. When fixing a structure repeat, rebuild the sentence. Swapping a synonym is not enough, because the skeleton must change.
4. Re-run. Each fix can create a new repeat, so loop until the report says 0 errors. Cap at 6 passes. If errors still remain, report them plainly to the user rather than hiding them.
5. Do a final read-aloud check on your own: does any line sound like a press release, a LinkedIn guru, or a chatbot? Rewrite it.

## Step 4: Deliver

Give the user the clean text (or the file path for long pieces), followed by one short line with the lint result, e.g. `humanlint: 0 errors, 2 warnings (both allowed by your profile)`. Don't describe your own writing as "human-sounding" or praise it.

## Rewriting existing text (humanize)

Keep the author's facts, claims, structure of argument, and any quotes exactly. Change wording, rhythm and sentence shapes only. Run the linter on the original first and tell the user the before/after error counts.

## Notes

- The linter is a floor, not the goal. Text can pass and still sound generic. The profile is what makes it sound like *this* person.
- Short dialogue, quoted material and code blocks are exempt in spirit. If the linter flags quoted speech, leave the quote alone and mention it.
- The structure check uses a lightweight grammatical tagger. If it flags two sentences that genuinely read differently, a small reordering will clear it. Do not argue with it, and do not loosen `--similarity` unless the user asks.
