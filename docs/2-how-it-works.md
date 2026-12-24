# How it works

## Overview

Presque will compare two photos of you: one as you are, and one where you look older. It takes only **the difference** between them, and paints that onto your live face. So your real eyes, your smile, and your timing stay yours.

## Outline

- **[The idea](#the-idea):** makeup, not a mask.
- **[Step by step](#step-by-step):** what happens to each picture.
- **[Why not just swap the face](#why-not-just-swap-the-face):** and what we do instead.
- **[What is hard](#what-is-hard):** where it will look wrong.
- **[Words](#words):** every special word on this page.

## The idea

Think of a makeup artist. They don't put a photo on your face. They add grey here, and a line there, and you still move your own face.

A rubber mask hides your face. Makeup changes it. Presque is makeup.

## Step by step

Before the call, once:

1. The app takes a photo of you: the *before* photo.
2. An image program on your own PC makes an older version of it: the *after* photo.
3. Presque compares the two, and keeps only what changed.

During the call, about 30 times a second:

1. **Find.** It finds 478 points on your face. Point 1 is always the tip of your nose, and point 13 is always your upper lip.
2. **Calm.** The points shiver a tiny bit, also when you sit still. So it mixes each new guess with the last ones. When you move, it stops mixing, or the paint would be late.
3. **Bend.** It bends the changes, so that they fit how you look right now. Think of a drawing on a balloon: when the balloon moves, the drawing moves with it.
4. **Paint.** It paints them onto the picture, and fits them to the light in your room.

**Today, the photo, "find", and "calm" are built.** [Take your photo](3-take-your-photo.md) shows the first one. The rest is in [the plan](PLAN.md).

## Why not just swap the face

Many programs paste a whole other face over yours. Those can put anybody's face on anybody, also without asking them. Presque is built the other way round: it starts from the person in front of the camera, and only adds a change to that person.

## What is hard

| Hard for the program | Why |
| --- | --- |
| Turning your head | One photo doesn't show the side of your face |
| The far side of a turned head | The points are guessed there, as if your head were made of glass. So Presque checks which parts face the camera, and leaves out the others. |
| A hand in front of your mouth | The paint doesn't know about the hand |
| Taking a beard away | The camera has never seen your chin, so the program has to invent it |
| Beard and hair edges | They aren't smooth, and an edge that is a little off looks fake |

## Words

| Word | In plain words |
| --- | --- |
| Frame | One picture of a video. Your camera makes about 30 each second. |
| Landmark | One of the 478 points on a face. The code calls them "points". |
| Model | A file of numbers that a computer learned from many examples. Ours learned where the parts of a face are. |
| Offline | It works without internet |
| Pixel | One tiny colored square of a picture |
| Real time | It happens while you move, not afterwards |
| Test | A small program that checks if our program does the right thing |
