# Case study: about 200 image-to-video clips for one 2D side-view game

A post-mortem of one project that used this pipeline's approach with Grok Imagine (image-to-video, 720p) to make the
sprite animations of a 2D side-view brawler, from 2026-11-30 to 2026-12-05. It is the evidence behind `METHOD.md`,
`CHECKLISTS.md` and `SCRIPT-PROMPTS.md`. Characters are called A to F (the six playable characters) or by their role
(the enemies). `case-study-clips.csv` has one row per take.

**Read it as one project's data:** one art style, one provider, one week, one account. **All dollar figures are
estimates** at an assumed $0.05 to $0.08 per second of video; the project itself ran on a subscription whose limit
counted videos, not seconds.

## Update, 2026-12-07: the A/B test, and the next 22 clips

The test that finding 1 below asked for was filmed on 2026-12-06, and it **did not confirm the seam**:

| Clip | Start image | Prompt | Size at the end / 90th percentile |
|---|---|---|---|
| Character D, stance, old take | with the box (the seam) | old, no CAMERA block | 1.39 / 1.39 |
| Character D, stance, test | seamless, 1792x1008 on the AI's own green | the same old prompt, word for word | **1.50 / 1.51**, left the frame in 16 frames |
| Character E, stance, test | seamless | the same old prompt | **1.31** (old take with the box: 1.16) |
| The caster enemy, 4 clips | seamless | **with** the CAMERA block first and the REMINDER line last | all under **1.10** |

So the seamless start image alone did not stop the zoom; the **prompt wording did**. Six clips are not proof, but
since then every clip has used both, and none has zoomed: a seventh character (22 more clips in 23 videos, 2026-12-06 and
2026-12-07, about 13% of one week's allowance) was filmed with **22 of 22 clips clean on the first
take** (size at the end 0.96 to 1.00). The only retake came from a wording fault, not the camera (a clip whose
script said the shoes "drag" lost them; see `SCRIPT-PROMPTS.md`, section 8).

Read finding 1 below with this in mind: keep the seamless start image (it costs nothing and keeps the picture
clean), but treat the CAMERA block and the REMINDER line as the part that holds the camera.

## 0. Summary

**Findings**
1. **The start image, not the prompt, decided whether the camera zoomed.** Two characters' start images were a
   picture pasted onto a bigger green canvas, with a visible box of different green around the figure. Their clips
   grew by a median of **+15% by the end, and 16 of 45 zoomed more than 30%**. Start images without a seam (the AI's
   own wide image, or a cut-out figure on a flat canvas of the AI's own green) gave a median of **+0%, and 0 of 98
   zoomed more than 30%**. The seam was only found afterwards. The cause looked like a strong correlation; the A/B test of 2026-12-06
   (see the update above) did not confirm it: the prompt's CAMERA block and REMINDER line are what held the camera.
2. **68% of clips were clean on the first take and 91% were at least partly usable.** Most retakes came from
   choreography the model misread (12 of 40), turning to the camera (about 8) and zoom or close-ups (about 7).
3. **The most expensive mistakes came before filming.** 24 videos were thrown away because a design changed after
   they were filmed, 3 were lost to a design whose face looked at the viewer, and 4 clips of one enemy wait to be
   redone because its stance was drawn three-quarter. That is **31 of 197 videos (16%)**, all avoidable by checking
   the image before the first video.
4. **Each 15 s clip gave about 15 drawings:** 8.6% of the 181 frames cut, and 2.5 animations per clip. The videos
   are 24 fps but were cut at 12 fps, which discards half the frames.
5. **Prompts grew (about 1,300 to 3,400 characters), but the first-take rate did not climb steadily.** Each new
   character brought new risks (wings, a bag, a frontal face). What fell was the severity: no camera runaways after
   the seamless start image and the tripod wording, and the enemies took about 4 videos each.

## 1. Data and method

**Read:** every logged generation, each character's notes and prompt files (197), every take's folder (kept, rejected
and history versions, each with a note on why), the planning docs, and the game's picks files (which frames of which
clip are in the game).

**Measured:** for the 200 takes that still had frames, a script sampled every 3rd frame and measured the figure's
silhouette against the green (`pipeline/check.py` is its generalised form):
- `zoom_end`: size at the end against the first frames. Clips end in the start pose, so this is camera drift.
- `zoom_p90`: the 90th-percentile size during the clip.
- `edge`: sampled frames where the figure touches the frame edge.
- `border`: non-green pixels in the outer strip.

The picks files gave `drawings_used`. The start images were checked for a flat background by stretching the green
channel.

**Judgment calls:**
- **Outcome per take:** `OK` (every intended move usable, small frame skips allowed), `PART` (some moves usable, at
  least one needed a retake or a stand-in), `FAIL` (nothing usable), `UNUSED` (made, never used), `OLD` (discarded
  by the redesign), `NM` (not made: usage limit). They come from the notes; `source=inferred` marks inferred ones.
- **Prompt files:** the prompt for 13 takes was never saved, and for a few takes the file was edited after filming
  (`prompt_inferred=yes`). Prompt features for those are approximate.
- **Retake chains:** a later clip that redoes a failed move of an earlier one is linked through `retake_of`. A
  "logical clip" is one chain.
- **Cost:** seconds = frames / 12. The one Extend take counts as 6 s; refused submits as 0 s.

## 2. Inventory

### 2.1 Totals

| | Count |
|---|---|
| Videos filmed | **197** (173 on current designs + 24 on a first design that was replaced) |
| Seconds of video | 2,753 s (2,536 s on current designs) |
| Submits refused by a usage limit | 7 |
| Logical clips on current designs | 132, of which 31 needed at least one retake |
| Retakes | 40 |
| Wasted takes (FAIL, UNUSED) | 19, plus 24 old-design |
| Drawings in the game from these clips | 2,190 (about 15 per usable clip; 2.5 animations per clip) |
| Estimated cost at per-second pricing | **$138 to $220** in all; $127 to $203 for current designs |

### 2.2 By character

| Character | Logical clips | Videos | Retakes | 1st take clean | 1st take usable | Videos per usable clip | Est. $ per usable clip | Drawings per video |
|---|---|---|---|---|---|---|---|---|
| A | 22 | 29 | 7 | 68% | 91% | 1.38 | 0.90–1.43 | 13.9 |
| B (current design) | 18 | 25 (+24 old, +3 refused) | 7 | 72% | 94% | 1.39 (2.7 with old) | 1.04–1.67 | 12.2 |
| C | 16 (+1 effect clip) | 19 | 2 | 88% | 94% | 1.12 | 0.84–1.35 | 14.4 |
| D | 18 | 27 | 9 | 50% | 83% | 1.50 | 1.12–1.80 | 9.7 |
| E | 23 | 29 | 6 | 65% | 91% | 1.32 | 0.99–1.58 | 11.7 |
| F | 19 | 24 | 5 | 58% | 89% | 1.26 | 0.95–1.52 | 12.1 |
| Five enemies | 16 | 20 (+4 refused) | 4 | 81% | 94% | 1.25 | 0.94–1.50 | 16.0 |
| **All (current designs)** | **132** | **172** | **40** | **68%** | **91%** | **1.32** | **0.97–1.55** | **12.7** |

### 2.3 Chains that needed retakes (a selection)

| Character | Chain (take outcomes in order) | Root cause |
|---|---|---|
| A | jump FAIL → airs FAIL → airs2 OK | any jump left the frame; fixed by the tucked squat |
| A | light attacks OK → Extend FAIL | Extend turned to the camera and added a third dagger |
| A | intro/win PART → hop/win OK | the win pose faced the camera |
| A | sprint attacks PART → sprint leap OK | "stab down" drawn as a forward stab; fixed with a leap filmed twice |
| B | combo PART → combo v3 PART | the weapon head vanished; hit 2 always became a thrust |
| B | moves PART → walk back OK → footwork FAIL | a fencer's shuffle can't be filmed |
| C | ground orb PART → orb OK | a close-up cut mid-clip |
| C | specials FAIL → specials OK | "throws the coat open": the coat flew off |
| D | combo PART → chop kick OK → low kick OK | a slash behind the body; a tiptoe kick |
| D | drinking move FAIL → split into two clips, both OK | a waist-up close-up for the drinking |
| D | sprint FAIL → sprint OK | two swords, +45% zoom |
| D | sprint attacks PART → sprint kick OK | the kick was the last action, and was never performed |
| D | dodges FAIL → dodges OK | turned to the camera, +18% |
| E | combo PART → kick sweep OK → combo v3 OK | the kick zoomed 2x; the blade jumped to the hip |
| E | grab FAIL → v2 PART → v3 OK | a close-up and recoloured wings; then the blade vanished |
| E | ultimate FAIL → v2 UNUSED | drama words gave a dolly-in |
| F | stance FAIL → v2 FAIL → v3 OK | the start image lost the look; then the design's face looked at the camera |
| F | combo PART → bag swing OK | the bag swung backward |
| Raider enemy | attacks PART → attacks2 OK | the jab wind-up faced the camera |
| Beast enemy | fall FAIL → FAIL → OK | streaks drawn; then its spikes lost |
| Spear enemy | attacks PART → throw OK | the throw wind-up faced the camera |

## 3. Metrics

### 3.1 By kind of move (current designs)

| Kind | Clips | 1st take clean | Videos per usable clip | Seconds per usable clip | Est. $ per usable clip |
|---|---|---|---|---|---|
| Fall / knockdown | 11 | **91%** | 1.18 | 17.7 | 0.89–1.42 |
| Crouch / kneel | 7 | 86% | 1.14 | 17.1 | 0.86–1.37 |
| Stance (idle, walk, guard, hit) | 14 | 86% | 1.36 | 19.1 | 0.95–1.53 |
| Dodge | 6 | 83% | 1.17 | 17.5 | 0.88–1.40 |
| Intro / win | 7 | 71% | 1.14 | 17.1 | 0.86–1.37 |
| Ground attack | 30 | 67% | 1.37 | 19.6 | 0.98–1.57 |
| Movement (dash, hop, sprint) | 11 | 64% | 1.18 | 17.3 | 0.86–1.38 |
| Special / ultimate | 20 | 60% | 1.42 | 21.3 | 1.07–1.71 |
| Grab / thrown | 11 | 55% | 1.27 | 19.1 | 0.95–1.53 |
| Attack from a run frame | 6 | 50% | 1.50 | 22.5 | 1.12–1.80 |
| Air (filmed as tucked squats) | 9 | **44%** | **1.62** | 23.2 | 1.16–1.86 |

The easy moves keep the body upright and compact. The hard ones make it leave its silhouette: air moves, grabs (a
second hand appears; the weapon hand gets a second job), specials (drama words, props, clothing) and attacks out of a
run.

### 3.2 Over time

| Day | Clips started | 1st take clean | Videos per usable clip | What changed |
|---|---|---|---|---|
| 11-30 | (B, first design) | n/a | n/a: all 24 discarded | short prompts (~450 chars), portrait then wide start images |
| 12-01 | 15 | 67% | 1.40 | per-second scripts and the LOCK block |
| 12-02 | 44 | 73% | 1.32 | "no close-up / same small size"; a wide-shot sentence first |
| 12-03 | 7 | 57% | 1.50 | sprints and extra moves |
| 12-04 | 44 | 59% | 1.33 | the tripod camera block + reminder; the profile-eyes lock |
| 12-05 | 22 | **82%** | 1.23 | all of the above, plus seamless 1792x1008 start images |

Camera wording against how bad the zoom got:

| Camera wording | Clips measured | Grew more than 15% by the end | Over 30% at the worst point | Median end size |
|---|---|---|---|---|
| Lock only ("camera completely static, no zoom") | 75 | 17 (23%) | 12 (16%) | 1.01 |
| "Wide full-body shot from far away" first | 26 | 10 (38%) | 7 (27%) | 1.03 |
| Tripod block first + reminder last | 71 | 7 (10%) | 4 (6%) | 1.00 |

The start image explains more than the wording:

| Start image | Clips | Median end size | Grew more than 15% | Over 30% at the worst point | Left the frame (>5 frames) |
|---|---|---|---|---|---|
| A figure pasted with a visible box seam (C, D) | 45 | **1.15** | 23 | 16 | 2 |
| The AI's own full-frame wide image (A, B) | 54 | 1.00 | 3 | **0** | 1 |
| A cut-out on flat pure #00FF00, 1280x704 (E) | 29 | 1.01 | 8 | 7 | 4 |
| A cut-out on the AI's own green, 1792x1008 (F, enemies) | 44 | **1.00** | **0** | **0** | **0** |

Within the seam group, the tripod wording cut zoom (end >15% in 2 of 5 clips against 16 of 31 with the lock only).
The seamless cut-out with the tripod wording never zoomed in 44 clips. **Hypothesis (strong, untested in
isolation):** the model reads the box as the "real" picture and dollies toward it.

### 3.3 Frames, drawings and seconds

- A 15 s clip is 361 frames at the video's 24 fps; cut at 12 fps it is 181.
- A usable clip put a median of **15 drawings** in the game, across 2.5 animations: 8.6% of the frames cut, 4% of
  the frames made.
- 6 s clips gave 5 to 10 drawings each: about 1.2 drawings per second, against about 1.0 for 15 s clips.
- In all: 2,190 drawings from 2,753 s, an estimated **$0.063 to $0.10 per drawing**.

## 4. Failure modes, ranked by cost

The cost is the retakes or wasted videos each mode caused, out of 40 retakes plus the 24-video redesign. A take can
have two causes.

| # | Failure mode | Cost (videos) | Triggers | What fixed it |
|---|---|---|---|---|
| 1 | **Design or start image changed after filming** | **24** | filming before the design was approved | "nothing is generated before the design is approved"; it held after day 3 |
| 2 | **Choreography misread** | 12 | moves where the body bends or twists; the key action at the end of the clip; abstract verbs ("point", "shuffle"); a second job for the weapon hand | describe the **pose** (each hand, foot and the weapon), put the action early and **do it twice**; a kick: "toes pointing straight up, flat sole faces the right edge" |
| 3 | **Turning to the camera** | ~8 (+ frame skips in ≥10 clips) | wind-ups, win poses, a somersault, dodges, wings spread, a frontal face in the design | the wind-up as a still, side-on pose ("draws the cleaver back low behind his hip ... chest and face still turned to the right edge", right first take); "nose points at the right edge"; a profile design and "eyes always looking at the right edge" |
| 4 | **Zoom, close-up, dolly-in** | ~7 (+ size corrections in 34 clips) | a seam in the start image; drama words ("ultimate", "huge", "focused"); prop actions near the face | the seamless start image; the tripod CAMERA block first and the REMINDER last; plain words; one idea per clip for prop actions |
| 5 | **Weapon or prop errors** | ~4 | the weapon not placed per move; the weapon hand given another job; Extend | "exactly one sword in the whole picture ... his other hand is always an empty fist" (first try); "the blade stays gripped in her front hand during every movement" (both retakes right); thrown weapons are never filmed |
| 6 | **Look drift** | ~2 | describing clothing actions ("throws the coat open"); folding wings; "flies through the air" | name every item in the LOCK with "never changes"; "the coat never comes off"; never fold wings |
| 7 | **Leaving the frame** | 2 | any jump, including a "knee-height hop" | "a very tight squat balanced on his toes, knees tucked ... feet never leave the ground"; the engine lifts the sprite |
| 8 | **Effects drawn** | 1 (+ 1-2 frames skipped in ~6 clips) | fast impacts | the explicit "no motion trails, no speed lines, no sparks, no glow, no dust, no impact effects" list |
| 9 | **Design wrong for video** | 3 (+4 pending) | a design drawn three-quarter or looking at the viewer; a keyed paste of a tall design | an image edit of the design to profile *before* filming |
| 10 | **Usage limit** | 7 refused submits | submitting after the cap; retrying through it | check the usage page first; switch to image work |
| 11 | **Strike too fast for the frames** | 0 (quality) | a one-second strike at 12 fps gives 2 to 5 frames | slow the strike; "freezes for one full second"; cut at 24 fps |
| 12 | **Background not flat** | 0 | border noise above 2% only in clips that zoomed or left the frame | the AI's own green (about RGB 43,174,62) keyed fine |

**Fixed without a retake:** skipping frames, borrowing frames from another clip, playing a clip backwards, and
scaling and shifting each drawing. Character C's first 8 clips needed **0 retakes**: a close-up cut, a chest turned
to the camera, a third arm and size drift were all fixed while picking.

## 5. What worked

### 5.1 Structure
- **One start image per character, for every clip,** so size and look match between animations. Attacks out of a
  run started from a frame of the character's own run clip; 5 of 6 run-ups were right first time.
- **Per-second beats.** 128 of 130 first attempts used them; the model kept the timing within about a second (a
  12-beat combo landed all three hits in order).
- **A held wind-up and a frozen end pose for every move.** The cleanest drawings, and the enemies' attack warnings.
- **At most two attacks per 15 s clip** (three were judged too crowded). **"Done twice"** gave a free spare: four
  hard moves were right on the first take with the move done twice.
- **"On the spot, like on a treadmill, continuously, at least twelve strides"** for runs: two sprints right first
  take.
- **The CAMERA block first and the REMINDER last,** with "there is never a close-up, not even during small hand
  movements". One grab went from a 3x close-up to no zoom with it.
- **A LOCK block naming every item,** each with "never grows / never changes colour / never leaves his hand". The
  identity of four characters held in every clip after their test clip.

### 5.2 Phrases: honest correlation

On first attempts only (n = 130), no single phrase separates good from bad takes. The rate with and without each
phrase is within about ±10 points of the 68% average (the reminder line 67% against 71%; "exactly one weapon" 64%
against 75%; "completely alone" 70% against 65%). Phrases were added *after* a failure and carried to the next, often
harder, character, so they show up on the risky clips.

The useful evidence is the targeted retake: each phrase below was added to fix one named failure, and the retake
came out right.

| Phrase (short) | Fixed | Evidence |
|---|---|---|
| "One single locked-off wide shot, filmed from a tripod far away ..." + "Reminder: the camera stays wide ..." | close-up, dolly-in | E's grab: 2.97x → 1.03x; 0 of 44 later clips zoomed |
| "exactly one sword in the whole picture ... other hand is always an empty fist" | two swords | D's sprint, take 2 |
| "the blade stays gripped in her front hand during every movement" | a vanished blade | E's combo v3 and grab v3 |
| "draws the cleaver back low behind his hip ... chest and face still turned to the right edge" | a camera-facing wind-up | the raider enemy's attacks2 |
| "her eyes always looking at the right edge of the frame, never at the viewer" (+ a profile design edit) | looking at the camera | F's stance v3 and every later F clip |
| "toes pointing straight up at the sky, the whole flat sole faces the right edge" | a tiptoe kick | D's chop kick, first try |
| "a very tight squat balanced on his toes ... feet never leave the ground" | jumps leaving the frame | A's airs2 (after airs failed) |
| "crosses both forearms in front of his face" + "the coat never comes off" | the coat flying off | C's specials, take 2 |
| the move "done twice", early in the clip | the action at the end never happens | three sprint-attack retakes |
| plain words instead of "ultimate, huge, focused" | dolly-in | E's ultimate v2 (1.02x) |

**Prompt length:** the first-take rate by length was 58% (<1,600 chars), 83% (1,600–2,200), 67% (2,200–2,800), 71%
(2,800–3,200) and 58% (>3,200). It is confounded by character, but longer is not better. A 3,600-character prompt
froze the provider's page.

## 6. The cost view (per-second billing, estimates)

At $0.05 to $0.08 per second, a 15 s clip costs $0.75 to $1.20.

| | Measured | Notes |
|---|---|---|
| Seconds per usable logical clip | 19.4 s | 1.32 takes x ~14.7 s |
| Est. $ per usable clip | **$0.97–1.55** | $1.04–1.67 including the old design |
| Est. $ per drawing | $0.063–0.10 | 2,190 drawings |
| Est. $ per playable character (videos) | $14–35 for five characters; $30–47 for one filmed twice after a redesign | |
| Est. $ per simple enemy (4 clips) | $3.0–4.8 | |

**Where the seconds go in a 15 s two-attack clip:** settle 2 s, wind-up 2 s, strike 1 s, freeze 1 s, return 2 s,
the same for move 2, then a 2 to 3 s end hold. Only the wind-up, strike and freeze give drawings (about 6 to 8 s of
15), and the first second is never usable (frame 1 is the still image, and the first second drifts).

**Levers (estimates):**

| Lever | Change | Estimated effect |
|---|---|---|
| Shorter clips | 10 s for two moves; about 6 s for single moves and loops | −33% seconds on ~70% of clips, **−23% overall** |
| 24 fps cutting | `fps: 24` in `config.json` | 2x the candidate frames; a 10 s clip at 24 fps has more frames than a 15 s clip at 12 fps |
| Better first takes | the template and pre-flight checks | 1.32 → ~1.15 takes per usable clip, **−13%** |
| A design and start-image gate | `CHECKLISTS.md` A to C | −16% of spend here (31 of 197 videos) |
| **Combined (clips only)** | 1.15 takes x ~11.5 s | **~13 s per usable clip, about $0.65–1.05: −32%** |

**The two billing models pull in opposite directions.** Where the limit counts videos, a 6 s clip costs as much as
a 15 s one, so 15 s filled with two moves done twice is cheapest per drawing. Decide which applies before choosing
clip lengths.

## 7. What came out of it

The recommendations became `METHOD.md` (the stages and gates), `CHECKLISTS.md`, `SCRIPT-PROMPTS.md` and three tools:
`pipeline/start_image.py` (the seamless start image), `pipeline/check.py` (the whole-clip measure; on this data it
flagged 25 of 172 clips, caught all 21 whose main fault was zoom, a close-up or leaving the frame, and flagged 10
more that were usable after scaling) and the `review.py` range and crop options. Not built: a vision check for side
profile and weapon count, the two faults the silhouette measure can't see.

## Appendix: `case-study-clips.csv` columns

| Column | Meaning |
|---|---|
| char | A to F (playable characters), or the enemy's role |
| clip | the clip's name (a move name) |
| kind | stance, crouch, attack, air, special, grab, fall, movement, introwin, sprint-attack, dodge, fx, old-design |
| date | filming day (2026) |
| take_no, takes_in_chain, retake_of | position in its retake chain; the chain's size; the take it redoes |
| outcome | OK / PART / FAIL / UNUSED / OLD / NM |
| videos, seconds | videos consumed and seconds of video (frames/12; Extend = 6 s; refused = 0) |
| prompt_inferred | "yes" = the prompt was matched by name, edited after filming, or not saved |
| prompt_chars, beats | prompt length and the number of "Second N to M" beats |
| camera_wording | LOCK-ONLY, WIDE-FIRST or TRIPOD (see 3.2) |
| drama_words, key_phrases | drama words found; phrase flags (reminder, no_closeup, done_twice, frozen_hold, nose_points, eyes_right, one_weapon, alone, no_fx_list, treadmill, tucked_squat, ...) |
| start_image | the start-image type (see 3.2) |
| frames, zoom_end, zoom_p90, edge_frames, border_nongreen_max | measured from the take's frames (every 3rd frame sampled) |
| drawings_used, anims_used | unique frames and animations of this clip in the game's picks (0 for rejected takes) |
