[Polish version](../pl/INSTRUKCJA.md)

# Starry Night Behind the Mist of Thoughts

## Authorship and citation
- Authors: lukaszpochwatkoPJATK
- Year: 2026
- Project title: Starry Night Behind the Mist of Thoughts (Gwiaździsta noc za mgłą myśli)
- Original project URL: https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/tree/main/experiences/students/lukaszpochwatkopjatk
- Code licence: GPL-3.0
- Preferred citation: lukaszpochwatkoPJATK (2026). *Starry Night Behind the Mist of Thoughts* [VR experience, beta 0.4]. XR Living Lab, IP PAN. https://github.com/gpVRLABippas/XR-LivingLab-OpenVR
- Own contribution and prior work: the scene, thought-orb interaction, mist-revealing mechanic, sounds (synthesised by a script) and session texts are original. *The Starry Night* (V. van Gogh, 1889) is in the public domain. The startup pattern (Desktop/VR choice), controller button handling and BIOPAC footer come from the [XR Living Lab template](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/tree/main/template); procedural geometry and message structure are inspired by [Leaves on a Stream](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/tree/main/examples/leaves_on_stream).

Authors retain copyright in their own contributions. See the [contribution and authorship rules](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/en/CONTRIBUTING.md).

## Concept
The participant stands at night at the edge of a hilltop meadow surrounded by forest. In front of them lies **Vincent van Gogh's *The Starry Night* (1889)**, hidden at first behind mist. The painting is blended into the landscape: its sky rises above the horizon and its village lies in the valley below, as in the painting itself, which was painted from a window on a hill above Saint-Rémy. When they notice a persistent thought, they "pull it out of their head" as a small orb of light and throw it into the sky. The orb flies into the mist, dissolves with a soft chime and disappears; the mist clears there in a soft round opening and reveals part of the painting. Thoughts leave, the artwork appears. In the last part of the session the remaining mist clears by itself and the participant mindfully views the whole painting.

Exercise: cognitive defusion (as in Leaves on a Stream, more interactive) combined with exercises 1 "One minute with an artwork" and 5 "Return to the anchor" from the [CBT/MBCT catalogue](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/docs/en/psychological_exercises_catalogue.md).

## Psychological goal and mechanism
**Goal:** reduce fusion with persistent thoughts (rumination, worry), let them go and shift attention to the present moment – the artwork.

**Mechanism:** (1) noticing a thought without disclosing its content; (2) defusion through externalisation and an embodied throw – the orb dissolves and disappears, the thought is let go rather than fought; (3) attention redirection – every released thought reveals part of the painting, mist being a metaphor of thoughts veiling reality; (4) MBCT-style mindful viewing – a chosen detail serves as an anchor for attention, then the whole work.

## Artistic element and its function
The participant **experiences an existing artwork** rather than creating one. *The Starry Night* is the material of the exercise: it is revealed fragment by fragment as thoughts are released, its swirling night sky, moon and cypress extend the meadow-and-forest scene, a chosen detail becomes the attention anchor, and the full painting is always revealed regardless of the number of thoughts (no judgement, no "failure").

In the beta a single thought reveals a smaller fragment than in the alpha, so the painting opens more slowly and curiosity sustains the exercise.

## Scientific sources
- Segal, Williams, Teasdale (2013). *Mindfulness-Based Cognitive Therapy for Depression* (2nd ed.).
- Hayes, Strosahl, Wilson (2012). *Acceptance and Commitment Therapy* (2nd ed.).
- Bernstein et al. (2015). Decentering and related constructs. *Perspectives on Psychological Science, 10*(5), 599–617.
- Mastandrea, Fagioli, Biasi (2019). Art and psychological well-being: Linking the brain to the aesthetic emotion. *Frontiers in Psychology, 10*, 739.

## Session flow (≈ 5 minutes)
`SESSION_SECONDS = 300`, stages `INTRO_SECONDS = 60`, `CLOSING_SECONDS = 60`. All texts (Polish) live in `teksty.py`.

| Time | Stage | What the participant sees and does | Marker |
|---|---|---|---|
| before start | Waiting | Meadow, forest, misty sky, quiet night ambience; ENTER/A to start. | — |
| 0:00–1:00 | **1. Introduction** | Welcome, pause/exit is always possible (0:00); from 0:09 the practice-throw instruction stays until the participant throws; then short praise and the rule: you don't have to name thoughts, just notice and let go. Further throws don't change the text. | 1 START |
| 1:00–3:45 | **2. Exercise** | Releasing thoughts, each orb dissolves and reveals a fragment; prompts at 1:00, 1:45, 2:35, 3:20 (no right number of thoughts; if a thought returns, that's normal). | 11 EXERCISE_START, 10 per throw |
| 3:45–5:00 | **3. Closing** | The remaining mist clears by itself (≈ 10 s), then a one-minute mindfulness exercise with the painting: the text guides the gaze through its parts – the cypress on the left, the swirl in the middle of the sky, the moon and stars, the sleeping village under the moving sky – and ends with the whole painting, feet on the floor and the sounds of the room. Own paintings without a description get a generic version. Texts: `teksty.CLOSING`, keyed by the painting file name. | 12 CLOSING_START |
| after 5:00 | End | Painting caption, free viewing; R/A restart, ESC/B exit. | 2 END |

## Desktop and VR controls

| Keyboard | Quest controller (right) | Action |
|---|---|---|
| ENTER | A | Start |
| SPACE hold and release | Trigger: hold near head, throw, release | Pull out a thought and throw it |
| P | B (during the session) | Pause / resume |
| E | A (while paused) | **End now**: the painting is revealed, "ended early – that's fine" |
| R | A (on the end screen) | Abort and restart (initial state) |
| H | — | Toggle text |
| T | — | BIOPAC test marker |
| Arrows, HOME | Head tracking | Look around, reset view |
| ESC | B (before start and on the end screen) | Abort and exit the program |

A smaller line under the main text shows the controls for the current state, so the whole session (start, pause, end, exit) can be done alone in VR, without a keyboard or an operator.

On the monitor a stylised hand rests in the lower-right corner; it rises under the orb while a thought is pulled out and flicks forward on the throw. In VR the hand follows the right controller and the throw direction comes from the hand motion.

## Safe interruption and restart
- **Pause (P/B):** session time stops, the world behind the text panel dims, ambience is lowered, voice-over pauses; the panel turns to face the participant (also in VR). Markers 13 PAUSE / 14 RESUME.
- **End now (E, in VR: A while paused):** ends without judgement, all mist clears, the painting can still be viewed. Marker 4 ABORT (not END).
- **Restart (R):** 4 ABORT if running, resets mist, orbs, timer, stage, practice throw, pause and voice-over, restores the view; marker 5 RESET.
- **Exit (ESC):** 4 ABORT, drains the TTL queue and quits.

## Sound
All sounds are synthesised by `narzedzia/generuj_dzwieki.py` (Python 3 + numpy + scipy, fixed seed) into `assets/dzwieki/`: night ambience (wind in grass, crickets), a soft rising tone while pulling out a thought, a soft whoosh for the throw and a gentle chime when the orb dissolves. Volumes: `AMBIENT_VOLUME`, `EFFECTS_VOLUME`, `PAUSE_VOLUME`; `USE_SOUND = False` turns sound off.

## Voice-over
Work in progress. Each message has an id in `teksty.py`; if `assets/lektor/<id>.wav` exists it plays with the caption, once per session; pause stops it and resume does not repeat it. Recording script: [pl/SKRYPT_LEKTORA.md](../pl/SKRYPT_LEKTORA.md) (generated by `narzedzia/skrypt_lektora.py`; `--espeak` makes draft synthetic recordings for timing checks only). Final recordings are not ready yet.

## Painting blended into the terrain
With `GROUND_BLEND = 'DOLINA'` (default) the painting no longer floats. The painted ridge line (36% of the painting's height, `PAINTING_HORIZON`) lies 2° below eye level, on the scene horizon; the painted sky rises to +38° and the village lies in the valley 8–20° below eye level. The painting stays on the 45 m arc; only the angle at which each row is seen changes (`painting_elev`), so from the participant's position it is not distorted. In the painting's sector the meadow ends at a slightly raised brow 4.3 m ahead (`BROW_DISTANCE`) and drops in a 25° slope into the valley; the brow hides the painting's bottom edge for eye heights of about 1.3–1.8 m. There are no trees in front of the painting, taller trees frame its sides, and a low ridge runs round the scene, rising on the right to the height of the painted hills. Terrain colours (`brow`, `valley`, `ridge`) are darkened averages of the painting's hills and valley. Orbs thrown downwards arc into the valley and reveal the village. `'PROSTE'` restores the beta 0.3 layout and `'OFF'` the alpha 0.2 layout. Only *The Starry Night* is shown: the own-paintings and daytime options of beta 0.3 were removed to focus on one painting.

## Installation, Vizard version and dependencies
WorldViz Vizard 8.3.1 on Windows. Open `main.py`, press F5, choose Desktop or VR (OpenXR). Files are loaded by relative paths: the painting `assets/gwiazdzista_noc.jpg`, sounds in `assets/dzwieki/`, optionally `assets/lektor/` (see [ASSETS_LICENSE.md](ASSETS_LICENSE.md)); `teksty.py` must sit next to `main.py`. Scripts in `narzedzia/` run with plain Python 3 and are not needed at runtime.

## EDA and HRV hypothesis
Working hypothesis: lower EDA and higher HRV (RMSSD) in the closing stage (12 CLOSING_START to 2 END) than in the introduction (1 START to 11 EXERCISE_START). Throws are marked with `10 THOUGHT_RELEASED`; pause periods (13–14) should be excluded. Markers: 1 START, 2 END, 3 TEST, 4 ABORT, 5 RESET, 10 THOUGHT_RELEASED, 11 EXERCISE_START, 12 CLOSING_START, 13 PAUSE, 14 RESUME.

## Tests and hardware
- Desktop: NOT TESTED in Vizard (no Windows workstation). Session logic checked outside Vizard with a mocked Vizard API, 8 scenarios all passing: full 300 s session with START → EXERCISE_START → CLOSING_START → END and all mist cleared; all stage messages; pause; end-now in pause (ABORT); restart compared against the initial state plus a second full session; ESC exit; voice-over. The mist shader was rendered in WebGL in a browser.
- Terrain blend (beta 0.4): NOT TESTED in Vizard. The geometry computed by `main.py` running on the mocked Vizard API was rendered in WebGL with the same shader (straight ahead, sideways, looking down, wide headset-like view, partial mist). Checked numerically: painting horizon at −2.0°, continuous painting mesh, the brow hides the bottom edge for eye heights 1.3–1.8 m (margin 1.8–7°), and the slope behind the brow does not hide any visible part of the painting.
- VR: NOT TESTED (OpenXR path, trigger, throw and controller-attached hand checked on the mock; hand rotation offset `HAND_VR_EULER` to be tuned in the headset)
- BIOPAC: NOT TESTED (`MARKER_MODE = 'OFF'` by default)

## Safety and limitations
No forced camera motion, no flicker, low-contrast night scene. The painting is always fully revealed. The mist is a GLSL shader on the painting surface; the beta uses a sin-free hash for the noise because the previous one produced sharp triangular artefacts on some renderers. If it fails on a GPU, set `USE_SHADER_MIST = False` for simpler geometry mist. Early ending is never presented as failure.

## Known issues and plan before session 4
First Vizard test on a monitor and on Quest 2 via Link (pause veil, hand, volumes, text legibility); recording the voice-over; checking the terrain blend in the headset (brow height at real seated and standing eye heights, village visibility, side trees); adjusting stage lengths after trials. No thought content is entered or stored. Pause, abort and exit at any time. VR throwing needs free space around the participant. Not intended for traumatic content or self-guided exposure.

## Assets and authorship
See [ASSETS_LICENSE.md](ASSETS_LICENSE.md).

## Licence
GPL-3.0 for source code, subject to checking compatibility with the runtime licence. Documentation: CC BY 4.0.

Research prototype, not a validated clinical intervention.
