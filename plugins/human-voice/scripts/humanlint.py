#!/usr/bin/env python3
"""humanlint: flag AI-sounding vocabulary, phrasing, punctuation and repeated
sentence structures in a piece of writing.

Usage:
  humanlint.py FILE [--window 40] [--similarity 0.88] [--allow WORD ...]
               [--allow-file PATH] [--json] [--patterns PATH]
  cat draft.md | humanlint.py -

Exit code: 0 = clean, 1 = errors found, 2 = usage problem.
Standard library only. Uses spaCy for part-of-speech tags if it happens to be
installed; otherwise falls back to a built-in heuristic tagger.
"""
import argparse
import difflib
import json
import os
import re
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_PATTERNS = os.path.join(HERE, "..", "data", "ai-patterns.json")

# ---------------------------------------------------------------- text prep

ABBREV = r"(?:Mr|Mrs|Ms|Dr|Prof|Sr|Jr|St|vs|etc|e\.g|i\.e|U\.S|Inc|Ltd|Co|No|Fig|approx)"


def strip_markdown(text):
    """Return (prose_lines, raw_text) with code blocks, front matter, URLs removed."""
    text = re.sub(r"^---\n.*?\n---\n", "", text, flags=re.S)
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"`[^`]*`", "CODE", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"https?://\S+", "URL", text)
    return text


def split_sentences(text):
    """Split prose into sentences with their line numbers. Headings are skipped."""
    out = []
    for lineno, line in enumerate(text.splitlines(), 1):
        s = line.strip()
        if not s or s.startswith("#") or s.startswith("|") or s.startswith(">"):
            continue
        s = re.sub(r"^(?:[-*•+]|\d+[.)])\s+", "", s)
        s = s.replace("**", "").replace("__", "")
        protected = re.sub(r"\b(" + ABBREV + r")\.", lambda m: m.group(1) + "<DOT>", s)
        parts = re.split(r"(?<=[.!?])[\"')\]]*\s+(?=[\"'(\[]?[A-Z0-9])", protected)
        for p in parts:
            p = p.replace("<DOT>", ".").strip()
            if len(re.findall(r"[A-Za-z']+", p)) >= 1:
                out.append((lineno, p))
    return out


# ---------------------------------------------------------- structure tagging

DET = set("a an the this that these those my your his her its our their some any each every no another such".split())
PRON = set("i you he she it we they me him us them myself yourself itself ourselves themselves who whom whose what which someone something everyone everything nobody nothing anyone anything one".split())
PREP = set("in on at by for with about from into onto over under after before during through between without within to of across against among around behind beyond toward towards upon until like near off out up down past via per despite except".split())
CONJ = set("and but or nor yet".split())
SUB = set("because although though while if when whenever unless whereas since once whether where after before as than".split())
AUX = set("is are was were be been being am do does did have has had will would can could should may might must shall 's 're 've 'll 'd".split())
NEG = set("not never n't".split())
ADVW = set("very really just still even also too then now here there so quite rather almost always often sometimes usually maybe perhaps already soon again".split())
WH = set("how why what when where who which".split())

UPOS_MAP = {
    "DET": "D", "PRON": "P", "ADP": "R", "CCONJ": "C", "SCONJ": "S", "AUX": "A",
    "PART": "N", "ADV": "V", "NUM": "#", "VERB": "W", "NOUN": "W", "PROPN": "W",
    "ADJ": "W", "INTJ": "I", "PUNCT": None, "SYM": None, "X": "W", "SPACE": None,
}

_nlp = None
try:  # optional, better tags
    import spacy  # type: ignore
    for _m in ("en_core_web_sm", "en_core_web_md"):
        try:
            _nlp = spacy.load(_m, disable=["ner", "lemmatizer"])
            break
        except Exception:
            pass
except Exception:
    _nlp = None


def heuristic_tag(tok, first):
    w = tok.lower()
    if w in {",", ";", ":", "?", "!", "(", ")", "—", "–"}:
        return w
    if first and w in WH:
        return "Q"
    if w in DET:
        return "D"
    if w in PRON:
        return "P"
    if w in NEG:
        return "N"
    if w in AUX:
        return "A"
    if w in CONJ:
        return "C"
    if w in SUB:
        return "S"
    if w in PREP:
        return "R"
    if w in ADVW or (w.endswith("ly") and len(w) > 4):
        return "V"
    if re.fullmatch(r"\d[\d,.%]*", w):
        return "#"
    if w.endswith("ing") and len(w) > 5:
        return "G"
    if w.endswith("ed") and len(w) > 4:
        return "E"
    return "W"


def tag_sentence(sentence):
    if _nlp is not None:
        tags = []
        for t in _nlp(sentence):
            if t.text in {",", ";", ":", "?", "!"}:
                tags.append(t.text)
                continue
            tg = UPOS_MAP.get(t.pos_, "W")
            if tg is None:
                continue
            if t.tag_ == "VBG":
                tg = "G"
            elif t.tag_ in ("VBD", "VBN"):
                tg = "E"
            tags.append(tg)
    else:
        toks = re.findall(r"[A-Za-z]+(?:'[a-z]+)?|n't|\d[\d,.%]*|[,;:?!()—–]", sentence)
        # split contractions so "it's" -> it + 's
        expanded = []
        for t in toks:
            m = re.fullmatch(r"([A-Za-z]+)('(?:s|re|ve|ll|d|m))", t)
            if m:
                expanded += [m.group(1), m.group(2)]
            elif t.lower().endswith("n't") and len(t) > 3:
                expanded += [t[:-3], "n't"]
            else:
                expanded.append(t)
        tags = [heuristic_tag(t, i == 0) for i, t in enumerate(expanded)]
    # collapse runs of content words: "big red barn" -> W
    collapsed = []
    for t in tags:
        if t == "W" and collapsed and collapsed[-1] == "W":
            continue
        collapsed.append(t)
    return collapsed


def word_count(s):
    return len(re.findall(r"[A-Za-z0-9']+", s))


# ---------------------------------------------------------------- checks

def compile_words(words):
    out = []
    for w in words:
        if w.endswith("*"):
            pat = r"\b" + re.escape(w[:-1]) + r"[\w-]*"
        else:
            pat = r"\b" + re.escape(w) + r"\b"
        out.append((w, re.compile(pat, re.I)))
    return out


def find_line(text, idx):
    return text.count("\n", 0, idx) + 1


def check_lexicon(text, patterns, allow):
    issues = []
    for sev, words in patterns["words"].items():
        for raw, rx in compile_words(words):
            for m in rx.finditer(text):
                if m.group(0).lower() in allow or raw.rstrip("*").lower() in allow:
                    continue
                issues.append({"type": "word", "severity": sev, "line": find_line(text, m.start()),
                               "match": m.group(0), "message": f"AI-cliché word: \"{m.group(0)}\""})
    for sev, phrases in patterns["phrases"].items():
        for ph in phrases:
            if ph.lower() in allow:
                continue
            for m in re.finditer(re.escape(ph), text, re.I):
                issues.append({"type": "phrase", "severity": sev, "line": find_line(text, m.start()),
                               "match": m.group(0), "message": f"AI-cliché phrase: \"{m.group(0)}\""})
    for group in ("regex", "punctuation"):
        for r in patterns[group]:
            if r["id"] in allow:
                continue
            flags = re.M
            for m in re.finditer(r["pattern"], text, flags):
                issues.append({"type": group, "severity": r["severity"], "line": find_line(text, m.start()),
                               "match": m.group(0).strip()[:80], "message": r["message"], "rule": r["id"]})
    return issues


def check_density(text, sentences, patterns, allow):
    issues = []
    words = max(1, len(re.findall(r"[A-Za-z0-9']+", text)))
    th = patterns["thresholds"]
    excl = text.count("!")
    if excl / words * 1000 > th["exclamations_per_1000_words"] and "exclamations" not in allow:
        issues.append({"type": "density", "severity": "warn", "line": 0,
                       "message": f"{excl} exclamation marks in {words} words. Too many."})
    tricolons = len(re.findall(r"\b\w+(?: \w+){0,3}, \w+(?: \w+){0,3},? (?:and|or) \w+", text))
    if tricolons / words * 1000 > th["tricolon_lists_per_1000_words"] and "tricolon" not in allow:
        issues.append({"type": "density", "severity": "error", "line": 0,
                       "message": f"{tricolons} three-item lists in {words} words. The rule-of-three habit is an AI tell; use two items, four, or one."})
    headings = len(re.findall(r"^#{1,6}\s", text, re.M))
    if headings and words / headings < 300 / th["headings_per_300_words"] and "headings" not in allow:
        issues.append({"type": "density", "severity": "warn", "line": 0,
                       "message": f"{headings} headings for {words} words. Fewer headings, longer stretches of prose."})
    qs = sum(1 for _, s in sentences if s.endswith("?"))
    if qs / words * 1000 > th["max_rhetorical_questions_per_1000_words"] and "questions" not in allow:
        issues.append({"type": "density", "severity": "warn", "line": 0,
                       "message": f"{qs} questions in {words} words. Rhetorical questions are overused by AI."})
    # sentence-length uniformity (burstiness)
    lens = [word_count(s) for _, s in sentences]
    if len(lens) >= 8:
        mean = sum(lens) / len(lens)
        sd = (sum((l - mean) ** 2 for l in lens) / len(lens)) ** 0.5
        if mean and sd / mean < 0.35 and "uniform" not in allow:
            issues.append({"type": "rhythm", "severity": "error", "line": 0,
                           "message": f"Sentence lengths are too even (mean {mean:.1f} words, spread {sd:.1f}). Mix very short sentences with long ones."})
    return issues


def check_structure(sentences, window, threshold, allow):
    """Flag sentences whose structure repeats one of the previous `window` sentences."""
    issues = []
    sigs = [(ln, s, tag_sentence(s)) for ln, s in sentences]
    openers = []
    for i, (ln, s, tags) in enumerate(sigs):
        lo = max(0, i - window + 1)
        # 1) whole-sentence structural repeat
        if len(tags) >= 3:
            for j in range(i - 1, lo - 1, -1):
                ln2, s2, tags2 = sigs[j]
                if len(tags2) < 3:
                    continue
                if abs(len(tags) - len(tags2)) > max(2, 0.25 * max(len(tags), len(tags2))):
                    continue
                ratio = 1.0 if tags == tags2 else difflib.SequenceMatcher(None, tags, tags2, autojunk=False).ratio()
                if ratio >= threshold:
                    issues.append({
                        "type": "structure", "severity": "error", "line": ln,
                        "message": f"Sentence structure repeats sentence {j + 1} (line {ln2}), {i - j} sentences back ({ratio:.0%} match).",
                        "sentence": s, "earlier": s2, "pattern": " ".join(tags),
                        "sentence_index": i + 1,
                    })
                    break
        # 2) short-fragment shape repeat (e.g. "No way." / "Not today.")
        elif tags and "fragments" not in allow:
            for j in range(i - 1, lo - 1, -1):
                if sigs[j][2] == tags:
                    issues.append({
                        "type": "structure", "severity": "error", "line": ln,
                        "message": f"Same fragment shape as sentence {j + 1} (line {sigs[j][0]}).",
                        "sentence": s, "earlier": sigs[j][1], "pattern": " ".join(tags),
                        "sentence_index": i + 1,
                    })
                    break
        # 3) repeated two-word opener
        op = " ".join(re.findall(r"[A-Za-z']+", s.lower())[:2])
        if op and "openers" not in allow:
            for j in range(len(openers) - 1, -1, -1):
                k, op2 = openers[j]
                if i - k >= window:
                    break
                if op2 == op:
                    issues.append({
                        "type": "opener", "severity": "error", "line": ln,
                        "message": f"Opens with \"{op}\" just like sentence {k + 1}, {i - k} sentences back.",
                        "sentence": s, "sentence_index": i + 1,
                    })
                    break
        openers.append((i, op))
    return issues


# ---------------------------------------------------------------- main

def load_allow(args):
    allow = set(a.lower() for a in (args.allow or []))
    if args.allow_file and os.path.exists(args.allow_file):
        for line in open(args.allow_file, encoding="utf-8"):
            line = line.split("#", 1)[0].strip().lower()
            if line:
                allow.add(line)
    return allow


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", help="file to check, or - for stdin")
    ap.add_argument("--window", type=int, default=40, help="sentences to look back for repeated structure (default 40)")
    ap.add_argument("--similarity", type=float, default=0.88, help="structure match ratio that counts as a repeat (default 0.88)")
    ap.add_argument("--allow", action="append", help="word, phrase or rule id to permit (repeatable)")
    ap.add_argument("--allow-file", help="file of allowed words/phrases/rule ids, one per line")
    ap.add_argument("--patterns", default=DEFAULT_PATTERNS)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--max", type=int, default=200, help="max issues to print")
    args = ap.parse_args()

    raw = sys.stdin.read() if args.file == "-" else open(args.file, encoding="utf-8").read()
    patterns = json.load(open(args.patterns, encoding="utf-8"))
    allow = load_allow(args)

    text = strip_markdown(raw)
    sentences = split_sentences(text)
    issues = check_lexicon(text, patterns, allow)
    issues += check_density(text, sentences, patterns, allow)
    issues += check_structure(sentences, args.window, args.similarity, allow)
    issues.sort(key=lambda x: (x["line"], x["severity"] != "error"))

    errors = sum(1 for i in issues if i["severity"] == "error")
    warns = len(issues) - errors
    summary = {
        "sentences": len(sentences),
        "words": len(re.findall(r"[A-Za-z0-9']+", text)),
        "errors": errors,
        "warnings": warns,
        "tagger": "spacy" if _nlp else "heuristic",
        "by_type": dict(Counter(i["type"] for i in issues)),
    }

    if args.json:
        print(json.dumps({"summary": summary, "issues": issues}, indent=2, ensure_ascii=False))
    else:
        print(f"humanlint: {summary['words']} words, {summary['sentences']} sentences, "
              f"{errors} errors, {warns} warnings (structure window {args.window}, tagger {summary['tagger']})")
        for it in issues[: args.max]:
            loc = f"L{it['line']}" if it["line"] else "doc"
            print(f"  [{it['severity'].upper():5}] {loc:>5}  {it['message']}")
            if it.get("sentence"):
                print(f"                 now:     {it['sentence'][:110]}")
            if it.get("earlier"):
                print(f"                 earlier: {it['earlier'][:110]}")
        if len(issues) > args.max:
            print(f"  ... {len(issues) - args.max} more")
        if not issues:
            print("  Clean.")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
