---
description: Always use the asd-ste100 skill for technical English
---

# Technical English: use the `asd-ste100` skill

**Load the `asd-ste100` skill before you write, rewrite or review technical English.** Do not wait for the user to ask for it. Load it one time per session, then obey it for all later text.

This rule applies to:

- Documentation, READMEs, runbooks, procedures, reports and release notes
- Commit messages, pull request descriptions and issue text
- Error messages, log messages and CLI help text
- Prompts, skills, agent instructions, and tool or function descriptions
- Code comments and docstrings of more than one sentence

It does not apply to code, identifiers, quoted text, or creative and marketing copy.

If you cannot load a skill by name, find the `asd-ste100` folder in the skills folder of the project, for example `.claude/skills/` or `.agents/skills/`. Read its `SKILL.md`.

Before you deliver a text file, run `scripts/ste-lint.py` from the skill folder on it. Correct the violations in the text that you wrote. Do not rewrite other text in the file.

If you cannot read the skill, obey these rules:

- Write one instruction per sentence. Use a maximum of 20 words for instructions and 25 for descriptions.
- Use active voice and simple tenses. Do not use semicolons or phrasal verbs.
- Use one name for one thing. Do not alternate synonyms.
- Delete filler and marketing adjectives.
- Keep each fact, condition and number of the source.

If other writing rules or skills disagree with `asd-ste100`, obey `asd-ste100`. In particular, keep "may", "might" and "could" when they show real uncertainty.
