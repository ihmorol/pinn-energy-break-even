# Break-even explainer

A narrated video and a matching animated deck about the whole study: why we do it, the method, the code, the W0 pilot and what is still open.

| File | What it is |
| --- | --- |
| `video.mp4` | The narrated film, 17 min 49 s, 1920 × 1080. It is not in Git, because it is over the 100 MB file limit of GitHub. The steps below build it |
| `deck.pptx` | The same 28 stations as slides. One click is one beat, and the full narration is in the notes |
| `script.md` | Narration, captions, sources and code lines. It is generated, so do not edit it |
| `content.json` | All words, numbers and code line references. Edit this file |
| `scenes.mjs` | One picture per station, used by both the film and the deck |
| `fonts/` | Poppins and JetBrains Mono with their licences (SIL Open Font License) |

Install the fonts in `fonts/` before you open the deck. Without them the slides still work, but the letters look different.

## Status of the numbers

- The W0 numbers are measured pilot results.
- The W1 numbers come from preparation runs. They are estimates.
- Station 18 uses made-up numbers, and it says so on the screen.
- There is no break-even result yet. The 5.1 million in station 23 is a lower limit for W0.

Code lines are read from commit `7e5f28c`, so they do not change when the code moves on.

## Build it again

```sh
npm install
python -B -X utf8 docs/figures/break-even-explainer/build_script.py   # from the repository root
node voice.mjs 0 1
sh finish.sh
sh build_deck.sh <python with lxml> <scripts folder of the pptx skill>
```

The voice is Kokoro 82M (`af_heart`, Apache 2.0), run on this computer. The quiet music and the sounds are made in `sound.mjs`. The icons are from Tabler (MIT).
