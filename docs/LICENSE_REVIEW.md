# Licenses to check

## Overview

What we use from others, and what it says about its license. This is a list for a person to check. It makes no judgment.

## Outline

- **[The list](#the-list):** packages and files.

## The list

| What | Used for | What it says | Checked by a person |
| --- | --- | --- | --- |
| `mediapipe` 1.5.0 | Finds the points of a face | Its package names Apache 2.0 | No |
| `face_landmarker.task` | The file that `mediapipe` needs. Downloaded, never in Git. | Not looked up yet. `tools/fetch_model.py` has its address. | No |
| `selfie_multiclass.tflite` | Tells face, hair, and clothes apart. From the same maker. Downloaded, never in Git. | Not looked up yet. `tools/fetch_model.py` has its address. | No |
| `opencv-contrib-python` 5.1.0 | Reads the camera, and draws | Its package names Apache 2.0 | No |
| `numpy` 2.5.5 | Calculates with pictures | Its package names BSD-3-Clause, 0BSD, MIT, Zlib, and CC0-1.0 | No |
| `pytest` 9.2.0 | Runs the tests. Never ships. | Its package names MIT | No |

`mediapipe` brings more packages with it. They are in `uv.lock`, and aren't in this list yet.
