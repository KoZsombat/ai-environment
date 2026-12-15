# Technical writing

Rules for docs, READMEs, runbooks, error messages and release notes. Apply after the unslop rules in the skill body; those cut AI patterns, these make the text usable.

## Pick one mode per page

Diátaxis sorts documentation by what the reader needs. Choose one mode for the page. Do not mix modes in one section: a tutorial that stops to explain the architecture loses the reader.

| Mode | Reader needs | Shape | Test |
|---|---|---|---|
| Tutorial | to learn by doing | numbered steps with a result each | a beginner finishes it without a question |
| How-to | to reach a goal | steps in order, one goal | names its goal in the title, starts at "assuming X" |
| Reference | facts to look up | tables, signatures, defaults | every entry is true and complete, no opinion |
| Explanation | to understand why | prose, diagrams, tradeoffs | answers "why" and links to the other three |

Titles say the mode: "Tutorial:" not needed; "Install X" (tutorial), "Configure Y for Z" (how-to), "Flags" (reference), "How the queue works" (explanation).

## Google style

- Active voice. "The client sends the request", not "the request is sent by the client".
- Present tense. "The command writes the file", not "will write".
- Second person. "You can set", "run the command". Address the reader as "you".
- Sentence case for headings, titles, table headers and list items.
- One term per concept, used the same way everywhere.
- Spell out a term at first use, then use the short form.
- Numbers as digits for facts and measurements; start a sentence with a word, not a digit.
- Commands, filenames, flags, and code in backticks. Do not backtick a product name.
- Contractions are fine. Avoid "please", "simply", "just", "easy", "obviously".

## Simplified technical English

- One instruction per sentence. A step that contains "and then" becomes two steps.
- Keep sentences short. Split a sentence that needs a comma to survive.
- Use the approved word: "start" not "initiate", "use" not "utilize", "make" not "facilitate", "before" not "prior to", "about" not "approximately" when a rough figure is fine.
- Use the same verb for the same action. Do not rotate synonyms for variety.
- Avoid noun stacks ("user profile update failure handler") and hidden verbs ("perform an installation" becomes "install").
- No idiom, metaphor, or humor. It does not translate.
- State the condition before the action: "If the build fails, run `make clean`."
- Warnings before the step they guard, not after.

## Structure

- Begin with the result the reader gets, then the steps.
- Prerequisites in one short list before the first step.
- One action per numbered step. Expected output follows the step as indented text or a fenced block.
- Link deeper reading at the end under "Next" or "See also".
- Keep line length readable; one sentence per line in source makes diffs small.
- Do not restate what the code, CLI help, or type signature already shows. Say how to use it, when to use it, and what breaks.

## Error messages

- Say what happened, why, and the next action. One sentence each, no stack trace in the user line.
- Name the exact input, file, or flag that failed.
- Use the same wording in the message as in the docs so a search finds it.

## Checklist before publishing

1. One mode on the page, and the title names it.
2. Every step has one action and a verifiable result.
3. Active voice, present tense, second person.
4. Headings and table text in sentence case.
5. No word that has a plainer synonym.
6. No sentence the reader must read twice.
7. Every claim is true today; delete or fix the stale ones.
