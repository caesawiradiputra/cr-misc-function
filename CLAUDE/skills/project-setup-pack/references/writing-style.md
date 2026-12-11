# Writing style

## Simplified Technical English (replies to the owner)

1. Short sentences: about 20 words or fewer for an instruction, 25 for a
   description.
2. One idea per sentence.
3. Active voice: "The script deletes the branch", not "The branch is deleted".
4. Common words. Use the same word for the same thing every time.
5. Steps that the reader must do are a numbered list, one action per step.
6. Lead with the answer or the decision needed. Then the reason.
7. Give a recommendation, not a menu of options.
8. Name files, commands and endpoints exactly, in backticks.
9. Times in `{{TIMEZONE}}`.

Why: the owner reads on a phone, between other work, maybe not in a first
language. Plain text is read faster and misread less.

## The word check

- Keep an agreed word list (the UI words and a glossary).
- When the owner uses a wrong word, a typo or a word that differs from the
  agreed list, ask: "Do you mean X or Y?" before acting. Why: one wrong word
  can build the wrong feature.
- Process words (the names of steps and records, such as follow-up, task,
  visit) stay the same word in every UI language, if the owner chose that.

## Docs and UI text

- Every user-visible string goes in each of `{{UI_LANGUAGES}}`. No hard-coded
  UI text.
- Plain words for non-technical readers: say what the user sees, not how the
  code works.
- Status words: Built, At go-live, Later (see `docs-and-memory.md`).
