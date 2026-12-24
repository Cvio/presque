# Try it

## Overview

In about 15 minutes, you see a mask of colored lines on your own face, live. It follows you when you move. You need a Windows PC and a camera, and no experience.

## Outline

- **[Step 1](#step-1-open-powershell):** open PowerShell.
- **[Step 2](#step-2-install-uv):** install one helper program.
- **[Step 3](#step-3-go-to-the-folder):** go to the folder.
- **[Step 4](#step-4-get-the-parts):** get the parts.
- **[Step 5](#step-5-look-at-yourself):** look at yourself.
- **[If something goes wrong](#if-something-goes-wrong):** the usual problems.
- **[Try to break it](#try-to-break-it):** a small experiment.

## Step 1: Open PowerShell

*PowerShell* is a window where you type commands, instead of clicking. Press the Windows key, type `powershell`, and press Enter.

To run a command from this page, copy it, click into the window, press Ctrl+V, and then Enter.

## Step 2: Install uv

*uv* gets Python and everything else that the project needs. *Python* is the language that Presque is written in.

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Close PowerShell, and open it again. Then check:

```powershell
uv --version
```

**You should see** `uv` and a number.

## Step 3: Go to the folder

`cd` means "go to this folder". If your copy is somewhere else, type that place instead:

```powershell
cd D:\AI_Data\projects\presque
```

**You should see** the folder's name at the start of the line.

## Step 4: Get the parts

```powershell
uv sync
```

This gets the program's building blocks. The first time can take a few minutes. Then get the file that knows what faces look like:

```powershell
uv run python tools/fetch_model.py
```

**You should see** `Done:` and the name of the file. If you have it already, you see `It is there already`.

## Step 5: Look at yourself

```powershell
uv run python tools/live_mask.py
```

**You should see** a window with your camera's picture, like a mirror. Lines follow your eyes, eyebrows, lips, and the edge of your face. Nothing is saved.

Press `s` to turn the calming off and on. With it off, the lines shiver a little more. The two numbers at the top say how much, in pixels, without the calming and with it. They are for a still face, and they are always both there.

Click on the window and press `q` to stop.

## If something goes wrong

| What you see | What to do |
| --- | --- |
| `Camera 0 gives no picture` | Another app uses it. Close it completely, also next to the clock at the bottom right. Video call apps often stay open there. |
| `Camera 1 is almost black` | That is often the camera of a closed laptop. If you have no other one, open the laptop. |
| You see the wrong camera | Add ` --camera 1` to the command, or another number |
| `face_landmarker.task isn't there` | Do step 4 again |
| `uv` isn't found | Close PowerShell and open it again |
| No lines | Turn on a light, and look at the camera |

## Try to break it

Turn your head slowly to one side. When do the lines let go? Try a hand in front of your mouth, glasses, or less light.

Those are the places where the older face will have trouble too. If you write them down, you have made your first contribution.

**Next:** [How it works](2-how-it-works.md), or [take your photo](3-take-your-photo.md)
