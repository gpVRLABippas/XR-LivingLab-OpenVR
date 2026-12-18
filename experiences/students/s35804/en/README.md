[Polish version](../pl/INSTRUKCJA.md)

# Forest Gallery (Leśna galeria)

## Authorship and citation
- Author(s): Jakub Bar (s35804)
- Year: 2026
- Project title: Forest Gallery (Leśna galeria)
- Original project URL: https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/tree/main/experiences/students/s35804
- Code license: GPL-3.0
- Preferred citation: Jakub Bar (2026). *Forest Gallery (Leśna galeria)* [VR experience, beta 0.3]. XR Living Lab, IP PAS. https://github.com/gpVRLABippas/XR-LivingLab-OpenVR
- Original contributions and reused work: based on the [Leaves on a Stream – alpha 0.1](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/tree/main/examples/leaves_on_stream) example (XR Living Lab, IP PAS), which provides the procedural scene (forest, stream, leaves), Desktop/VR selection, controller handling and the text board. The BIOPAC marker footer comes from the [template](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/tree/main/template). Own contribution: walking and mouse look, a bounded clearing, an exhibition of three covered paintings, an arrow and ground circle guiding to each painting, prompt plaques, sounds, the full exercise sequence, pause, restart and event markers; paintings and sounds generated procedurally (see [ASSETS_LICENSE.md](ASSETS_LICENSE.md)). The code, assets and documentation were prepared with the help of an AI assistant (Claude, Anthropic).

Authors retain copyright in their own contributions. See the [contribution and authorship rules](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/en/CONTRIBUTING.md).

## Concept and scenario
The participant stands on the bank of a forest stream, hearing water and birds. In a nearby clearing stand three nature paintings behind linen covers. The participant walks to each one in turn and views it mindfully for one minute, guided by short prompts on a plaque below the painting. A bell marks the end of each minute. At the end the whole exhibition is revealed and the participant considers which detail they remember. The far bank is scenery only; walking is limited to the clearing.

**What the participant sees and does:**
| Stage | Sees | Does |
|---|---|---|
| Introduction | an instruction board on the bank | reads, presses ENTER/A |
| Looking around | forest, stream, clearing with covered paintings | looks around, listens |
| Approach | a golden arrow above a painting, a bright circle on the ground, a partly raised cover | walks over and stands in the circle |
| Minute with a painting | the uncovered painting and changing prompts | looks; when attention wanders, returns to the painting |
| Closing | the whole uncovered exhibition and a question about a remembered detail | looks, exits (ESC) or restarts (R) |

- Environment: own design, related to idea no. 4 "Woodland exhibition" from the [environment ideas catalogue](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/docs/en/environment_ideas.md).
- Exercise: no. 1 **"One minute with an artwork"** from the [CBT and MBCT catalogue](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/docs/en/psychological_exercises_catalogue.md).

## Psychological objective and mechanism
**Objective:** reducing tension and stress and practising mindful, non-judgemental attention.

**Mechanism (MBCT-inspired):**
1. *Mindful observation.* The participant views the artwork and notices details: colour, line, shape.
2. *Noticing judgements without following them.* Prompts remind the participant that there is no need to judge or name what they see; automatic judgements can be noticed and let go (decentring).
3. *Gently returning attention.* When attention wanders, the participant returns to the painting without self-criticism.
4. *Restorative environment.* Forest, water and birdsong support attentional rest and stress reduction.

Covers, the arrow and the bell structure attention: only one painting is uncovered at a time, and the bell clearly closes each minute, so the participant does not have to track time.

## Scientific references
- Segal, Z. V., Williams, J. M. G., Teasdale, J. D. (2013). *Mindfulness-Based Cognitive Therapy for Depression* (2nd ed.). Guilford Press.
- Kaplan, S. (1995). The restorative benefits of nature: Toward an integrative framework. *Journal of Environmental Psychology, 15*(3), 169–182.
- Ulrich, R. S., Simons, R. F., Losito, B. D., Fiorito, E., Miles, M. A., Zelson, M. (1991). Stress recovery during exposure to natural and urban environments. *Journal of Environmental Psychology, 11*(3), 201–230.
- Mastandrea, S., Maricchiolo, F., Carrus, G., Giovannelli, I., Giuliani, V., Berardi, D. (2019). Visits to figurative art museums may lower blood pressure and stress. *Arts & Health, 11*(2), 123–132.

## Artistic component and function
Three nature paintings (1600 × 1200 px, 1.6 × 1.2 m in VR) in wooden frames:
1. **Dawn over the lake** – mist, mountains, two swans on the water.
2. **Forest path** – sunbeams between trees, a deer on the path.
3. **Meadow with flowers** – colourful flower dabs, butterflies.

The paintings are **the material of the exercise, not a backdrop**: each is an attentional anchor for one minute. The prompts point to specific features of the artwork (colour, line, blending of colours) and encourage looking without judging. A partly raised cover attracts attention from a distance; full uncovering starts the minute. At the end the whole exhibition is revealed at once as a summary.

## Procedure and duration
A session lasts about **4 minutes** (at most about 4 min 25 s) from pressing ENTER, plus time to read the instructions.

| Stage | Duration | Events |
|---|---|---|
| Introduction | until ENTER/A | instruction board |
| Looking around | 15 s | "Look around the clearing…" |
| Approach to painting 1 | up to 15 s | arrow, circle, partly raised cover; after 15 s the painting uncovers itself |
| Minute with painting 1 | 60 s | 3 prompts every 20 s, then bell and cover closes |
| Approach and minute – painting 2 | up to 15 s + 60 s | as above |
| Approach and minute – painting 3 | up to 15 s + 60 s | as above |
| Closing | 25 s | all paintings uncovered, question about a remembered detail |
| End | – | "Thank you for this walk. R – restart, ESC – exit" |

Timings are constants at the top of `main.py` (`ORIENT_SECONDS`, `WALK_TIMEOUT`, `VIEW_SECONDS`, `ENDING_SECONDS`). `TIME_SPEED = 3.0` speeds up the whole sequence for testing; it must be `1.0` in a study.

## Desktop and VR controls
| Desktop | Quest controller | Action |
|---|---|---|
| ENTER | A | start the exercise |
| W / S, A / D | – | walk forward/back, step sideways |
| arrow keys or left mouse button + drag | head tracking | look around |
| P | B | pause / resume (PAUSE label, forest sound muted) |
| R | – | abort and return to the initial state |
| SPACE | right trigger | test marker (3) |
| H | – | hide/show text |
| HOME | – | return to the start position |
| ESC | – | exit (sends the abort marker) |

## Event markers (BIOPAC)
The mode is set in `main.py` (`MARKER_MODE = 'OFF'`, `'TTL'` or `'NDT'`). In OFF mode markers are only printed to the console, no hardware needed. The sending code is the footer of the [template](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/template/main.py); see the [BIOPAC protocol](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/docs/en/biopac_protocol.md).

| Code | Name | Event |
|---|---|---|
| 1 | START | exercise starts (ENTER/A) |
| 2 | END | full sequence completed |
| 3 | TEST | test marker (SPACE/trigger) |
| 4 | ABORT | interruption during the exercise (R or ESC, window closed) |
| 5 | RESET | return to the initial state (R) |
| 6 | PAUSE | pause on |
| 7 | RESUME | pause off |
| 11 / 12 / 13 | OBRAZ_n_START | painting 1 / 2 / 3 uncovered – minute starts |
| 21 / 22 / 23 | OBRAZ_n_KONIEC | bell after the minute with painting 1 / 2 / 3 |

Codes 11–13 and 21–23 define the analysis windows for the hypothesis; 6 and 7 allow excluding pause time.

## Installation, Vizard version and dependencies
WorldViz Vizard 8 (Windows). Open `main.py` in Vizard, press F5 and choose Desktop or VR (OpenXR). Required files: `art/` (3 JPG paintings) and `audio/` (2 WAV files); paths are relative to `main.py`. No external libraries. The free Vizard edition closes the program 5 minutes after launch – start the exercise without unnecessary delay.

## EDA/HRV hypothesis
Compared with a five-minute resting baseline before the session, we expect lower skin conductance level (SCL, EDA) and higher heart-rate variability (RMSSD, HRV) during the minutes of mindful viewing (between markers 11–21, 12–22, 13–23), possibly deepening across successive minutes. Working hypothesis, not verified; changes in EDA and HRV do not prove improved wellbeing.

## Tests and hardware
- Desktop: TESTED (2026-12-18, Windows, Vizard 8): full sequence at normal and accelerated speed (`TIME_SPEED = 3.0`); correct order and intervals of markers 1, 11/21, 12/22, 13/23, 2; pause (6/7), restart after the end (5), abort during the exercise (4 + 5), ESC exit during the exercise (4), test marker (3).
- VR: NOT TESTED
- BIOPAC: NOT TESTED (OFF mode, console markers only)

## Safety and limitations
- No forced camera motion: the participant moves on their own, at a calm pace, within the limited clearing.
- The session can be paused (P), aborted and restarted (R) or ended (ESC) at any time.
- Stimuli are gentle: quiet forest ambience, a soft bell, slow animations.
- The application stores no participant data.
- Known limitations of the beta:
  - there is no locomotion in the headset yet (walking works on the monitor only) and the VR start position is still that of the base example – planned before session 4 (calm thumbstick walking, start on the bank);
  - text readability in the headset has not been checked;
  - the prompt plaque is below the painting – on a monitor it may require looking slightly down;
  - the sounds are synthesised and simpler than field recordings.

## Assets and credits
See [ASSETS_LICENSE.md](ASSETS_LICENSE.md).

## License
GPL-3.0 for source code, subject to runtime compatibility review. Assets (paintings, sounds): CC0 1.0.

Research prototype, not a clinically validated intervention.
