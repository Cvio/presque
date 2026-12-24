# The plan

## Overview

We build in seven small steps. Each one gives you something to look at, and each one says when it is done. If a step doesn't work well enough, we stop there and fix it, because the next one stands on it.

## Outline

- **[The steps](#the-steps):** what we build, and how we know that it works.
- **[Numbers to stay under](#numbers-to-stay-under):** speed and shaking.
- **[Putting it together](#putting-it-together):** with the voice.
- **[Open questions](#open-questions):** what we don't know yet.

## The steps

| Step | What we build | It is done when |
| --- | --- | --- |
| **1. Find the face** | 478 points on the face, and a mask of lines | The points move with a moving face, and don't shake. **Done:** the tests pass, and a person tried it live. Their still face shivered by 0.5 pixels before the calming, and 0.1 after it. |
| **2. The "before" photo** | The app waits until you look straight at it, with a calm face and even light. Then it takes the photo. | It refuses a turned head, closed eyes, and a dark picture. The tests pass. **Still open: a person tries it.** |
| **3. Paint the change** | Compare before and after. Bend the difference onto the live face. | A dot that we draw on the "after" photo stays at the same place on a moving face |
| **4. Make it look real** | Fit the light and the colors, and soften the edges | A person looks at it live, and sees no edge from a normal distance |
| **5. Into a video call** | One line of code in another app. The picture and the changed voice stay in sync. | A flash and a click that go in together come out together |
| **6. Change the shape** | Also move parts, such as the nose or the jaw | The moved parts stay in place when the head turns a little |
| **7. Cartoon faces** | A drawn character that copies your mouth, eyes, and eyebrows | It opens its mouth when you do |

**Why "older" first?** Growing older is mostly paint: grey hair, lines, and shadows. It needs steps 1 to 4. Changes of shape need step 6 as well.

## Numbers to stay under

| What | Limit | Why |
| --- | --- | --- |
| Time for each picture | 33 ms | A camera makes about 30 pictures a second |
| Shaking of a face that sits still | 1 pixel | More than that looks like the paint is swimming |
| Extra delay in a call with a changed voice | 0 ms | See below |

## Putting it together

Presque takes a picture and gives a picture back. It knows nothing about sound or calls. So any app can use it.

The first one is a video app that also changes the voice, with Dareda, our other project. The voice is always about 160 ms late, so the picture already waits that long. Presque can work during that wait, and then it adds no delay.

## Open questions

- **Does the image program keep the face in the same place?** The before and after photos must fit exactly. If the eyes move, the paint is in the wrong place.
- **Can the face and the voice run on one PC at the same time?** Both need the processor.
- **How far can you turn your head** before one photo isn't enough? A photo from the front hardly sees the sides of the face. If that shows, we take two more photos: a little to the left, and a little to the right. We try the front alone first, because all three older versions would have to look like the same person.
