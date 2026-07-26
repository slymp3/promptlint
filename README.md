# promptlint

A CLI that lints a prompt the way a linter checks code — flagging vague
language, missing output format, unstated persona, and other things that
quietly make LLM output less consistent.

## Why

Most "prompt engineering" advice is a blog post you read once and forget.
This turns a handful of those rules into something you can actually run —
in a terminal, in CI, or as a pre-commit hook on a `/prompts` folder.

## Install

```bash
git clone https://github.com/slymp3/promptlint
cd promptlint
pip install -e .
```

## Use

```bash
promptlint examples/weak_prompt.txt
```
```
promptlint score: 57/100
  [medium] vague_language: Vague filler words found (maybe, something, stuff) — consider replacing with specifics.
  [medium] output_format: No output format specified (e.g. JSON, markdown, bullet list, table).
  [medium] multiple_questions: 3 question marks — multiple asks in one prompt increase ambiguity risk.
  [low   ] role: No role/persona set (e.g. 'You are a ...') — often improves tone consistency.
```

```bash
promptlint examples/strong_prompt.txt
```
```
promptlint score: 100/100
  no issues found — looks solid.
```

Also works with inline text or stdin:

```bash
promptlint --text "write something good idk"
cat prompt.txt | promptlint -
```

Exits non-zero when the score is below 70, so it's usable as a CI gate on a
prompts repo.

## Rules it checks

| Rule | Catches |
|---|---|
| `length` | Prompts too short to carry enough context, or needlessly long |
| `vague_language` | Filler like "something", "stuff", "kind of", "whatever" |
| `output_format` | No requested format (JSON / markdown / table / bullets) |
| `examples` | Long, detailed prompts with no example given |
| `role` | No persona/role set ("You are a ...") |
| `multiple_questions` | Several distinct asks bundled into one prompt |
| `step_guidance` | Complex multi-part tasks with no step-by-step ask |

Each rule is one function in [`promptlint/rules.py`](promptlint/rules.py) —
adding a new one is: write a function, add it to `ALL_RULES`.

## What this isn't

Not a semantic prompt-quality model — no LLM call happens, it's pure
pattern-matching on the text. That's deliberate: it's instant, free, and
deterministic, which is what you want in a CI check. It won't catch
"this prompt is factually confused," only structural weaknesses.

## License

MIT
