# Make your character

## Overview

The character screen changes your own face with sliders, live, like at the start of a video game. Make yourself older, younger, or freckled, and save what you like. It opens in your browser, and works only on your PC.

## Outline

- **[Start it](#start-it):** one command.
- **[The screen](#the-screen):** what everything does.
- **[Save a character](#save-a-character):** and use it again.
- **[Where things are saved](#where-things-are-saved):** and what is never saved.
- **[What it can't do](#what-it-cant-do):** so that you don't search for it.
- **[If something goes wrong](#if-something-goes-wrong):** the usual problems.

## Start it

You need everything from [Try it](1-try-it.md) first. Then, in the `presque` folder:

```powershell
uv run python tools/character_screen.py
```

**You should see** `READY`, and then a page in your browser with your camera's picture.

No camera at hand? Add ` --photo` to the command. It then uses [your photo](3-take-your-photo.md).

## The screen

**Start from** has ready-made mixtures. "You" puts everything back.

| Slider | To the left | To the right |
| --- | --- | --- |
| Hair, beard, eyebrows | Darker | Gray |
| Lines | Smoother skin | Deeper lines, and new ones |
| Under the eyes | Awake | Tired |
| Skin | Fresh | Pale |
| Freckles, lipstick, eye shadow, blush | None | A lot |

The middle of the first six is always the real you. Double-click a slider to go back there. The small colored boxes choose the colors.

| Button | What it does |
| --- | --- |
| Show the real me | Turns the character off and on, to compare |
| Follow my face | Zooms in, and moves with you |
| Take a picture | Saves what you see now |
| Stop | Ends the program, and lets go of the camera |

## Save a character

Type a name, and press Save. It appears under "My characters". Click on it to use it, and on the `×` to delete it.

If you save the same name again, the new one replaces the old one.

## Where things are saved

| What | Where |
| --- | --- |
| Your characters | In the folder `characters`. They are only numbers and colors, with no picture. |
| Pictures you take | In the folder `photos` |

Git ignores both folders. The live video is never saved, and nothing leaves your PC.

## What it can't do

- **Take a beard away.** It is makeup, and makeup can't remove hair.
- **Change the shape of your face.** That is planned.
- **Fix a very bright picture.** Plain white skin has no lines to make deeper.

## If something goes wrong

| What you see | What to do |
| --- | --- |
| `No camera works right now` | The message says why. Often, a video call still has the camera. |
| `Port 8082 is taken` | Presque is running already. Close that one first. |
| The picture is jumpy | Close games and other big programs |
| A part of your clothes turns gray, or a part of your beard doesn't | Turn on more light, and move a little. If it stays, take a picture of it, and tell the developers. |
| `isn't there. Get it with ...` | A new file is needed since you last used it. Run the command in the message. |
