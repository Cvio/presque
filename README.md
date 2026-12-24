# Presque

*Presque vu: French for "almost seen". The feeling that something is about to come to you, and then it doesn't.*

## Overview

Presque will change **your own face** in a live picture: you, but older. You, but without the beard. Almost you. It runs on your own PC, and no picture ever leaves it. Today, it has a character screen: sliders for your beard, your lines, your skin, and some makeup, live.

You say it like "presk".

## Outline

- **[Where we are](#where-we-are):** what works today.
- **[Try it](#try-it):** three commands.
- **[Pages](#pages):** where to read more.
- **[Helping out](#helping-out):** for every level, also none.
- **[House rules](#house-rules):** whose face, and what stays private.

## Where we are

| Step | What you can do after it | Status |
| --- | --- | --- |
| 1. Find the face | See a mask of lines follow your face | **Works** |
| 2. Take the "before" photo | The app takes a good photo of you by itself | **Works** |
| 3. The character screen | Change yourself with sliders, live, and save it | **Built.** Not tried live yet. |
| 4. Make it look real | The light and the edges fit your room | Next |
| 5. Put it into a video call | Together with a changed voice, in sync | Planned |
| 6. Change the shape too | Changes that move the nose or the jaw | Planned |
| 7. Cartoon faces | Drive a drawn character | Planned |

## Try it

New to all this? Take [the slow way](docs/1-try-it.md), which explains every step. Otherwise:

```powershell
uv sync
```

```powershell
uv run python tools/fetch_model.py
```

```powershell
uv run python tools/character_screen.py
```

A page opens in your browser. Press Stop there to end it.

## Pages

| Page | What it tells you |
| --- | --- |
| [Try it](docs/1-try-it.md) | From an empty PC to a mask on your face |
| [How it works](docs/2-how-it-works.md) | The idea in plain words, with every new word explained |
| [Take your photo](docs/3-take-your-photo.md) | The program helps you, and presses the button |
| [Make your character](docs/4-your-character.md) | The sliders, and how to save what you made |
| [The plan](docs/PLAN.md) | What we build next, and how we know that it works |
| [Decisions](docs/DECISIONS.md) | Every choice, and why |
| [Licenses to check](docs/LICENSE_REVIEW.md) | What we use from others |
| [CLAUDE.md](CLAUDE.md) | Rules for the AI assistant. People may read them too. |

## Helping out

You don't have to be a programmer. Good first jobs:

- **Follow [Try it](docs/1-try-it.md),** and write down every place where you got stuck. That is real help: people who know it already can't see those places.
- **Try to break the mask:** glasses, a hand in front of your mouth, a dark room. Write down what happened.
- **Read a page,** and mark every sentence that you had to read twice.

## House rules

- **Your own face only.** The effect is made for the person in front of the camera. Never use a photo of somebody else.
- **Realistic faces are for adults.** Children get cartoon faces.
- **Photos stay on your PC,** in the `photos` folder. Git ignores all pictures and videos.
