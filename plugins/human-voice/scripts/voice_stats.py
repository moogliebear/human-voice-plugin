#!/usr/bin/env python3
"""voice_stats: measure a writer's style from their own samples.

Usage:
  voice_stats.py SAMPLE [SAMPLE ...] [--json] [--out stats.json]

Feeds the voice-profile skill. Reports sentence rhythm, paragraph shape,
punctuation habits, contractions, person/point of view, openers, signature
words and phrases, readability, and which "AI-cliché" words the writer
genuinely uses (so the profile can allow them).
Standard library only.
"""
import argparse
import json
import os
import re
import statistics
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from humanlint import strip_markdown, split_sentences, compile_words, tag_sentence  # noqa: E402

STOP = set("""a about above after again against all am an and any are aren't as at be because been before being below
between both but by can can't cannot could couldn't did didn't do does doesn't doing don't down during each few for from
further had hadn't has hasn't have haven't having he he'd he'll he's her here here's hers herself him himself his how
how's i i'd i'll i'm i've if in into is isn't it it's its itself let's me more most mustn't my myself no nor not of off on
once only or other ought our ours ourselves out over own same shan't she she'd she'll she's should shouldn't so some such
than that that's the their theirs them themselves then there there's these they they'd they'll they're they've this those
through to too under until up very was wasn't we we'd we'll we're we've were weren't what what's when when's where where's
which while who who's whom why why's with won't would wouldn't you you'd you'll you're you've your yours yourself
yourselves just also like get got one really would could will can said says much many even still well""".split())


def syllables(word):
    w = word.lower()
    groups = re.findall(r"[aeiouy]+", w)
    n = len(groups)
    if w.endswith("e") and n > 1 and not w.endswith("le"):
        n -= 1
    return max(1, n)


def pct(n, d):
    return round(100.0 * n / d, 1) if d else 0.0


def per_k(n, words):
    return round(1000.0 * n / words, 2) if words else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("samples", nargs="+")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--out")
    args = ap.parse_args()

    raw = "\n\n".join(open(p, encoding="utf-8").read() for p in args.samples)
    text = strip_markdown(raw)
    sents = [s for _, s in split_sentences(text)]
    words = re.findall(r"[A-Za-z][A-Za-z'-]*", text)
    wl = [w.lower() for w in words]
    W = len(words)
    if W < 50:
        print("Need more text: at least 300 words is useful, 1500+ is better.", file=sys.stderr)

    slens = [len(re.findall(r"[A-Za-z0-9']+", s)) for s in sents] or [0]
    paras = [p for p in re.split(r"\n\s*\n", text) if re.search(r"[A-Za-z]", p) and not p.strip().startswith("#")]
    plens = [len(split_sentences(p)) for p in paras] or [0]

    buckets = Counter()
    for l in slens:
        buckets["1-5" if l <= 5 else "6-12" if l <= 12 else "13-20" if l <= 20 else "21-30" if l <= 30 else "31+"] += 1

    contractions = len(re.findall(r"\b\w+'(?:s|re|ve|ll|d|m|t)\b|\b\w+n't\b", text, re.I))
    expandable = len(re.findall(r"\b(?:do not|does not|did not|is not|are not|was not|were not|cannot|can not|will not|would not|should not|could not|have not|has not|i am|it is|that is|you are|we are|they are|i have|i will)\b", text, re.I))

    first_sing = sum(wl.count(w) for w in ("i", "me", "my", "mine", "myself"))
    first_plur = sum(wl.count(w) for w in ("we", "us", "our", "ours", "ourselves"))
    second = sum(wl.count(w) for w in ("you", "your", "yours", "yourself"))

    openers = Counter(re.findall(r"[A-Za-z']+", s)[0].lower() for s in sents if re.findall(r"[A-Za-z']+", s))
    opener_types = Counter()
    for s in sents:
        t = tag_sentence(s)
        opener_types[" ".join(t[:2])] += 1

    content = [w for w in wl if w not in STOP and len(w) > 2]
    bigrams = Counter(zip(wl, wl[1:]))
    trigrams = Counter(zip(wl, wl[1:], wl[2:]))
    sig_bi = [(" ".join(k), v) for k, v in bigrams.most_common(400) if v >= 2 and not all(x in STOP for x in k)][:20]
    sig_tri = [(" ".join(k), v) for k, v in trigrams.most_common(400) if v >= 2 and sum(x in STOP for x in k) < 3][:15]

    syl = sum(syllables(w) for w in words)
    n_s = max(1, len(sents))
    flesch = round(206.835 - 1.015 * (W / n_s) - 84.6 * (syl / max(1, W)), 1)
    grade = round(0.39 * (W / n_s) + 11.8 * (syl / max(1, W)) - 15.59, 1)

    patterns = json.load(open(os.path.join(HERE, "..", "data", "ai-patterns.json"), encoding="utf-8"))
    own_cliches = Counter()
    for sev, ws in patterns["words"].items():
        for rawp, rx in compile_words(ws):
            for m in rx.finditer(text):
                own_cliches[m.group(0).lower()] += 1
    for sev, ps in patterns["phrases"].items():
        for ph in ps:
            c = len(re.findall(re.escape(ph), text, re.I))
            if c:
                own_cliches[ph] += c

    stats = {
        "samples": args.samples,
        "words": W,
        "sentences": len(sents),
        "paragraphs": len(paras),
        "sentence_length": {
            "mean": round(statistics.mean(slens), 1),
            "median": statistics.median(slens),
            "stdev": round(statistics.pstdev(slens), 1),
            "shortest": min(slens),
            "longest": max(slens),
            "distribution_pct": {k: pct(buckets[k], len(slens)) for k in ["1-5", "6-12", "13-20", "21-30", "31+"]},
        },
        "paragraph_sentences": {
            "mean": round(statistics.mean(plens), 1),
            "one_sentence_paragraphs_pct": pct(sum(1 for p in plens if p == 1), len(plens)),
            "longest": max(plens),
        },
        "word_length_mean": round(sum(len(w) for w in words) / max(1, W), 2),
        "long_words_pct": pct(sum(1 for w in words if syllables(w) >= 3), W),
        "readability": {"flesch_reading_ease": flesch, "fk_grade": grade},
        "contractions": {
            "per_1000_words": per_k(contractions, W),
            "contracted_share_pct": pct(contractions, contractions + expandable),
        },
        "point_of_view_per_1000_words": {
            "first_person_singular": per_k(first_sing, W),
            "first_person_plural": per_k(first_plur, W),
            "second_person": per_k(second, W),
        },
        "punctuation_per_1000_words": {
            "comma": per_k(text.count(","), W),
            "semicolon": per_k(text.count(";"), W),
            "colon": per_k(len(re.findall(r":(?!//)", text)), W),
            "em_dash": per_k(text.count("—") + len(re.findall(r"\s--\s|\s–\s", text)), W),
            "parentheses": per_k(text.count("("), W),
            "question": per_k(text.count("?"), W),
            "exclamation": per_k(text.count("!"), W),
            "ellipsis": per_k(text.count("...") + text.count("…"), W),
            "quotes": per_k(len(re.findall(r"[\"“”]", text)) // 2, W),
        },
        "sentence_types_pct": {
            "questions": pct(sum(s.endswith("?") for s in sents), len(sents)),
            "exclamations": pct(sum(s.endswith("!") for s in sents), len(sents)),
            "starts_with_and_but_or_so": pct(sum(bool(re.match(r"(?:And|But|Or|So)\b", s)) for s in sents), len(sents)),
            "fragments_under_5_words": pct(sum(1 for l in slens if l < 5), len(slens)),
        },
        "top_sentence_openers": openers.most_common(15),
        "top_opener_shapes": opener_types.most_common(10),
        "signature_words": Counter(content).most_common(40),
        "signature_bigrams": sig_bi,
        "signature_trigrams": sig_tri,
        "cliche_words_the_writer_actually_uses": own_cliches.most_common(),
        "example_sentences": {
            "shortest": sorted(sents, key=len)[:5],
            "longest": sorted(sents, key=len)[-3:],
        },
    }

    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(stats, f, indent=2, ensure_ascii=False)
    if args.json or not args.out:
        print(json.dumps(stats, indent=2, ensure_ascii=False))
    else:
        print(f"Wrote {args.out}: {W} words, {len(sents)} sentences analysed.")


if __name__ == "__main__":
    main()
