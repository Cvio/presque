# CLAUDE.md: Presque

## Overview

Presque changes the user's own face in a live picture, offline, on their own PC. Work test-first, one small step at a time, and teach the developer you're working with as you go.

## Outline

- **[Read first](#read-first):** where the facts are.
- **[Writing](#writing):** for people of every level.
- **[Hard rules](#hard-rules):** things you never do.
- **[Working](#working):** tests, commits, and pushes.

## Read first

[The plan](docs/PLAN.md), [the decisions](docs/DECISIONS.md), and [how it works](docs/2-how-it-works.md).

## Writing

- Every page has an Overview, an Outline with links, and then the details in the same order.
- Write for somebody who has never programmed. Plain words, short sentences, and one idea in each.
- Explain a special word the first time you use it, and add it to the word list in `docs/2-how-it-works.md`.
- After every command, say what the reader should see.
- Messages on the screen are writing too. Say what is wrong, the likely reason, and what to do next. Hide the notes that only a library's makers need.
- No promises about things that aren't built. Say "planned".

## Hard rules

**Faces**

- The effect is only for the person in front of the camera. Never build a way to put one person's face on another person.
- Realistic changes are for adults. Children get cartoon faces only.
- Never build anything sexual, and nothing made to humiliate a person.
- Photos and videos of people never go into Git, a test, a doc, or a message. Tests use `tests/drawn_face.py`.

**No outside contact**

- Never contact, message, post, comment, or open issues anywhere, for any reason. Never draft such messages either.

**Other**

- No network calls in the program. Only `tools/fetch_model.py` downloads, once.
- Never write a developer's name or personal details in docs, code, or tests.
- Never make a license judgment. Add new things to `docs/LICENSE_REVIEW.md` for a person to check.
- Don't add a package without asking.

## Working

- Write the test first, see it fail, then write the code.
- Run everything with `uv run pytest`. Never say that a test passed without running it.
- One commit for each small step. Push only when the developer says so.
- Log each choice in `docs/DECISIONS.md`.
