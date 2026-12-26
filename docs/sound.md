# Sound

## Who does what

The 68000 plays nothing. It copies a program into the Z80's memory, then drops sound numbers there. The Z80 alone writes to the two chips.

| Driver | Loaded by | Source | Work |
|---|---|---|---|
| music | `$3F2` | `$C3E78` (4,373 bytes) to `$0000`, `$C4F8C` (2,073) to `$1200`, `$534` (13) to `$1C00` | music and sound effects, YM2612 and PSG |
| recorded sounds | `$478` | `$C57A4` (353 bytes), settings `$542` | three sounds of the intro, through the converter of the YM2612 |
| the same, other bank | `$4D6` | settings `$546` | one sound; no call found |

Command: the 68000 takes the Z80 bus (`$A11100`), writes the number to `$A01C0A` (or `$A01FFF` for the recorded sounds), gives the bus back. Routine: `$8564`.

## The music driver

It is a Sega SMPS driver, Z80 variant: same track structures and same commands `$E0-$FF`.

| Z80 address | Content |
|---|---|
| `$1C00` | bank of the ROM (`$C0000`, seen at `$8000`) |
| `$1C02` | main table: `$8000` |
| `$1C04-$1C07` | timers A and B, mode; they are what gives the tempo |
| `$1C09`, `$1C0A` | current sound, requested sound |
| `$1C13` | tempo |
| `$1C40` | ten music tracks of 48 bytes: drums, 6 FM, 3 PSG |
| `$1E20`, `$1E80` | tracks of the sound effects |

A track: `+0` state, `+1` voice, `+3` reading address, `+5` transposition, `+6` volume, `+8` instrument, `+$0B` remaining duration, `+$0D` frequency.

Main table at `$C0000`: priorities (`$8272`), special effects (`$124E`), music (`$82B1`), sound effects (`$1200`, in the Z80's memory), pitch curves (`$800E`), volume curves (`$8154`).

The drums use no recording: FM 3 and PSG build them (`$097E`).

## The numbers

| Numbers | Content |
|---|---|
| `$81-$8A` | music |
| `$90-$B6` | 39 sound effects |
| `$D0-$D1` | 2 special effects |
| `$E0`, `$E1` | fade, stop |

| Music | Use | Duration |
|---|---|---|
| `$81` | title screen | 19 s |
| `$82` | end credits | 63 s |
| `$83` to `$87` | Germany, United Kingdom, USSR, United States, France | looping |
| `$89`, `$88` | Italy, all other nations | looping |
| `$8A` | no call found | 11 s |

Titles and authors, from the end credits. The attribution to the nations can be read in the titles; "glorious day" goes to the other nations by elimination.

| Music | Title | Author |
|---|---|---|
| `$81`, `$82` | opening music, ending music | T.M, Macky |
| `$83`, `$85`, `$89` | pax germana, pax russiana, pax italiana | Galapagos |
| `$84` | highland laddie | Macky |
| `$86`, `$87` | US artillery march, la marseillaise | Jimita |
| `$88` | glorious day | Bluetz Lee |

The music depends on the nation of the side that is playing (`$6606`, table `$855C`). The noise of a unit in combat depends on its movement mode (`$15444`).

## The recorded sounds

4 bits per sample, coded as differences (0, 1, 2, 4, 8, 16, 32, 64, then the same as negatives), about 15,000 per second. Record of 12 bytes: address, length, repetitions, looping, rate.

| Bank | No. | Duration | Content |
|---|---|---|---|
| `$C8000` | `$81` | 1.1 s | a fragment of a speech by Adolf Hitler, recognised by ear by Philippe Verhelst |
| `$C8000` | `$82` | looping | murmur of the crowd |
| `$C8000` | `$83` | 1.7 s | clamour, restarted every 90 frames (`$2918`) |
| `$D0000` | `$81` | 2 s | held sound, unused |

The two crowd sounds are identified from the scene: the speaker at the microphone, then a crowd and its flags superimposed. The scene begins with the voice, at frame 909 after power-on.

### What do they say?

Listening by Philippe Verhelst, then measurement. Nothing is proven: no published transcription has been found.

- **Voice.** Heard as "Das Deutsche Reich" or "Das tausendjährige Reich". The sound has four separate bursts (0-0.16 s; 0.32-0.48; 0.62-0.70; 0.80-1.00). The third is weak. The last glides like the diphthong of "Reich" and ends with a breath. Four syllables, like "Das Deut-sche Reich"; the other phrase has seven.
- **Clamour.** Heard as "Heil". A single voiced syllable, from 0 to 0.2 s, then 1.4 s of crowd. No clear trace of "Hitler".

## Verification

`explorer/sound.js` contains a Z80, a YM2612 and a PSG written for this project. The original driver runs in it, read from the ROM.

| Comparison with Genesis Plus GX | Result |
|---|---|
| orders sent to the chips, 51 sounds | 239,813 identical, no mismatch |
| FM chip alone, 49 sounds, sample by sample | 100% identical |
| recorded sounds | the first 53,111 values are found as they are in the game's intro |
| volume of the final mix | correlation from 0.86 to 1: the balance and the flaws of the real output are approximated |

```
python3 tests/reference_sound.py ROM 20 && node tests/test_sound.js ROM build/sound.json build/sound.raw
node tests/test_fm_chip.js ROM write && python3 tests/test_fm_chip.py && node tests/test_fm_chip.js ROM compare
```
