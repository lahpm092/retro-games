# KITO: Isle of Suns

A free-roaming 3D island game in a 4 MB Super Nintendo cartridge image. It needs no helper chip: no Super FX, no SA-1.

It takes on a technical dare: how much of a Nintendo 64 style collectathon can be squeezed onto the console before it? The hero, island, objects and music are original. Nothing in it comes from a commercial game.

![stills](deliverable/kito_stills.png)

## Play

Open `deliverable/kito.sfc` in an SNES emulator. Find 8 sun stones and 100 seeds.

| Button | Does |
|---|---|
| D-pad | run, swim |
| B | jump; hold it in the air to glide on the scarf |
| A | tail spin (beats the crabs) |
| Y | roll |
| **X (hold)** | **drag the sun across the sky** |
| L / R | turn the camera |
| Start | begin |

One stone only shows itself at night.

- `deliverable/kito_showcase.mp4`: one minute, one unbroken take
- `deliverable/kito_full_playthrough.mp4`: everything collected, with the ending

Both films were recorded from the emulator while a script pressed the pad. Nothing was edited in.

## How it fits

| What | Uncompressed | In the cartridge | How |
|---|---|---|---|
| The island, 256 × 256 cells | – | 64 KB heights + 64 KB colours | one byte each per cell |
| Its light at 64 times of day | 8 MB (2 bytes a cell) | the same 64 KB of colours + 64 KB of palettes | every cell's whole day is one of 127 curves, so moving the sun is only a palette change |
| Two coarser copies for the distance | | 192 KB more | the maps are stored twice, so a look past the edge wraps round: 640 KB in all |
| The 3D camera | | 1.28 MB of machine code | 768 headings, each unrolled into its own program |
| Kito's animation: 57 poses seen from 32 directions | 1,116 KB (969 pictures, the rest are mirrored) | 266 KB | every picture is spelled with 36 tiles from a shared alphabet of 6,144; the console copies them straight from the cartridge to video memory |
| Palms | | 21 KB | compiled drawing code |
| Music and sounds | | 28 KB | own sound driver, 66 s tune, day and night arrangements, 11 effects |

About 3.3 MB of the 4 MB is used.

The animation is compressed 4.2 times and is not lossless: about 1.5 % of the dots on Kito's outline change. Side by side the difference is hard to see.

The day-light codes keep the look but not every shade: the average error of a cell over the day is about 6 % of full brightness.

## How it moves

- The land is painted in software about 9 times a second, 128 × 80 dots, into the tilemap of the console's rotating background (Mode 7).
- Between two pictures that background is stretched, slid and sheared line by line towards the wanted view, and Kito, the objects, the controls and the sky run at 60 frames a second. This hides most of the 9 pictures a second. In fast turns you can still see the land step.
- The camera looks along the line to Kito for anything in the way, rises over it or swings round it, and shows him through the wall meanwhile.

## What was checked

On two emulator cores, snes9x and bsnes, with the exact `kito.sfc` in `deliverable/`:

- a player script that only presses buttons finds 100 of 100 seeds and 8 of 8 stones, sees the ending and returns to the title: 154 s on snes9x, 189 s on bsnes
- 0 lost frames in those runs
- the painted land matches a reference renderer dot for dot: 1.32 million dots on each core, 0 different (checked in a build without the palms)
- every picture of Kito compared in video memory during those runs is exactly the one the compressor meant: 1,603 on snes9x, 1,943 on bsnes, 0 wrong
- the music starts, does not clip, and each bar sounds in its written chord

Not checked: a real console, or emulator apps other than those two cores. There is no saving; a full run takes minutes.

## Build

Built and tested on an Apple silicon Mac. You need `clang`, [asar](https://github.com/RPGHacker/asar) 1.91 on the path, and Python 3.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
./build.sh all
```

This takes about half a minute and writes `deliverable/kito.sfc`, the same file as here, byte for byte. `gen/` makes the data, `model/` draws Kito and the reference picture, and `rom/` is the 65816 and SPC700 source.

## Run the checks

The checks drive two emulator cores that are not included: [libretro/snes9x](https://github.com/libretro/snes9x) (`af870e0`) and [libretro/bsnes-libretro](https://github.com/libretro/bsnes-libretro) (`8bed8ea`). Build them, save them as `tools/snes9x.dylib` and `tools/bsnes.dylib`, then:

```bash
clang -O2 -o tools/run tools/run.c
.venv/bin/python tools/check.py 900 "130-134:8,280-430:10,430-630:90,630-830:50"   # painted land against the reference
.venv/bin/python tools/poses.py snes9x                                             # full play-through, Kito's pictures checked
.venv/bin/python tools/snd.py 4000 "130-134:8"                                     # music, measured without playing it
```

SHA-256 of `kito.sfc`: `4c36645cf3ece75de15bfec3b1509fd378a8868ff7dd3d80b078d46447f350a7`

Inspired by [Kodoque1/super-demo](https://github.com/Kodoque1/super-demo). None of its code is used. `tools/libretro.h` is the libretro API header, under its own MIT licence.
