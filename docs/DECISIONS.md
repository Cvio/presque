# Decisions

## Overview

Every choice we made, in one line, with the reason. If you want to change one, add a new line that says so. Don't change an old one.

## Outline

- **[The list](#the-list):** all choices, oldest first.

## The list

| # | Choice | Why |
| --- | --- | --- |
| D1 | A project of its own. Other apps use it. | A problem with the face then can't break the voice or the call, and each part can be used alone. |
| D2 | It changes the face of the person in front of the camera, and the app takes the "before" photo itself | So it isn't a tool for putting on somebody else's face. The camera and the light fit too. |
| D3 | Realistic faces are for adults only. Children get cartoon faces. | A child's realistic face should not be changed or passed around. |
| D4 | Paint only the difference between two photos | The person's own eyes, mouth, and expressions stay |
| D5 | Everything runs on the user's own PC, with no internet after the setup | A face is private |
| D6 | Tests use a face that is drawn by code | No photo of a real person is ever needed in the project |
| D7 | The pages are written for people of every level, also none | People can help from the first day |
| D8 | Calm the points, a lot when they are still, and hardly when they move | The first person who tried it saw the lines shiver. Our test with a drawn face hadn't shown that. Shivering lines are fine, but shivering wrinkles look alive. |
| D9 | Leave out the parts of the face that turn away from the camera | On a turned head, the far edge was drawn across the far eye. The points were right, but that part is hidden behind the nose. |
| D10 | Calm by how far a point jumps, not by how fast it moves. Changes the method of D8. | A person saw the eyes and lips arrive late in quick turns. Measuring speed takes a moment, so the start of a movement was up to 18 pixels late. Our test had skipped that moment. |
| D11 | Look at each picture alone, without the finder's video mode | That mode smooths the points too, and was 2 to 3 pixels late by itself. It costs about 2 ms more for each picture. |
| D12 | The program takes the photo by itself, but the space bar always takes it anyway | People can't press a button and hold still. And a program that is never happy is worse than a photo that isn't perfect. |
| D13 | A new photo never replaces an old one | A good photo is hard to get twice |
| D14 | Ask about the light first, and be less strict about the distance | The first person's camera is high and far away. The program kept saying "come closer", and never got to the real problem: 29% of the skin was plain white. |
| D15 | Never change the camera's own settings | We tried to turn down its brightness from the program. One way of going back to automatic didn't work, and other apps use the same camera. |
| D16 | Change the live picture directly, with code. No second photo is needed. Changes D4 for everything that is only paint. | It can't put things in the wrong place, it needs no graphics card, and it starts at once. The two photos of D4 are still the plan for bigger changes. |
| D17 | One slider for each part, as on a character screen. "Older" and "younger" are only mixtures. | People want to choose for themselves, and to save what they made |
| D18 | The screen is a page that only this PC can open, made with Python's own web server | No new package, and sliders look and work better there than in a camera window |
| D19 | A second model says what is face, hair, or clothes | The first person who used it live saw gray on a black sweater, and a dark edge under the jaw. One fixed outline can't solve both. |
| D20 | That model runs in the background, and its last answer follows the face | It is too slow for every picture |
| D21 | A large face is worked on as a smaller copy, and only the change is added to the sharp picture | So the time stays the same, however close somebody sits |
