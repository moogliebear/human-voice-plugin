# Base rules: what AI prose does, and what to do instead

The machine-checked list is in `data/ai-patterns.json`. This file explains the patterns so you avoid them while drafting, including variants the linter can't catch.

## 1. Vocabulary

| Avoid | Write instead |
|---|---|
| delve into, dive into, explore | look at, get into, or just start talking about it |
| leverage, utilize, harness | use |
| robust, comprehensive, seamless | say what it actually does: "handles 10,000 orders a day without falling over" |
| crucial, vital, pivotal, paramount, key | important, or show why it matters with a consequence |
| landscape, realm, world of, space | the market, the field, the industry, or name it |
| journey, embark | name the actual process: "the six months it took to..." |
| foster, empower, elevate, enhance | help, let, improve, raise, or describe the change |
| navigate (figurative) | deal with, handle, get through, figure out |
| tapestry, symphony, beacon, testament | delete the metaphor and state the fact |
| moreover, furthermore, additionally | "also", "and", or nothing; most transitions can just be cut |
| ultimately, essentially, fundamentally | cut it |
| myriad, plethora, a wide range of | many, lots of, a dozen, or the real number |
| insights, actionable, best practices | what you learned, what to do, what works |
| nuanced, multifaceted, complex | describe the two or three things pulling against each other |
| vibrant, bustling, nestled | specific sensory detail: "the bakery queue reached the bus stop" |

Intensifiers (truly, incredibly, absolutely, genuinely, remarkably) are AI tells when stacked or used for emphasis. Drop them, and let the noun or verb carry the weight.

## 2. Phrases

Openers to never use: "In today's fast-paced/digital world", "In an era of", "Imagine a world where", "Picture this", "Have you ever wondered", "Let's dive in", "When it comes to".

Signposts to never use: "It's important to note", "It's worth noting", "Here's the thing", "Here's why", "The truth is", "Make no mistake", "Let that sink in", "Think of it as".

Closers to never use: "In conclusion", "In summary", "At the end of the day", "The bottom line", "Only time will tell", "The possibilities are endless", "What do you think?", "Let me know in the comments".

## 3. Sentence shapes

**The contrast frame.** "It's not about X, it's about Y." / "This isn't just a tool. It's a movement." / "X isn't A, it's B."
Fix: state Y directly. If the contrast matters, make it concrete: "We assumed the problem was price. It was the checkout form."

**The teaser question.** "The result? Chaos." / "The catch? It's expensive."
Fix: "It was chaos." or fold it into the previous sentence.

**Staccato runs.** "No fluff. No filler. Just results."
Fix: one real sentence.

**The participle tail.** "...the team shipped it in March, ensuring customers had it before the holidays."
Fix: "...shipped it in March. Customers had it before the holidays."

**Reflexive triplets.** "fast, reliable, and scalable"; "learn, grow, and thrive".
Fix: use the one adjective that's true and specific, or two, or four. Don't let three become a habit.

**From-to sweeps.** "From startups to Fortune 500s, ..."
Fix: name one example.

**Throat-clearing.** A first paragraph that restates the title. Cut it, and start at paragraph two.

**The neat bow.** A last paragraph that summarizes everything and gives a lesson. Cut it, and end on the last real point.

## 4. Punctuation

- No em dashes (—), no spaced en dashes ( – ), no double hyphens (--), and no spaced hyphens used as dashes. Use a comma, a period, a colon, or parentheses, or rewrite.
- Semicolons: avoid unless the profile shows the writer uses them.
- No "!!" or "?!". Use few exclamation marks overall.
- No emoji in articles.
- Colons: avoid the "The answer is simple:" reveal.

## 5. Structure variety (the 40-sentence rule)

The linter reduces each sentence to a skeleton of word classes, for example `D W A V W` (determiner, noun, auxiliary, adverb, adjective) or `P E R D W` (pronoun, past verb, preposition, determiner, noun). Two sentences with the same or nearly the same skeleton within 40 sentences count as a repeat. So do two sentences opening with the same two words.

Ways to vary a sentence's skeleton:

- Move a time or condition to the front: "By Friday, ..." / "If the order's late, ..."
- Start with the object or a quote: "Three hundred dollars, she wanted."
- Use a different subject type: a person, a number, a place, a pronoun, a gerund ("Waiting for the bus was the worst part.")
- Change the sentence type: question, imperative, exclamation (sparingly), fragment (once in a while, and each fragment a different shape).
- Join two short sentences with "and", "but" or "because". Or split a long one.
- Put an aside in parentheses.
- Use a subordinate clause: "Although...", "Once...", "Since..."
- Use dialogue or a reported thought.

Do not fix a repeat with synonyms. "The cat sat on the mat" and "The dog lay on the rug" are the same skeleton.

## 6. Things that make prose sound human (do these)

- Specific numbers, names, places, dates, prices, times.
- A real opinion, stated without hedging, and hedging only where the writer is truly unsure ("I think, but I haven't checked, that...").
- Small asides and second thoughts in the writer's style.
- Uneven paragraph lengths, including the occasional one-liner.
- Contractions, at the rate the writer uses them.
- Concrete verbs: "slammed", "skimmed", "haggled", instead of "engaged with", "interacted with".
- Leaving things out. Not every point needs a caveat, and not every section needs a conclusion.
