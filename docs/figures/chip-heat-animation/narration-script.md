# Voice-over script for the chip heat video

This script fits [chip-heat.mp4](chip-heat.mp4) (134 s). The video has no sound. A voice is optional: the labels and charts work alone. If you add one, make one audio clip per block below with a text-to-speech tool, then place each clip at its start time in a video editor.

The blocks are short on purpose. At a calm speed (about 140 words per minute) each block ends one or two seconds before the next chapter starts. If a clip runs long, cut the sentence in brackets first. For the facts behind each line, see the [video guide](video-guide.md).

Pronunciation notes for the voice tool:

- "W0" and "W1": write them as "W zero" and "W one" in the text you paste.
- "ΔT": "delta T". "θ": "theta". "PINN": "pin".
- "mW": "milliwatts". "K": "kelvin". "mm": "millimetres".
- "L-BFGS": "L B F G S".

## Script with times

### 0:00 · The chip (18 s)

This is a stacked chip, one millimetre wide, with three layers. The bottom layer moves heat twenty times more easily. Ten heat sources in the middle layer give thirteen milliwatts. The top and bottom faces are cooled.

### 0:18 · Heat turns on (16 s)

The power turns on. Heat spreads, and the streaks show where it flows. The hottest point settles at twelve kelvin. Thirteen milliwatts go in, and thirteen come out. (The time axis is only for illustration.)

### 0:34 · Inside (13 s)

We cut the chip open. The hottest point is where two sources overlap. The temperature hardly changes in the bottom layer, and falls through the top layer.

### 0:47 · Cooling (31 s)

These are the two parameters: how strongly the top and bottom faces are cooled. With weak cooling on both, the hottest point reaches twenty-two kelvin. With strong cooling on both, it drops below nine. Strong bottom cooling helps more, because the path down is short and easy. Every point in this square is a separate problem. (A classical solver pays for each one. A trained network pays once.)

### 1:18 · W zero versus W one (12 s)

On the left, W zero, the pilot chip. Its heat changes only with height. On the right, W one, the main problem, in 3D.

### 1:30 · New layout (12 s)

The sources slide into a spread-out layout and back. The hottest point drops by almost half a kelvin. This layout is made up.

### 1:42 · What the PINN learns (24 s)

A physics-informed neural network learns from the equation alone. It takes height and the two cooling values, and gives the temperature rise. At these points it is checked against the heat equation and the cooling rules. This short demo gets close but misses the target. The error stays high at the heat sheet edges. (Not a study result.)

### 2:06 · End (8 s)

The study measures when that one training cost is worth it, in energy and time.

## Plain text to paste

The same text without headings, with each block on its own line. Leave out the brackets if you need shorter clips.

```text
This is a stacked chip, one millimetre wide, with three layers. The bottom layer moves heat twenty times more easily. Ten heat sources in the middle layer give thirteen milliwatts. The top and bottom faces are cooled.

The power turns on. Heat spreads, and the streaks show where it flows. The hottest point settles at twelve kelvin. Thirteen milliwatts go in, and thirteen come out. (The time axis is only for illustration.)

We cut the chip open. The hottest point is where two sources overlap. The temperature hardly changes in the bottom layer, and falls through the top layer.

These are the two parameters: how strongly the top and bottom faces are cooled. With weak cooling on both, the hottest point reaches twenty-two kelvin. With strong cooling on both, it drops below nine. Strong bottom cooling helps more, because the path down is short and easy. Every point in this square is a separate problem. (A classical solver pays for each one. A trained network pays once.)

On the left, W zero, the pilot chip. Its heat changes only with height. On the right, W one, the main problem, in 3D.

The sources slide into a spread-out layout and back. The hottest point drops by almost half a kelvin. This layout is made up.

A physics-informed neural network learns from the equation alone. It takes height and the two cooling values, and gives the temperature rise. At these points it is checked against the heat equation and the cooling rules. This short demo gets close but misses the target. The error stays high at the heat sheet edges. (Not a study result.)

The study measures when that one training cost is worth it, in energy and time.
```
