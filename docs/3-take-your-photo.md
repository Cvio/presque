# Take your photo

## Overview

The program helps you to take a good photo of yourself, and presses the button by itself. This is the *before* photo: the calm picture of you that every change can start from. It takes about 2 minutes.

## Outline

- **[Before you start](#before-you-start):** what to take off, and where to sit.
- **[Take it](#take-it):** one command.
- **[What it checks](#what-it-checks):** and why.
- **[Where the photo is](#where-the-photo-is):** and how to delete it.
- **[If it is never happy](#if-it-is-never-happy):** the space bar.

## Before you start

- **Take off** your headset, your glasses, and your hat. Whatever is in the photo gets painted onto you later.
- **Sit where you sit in a video call,** with the same camera.
- **Light from the front** is best: a window or a lamp behind the camera, not behind you.

You need everything from [Try it](1-try-it.md) first.

## Take it

In the `presque` folder:

```powershell
uv run python tools/take_photo.py
```

**You should see** yourself, like in a mirror. The big yellow line says what to do next, such as "Come a little closer". When everything is right, it turns green and counts down from 3.

Then it shows you the photo:

| Key | What it does |
| --- | --- |
| Enter | Keep it |
| `r` | Take another one |
| `q` | Stop, and save nothing |

If a key does nothing, click on the window first.

## What it checks

| It wants | Because |
| --- | --- |
| No spots that are too bright | They are plain white, so your skin is lost there. This is the most common problem: a lamp that is too close or too strong. |
| Enough light, and the same on both sides | A shadow in the photo would be painted onto you, wherever you sit |
| Your face not too small, and in the middle | As large as in a call is enough |
| Your head straight, looking into the camera | The program then sees both sides of your face equally well |
| Eyes open, and mouth closed | That is the calm face that every other face starts from |
| That you hold still | Otherwise the photo is blurred |

A blink during the countdown is fine. It never picks a picture with closed eyes.

## Where the photo is

It is `photos/before.png` in the `presque` folder, on your PC only. Git ignores that folder, so the photo can't get into the project by accident.

If you take a new one, the old one stays, and is called `before_old_1.png`. Delete the files whenever you like.

## If it is never happy

Press the **space bar**. It then takes the photo as it is. Some rooms are dark, and some faces are different from what we expected.

Please write down what it kept asking for. The limits are our first guess, and that is how we make them better.
