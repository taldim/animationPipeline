# The working method: from one picture to a full set of sprite animations

A guide for anyone using the picture-to-animation pipeline with an image-to-video AI. It describes the method that
emerged from six days of heavy use on one 2D side-view game: 197 videos, 6 playable characters and 5 enemies,
filmed with Grok Imagine between 2026-11-30 and 2026-12-05.

**Where the numbers come from.** Every number is taken from that project's measured post-mortem (`CASE-STUDY.md` and
`case-study-clips.csv`, one row per take) or from its working notes. They describe one art style, one provider and one week,
so treat them as a starting point, not a law. Lines marked **(inferred)** or **(untested)** are a reading of the data or a
recommendation that hasn't been tried yet.

**The idea in one paragraph.** You give the AI one start image of the character on a flat green background. It
films a short clip in which the character performs one or two moves on the spot. You cut the clip into frames and
pick 5 to 12 frames per move as sprite drawings. The game moves the character and draws the effects; the video
supplies only body poses. Almost every rule below follows from that.

## 1. The stages and their gates

| # | Stage | What you produce | Gate before the next stage |
|---|---|---|---|
| 1 | **Plan** | The move list, the drawings each move needs, the clip plan | The owner approves the move list |
| 2 | **Design and start image** | The character design, then one start image | The owner approves the design; the start image passes the pre-flight checks |
| 3 | **Write** | One prompt file per clip, plus the fixed blocks | Every prompt passes the prompt checklist |
| 4 | **Test clip** | The first clip only | The look holds for the whole clip, with no zoom |
| 5 | **Film** | The other clips, safest first, each filed and logged at once | The automatic check runs on every clip |
| 6 | **Look** | A verdict per clip, and a cheapest fix for each fault | Every move has clean drawings, or a named stand-in |
| 7 | **Decide** | Picks as a script, packed sprites, one audit sheet | The audit sheet is clean, then the owner signs off |

No video is made before the gates of stages 1 and 2 are passed. That rule alone would have saved 31 of the 197
videos (16%): 24 were filmed on a design that then changed, 3 on a design whose face looked at the viewer, and 4 on
a start image drawn three-quarter instead of side-on.

## 2. Stage 1: plan

**What to write down**

- **The move list.** One table: every move, its trigger, and one line on what the body does. If the game has a
  common set of moves for every character (idle, walk, guard, hit reactions, fall and get-up, intro, win), list
  them once and reuse the list.
- **The drawings each move needs.** One drawing per step of the move in the game. A move needed 6 to 10 drawings
  in practice.
- **What the engine does, not the video.** Travel (walking forward, jumping, dashing), thrown objects and all
  effects belong to the game. Write them next to the move so nobody tries to film them.
- **The clip plan.** Group the moves into clips before writing any prompt (section 4).
- **What you already have.** Before planning a new clip, check the frames you own. A clip gives about 180 frames at
  12 fps and uses about 15. Unused held poses, and clips played backwards, supplied whole moves at no cost (a
  wind-up reversed is a recovery; falling reversed is rising; walking forward reversed is walking back).

**Gate:** the owner approves the table. The one time filming started from an unapproved kit and an old design, all
24 videos were thrown away.

## 3. Stage 2: design and start image

### The design

- Make about three options that differ in how much costume is added, and let the owner pick one. Changes after the
  pick are edits of that image. Several small fixes can go in one edit when they are numbered ("Change only these
  things: 1) ... 2) ..."); in one project six numbered fixes (no earring, both hands on the grip, the sheath at the
  hip, strict side view, ...) landed in one edit.
- **Check every edit for changes you did not ask for.** Asked for a hat and more muscle, the AI also removed the
  jacket's sleeves. Show the owner, and undo it in the next edit if they don't want it.
- A tall (2:3) image fits a standing figure with a raised weapon better than a square one.
- To keep one art style across characters, upload an approved design of another character and say it is "only a
  style reference: copy its drawing style, line weight, colouring and body proportions, but nothing of that
  character".
- Check the design for the faults that repeat in every clip:

| Design fault | What it caused | Fix before filming |
|---|---|---|
| The face looks at the viewer | The character looked at the camera in every clip (3 clips rejected) | An image edit to a profile face, eyes looking the way the character faces |
| A three-quarter body, or a shield or big prop shown face-on | The whole set had to be planned again (4 clips) | Redraw side-on; a shield shows its edge to the camera |
| Parts that fold, open, come off or fly (wings, coats, capes) | They vanish or never come back | Keep them as drawn, and never ask for them to move |
| The weapon count is unclear | Extra or missing weapons | Draw exactly the weapons the character always holds |

### The start image

Every clip of a character starts from the **same file**. This was the largest single factor in the data.

| Start image | Clips | Median size at the end | Grew more than 15% | Over 30% at the worst point |
|---|---|---|---|---|
| A figure pasted onto a bigger canvas, with a visible box of different green around it | 45 | 1.15 | 23 | 16 |
| The AI's own full-frame wide image | 54 | 1.00 | 3 | 0 |
| A cut-out on pure `#00FF00`, small canvas (1280x704) | 29 | 1.01 | 8 | 7 |
| A cut-out on the AI's own green, 1792x1008 | 44 | 1.00 | 0 | 0 |

The seam was only found afterwards, by stretching the green channel of the start images. **The A/B test (2026-12-06)
did not confirm it:** with the old prompt, the seamless image zoomed too (1.50 and 1.31), while clips with the CAMERA
block first and the REMINDER line last stayed under 1.10 (`CASE-STUDY.md`, the update at the top). Keep the
seamless image, but the prompt wording is what holds the camera: never cut those two parts.

**The recipe that never zoomed (44 clips):**

1. Generate a wide (16:9) picture of the character in its ready pose, strict side view.
2. Cut the figure out with a soft key.
3. Put it on a flat canvas of **the green the AI itself produces** (for Grok about RGB 43,174,62), 1792x1008, so
   the body is about 57% of the frame height, the feet about 80% down, centred.
4. Stretch the green channel of the result and look: the background must be one flat tone.

`pipeline/start_image.py` does steps 2 to 4.

The AI can't hit a size on request ("zoom out" gave 77%, then 42%), so the size is always set locally. Keep the
tall design image separately for portraits.

**Gate:** the start-image part of the pre-flight checklist (`CHECKLISTS.md`).

## 4. Stage 3: write the prompts

### The structure

Every prompt has the same five parts. The full text is in `SCRIPT-PROMPTS.md`.

| Part | Content | Changes per clip? |
|---|---|---|
| CAMERA | A locked-off wide shot from a tripod far away; the character stays the same small size; never a close-up | No (first, always) |
| ACTION | "A N second clip of ...", then one job per second: settle, held wind-up, strike, freeze, return | Yes |
| PROPS | What each hand holds during every move | Yes |
| LOCK | Side view, in frame, every item of the look, exactly one weapon, the no-effects list, the background | No (one file per character) |
| REMINDER | One line: the camera stays wide and still for all N seconds | No (last, always) |

What the data says about each:

- **Per-second beats work.** 128 of 130 first attempts used them, and the AI kept the timing within about a second.
- **Held poses give the drawings.** A held wind-up and a frozen end pose are the cleanest frames in a clip.
- **Camera wording reduces the damage.** Clips that grew more than 30% at their worst point: 16% with only "camera
  completely static, no zoom" in the lock (75 clips), 27% with a "wide full-body shot" opener (26 clips), 6% with
  the tripod block first and the reminder last (71 clips). These groups also differ in character and start image.
- **No single phrase raises the first-take rate.** With or without each phrase, the rate stays within about 10
  points of the 68% average, because phrases were added after a failure and carried on to harder characters. The
  solid evidence is the targeted retake: a phrase added for one named fault, and the retake came out right.
- **Longer is not better.** First-take rate by prompt length showed no trend, and a 3,600-character prompt froze
  the provider's page. Aim for 2,000 to 3,000 characters.

### Combining moves in one clip

| Rule | Evidence |
|---|---|
| At most two attacks per 15 s clip | Three were judged too crowded |
| Up to four or five short poses in a clip of simple actions (idle, walk on the spot, guard, flinch) | These stance clips had an 86% first-take rate |
| A chain that belongs together can share a clip (a 3-hit combo; knocked down, lying, getting up) | Falls had the best rate of any kind (91%) |
| **Do a risky move twice** in the same clip | The second copy is a free spare. Four hard moves came out right on the first take that did this (two of them were retakes of a single-copy clip) |
| Put the key action early, and end the last action at least 2 s before the end | An action in the last second was never performed |
| Group moves by body height and silhouette (standing with standing, crouching with crouching) | The character never travels far between poses |
| Give risky kinds their own clip (air, grabs, prop actions) | A combined prop clip failed; split in two, both worked |
| One shared script for moves that every character has, with only the lock and the weapon line swapped | The 5 enemies needed 4 clips each, 81% first take |

First-take rate by kind of move, to help decide what to split out:

| Kind | Clips | First take clean | Videos per usable clip |
|---|---|---|---|
| Fall and get-up | 11 | 91% | 1.18 |
| Crouch | 7 | 86% | 1.14 |
| Stance (idle, walk, guard, hit) | 14 | 86% | 1.36 |
| Dodge | 6 | 83% | 1.17 |
| Intro, win | 7 | 71% | 1.14 |
| Ground attack | 30 | 67% | 1.37 |
| Movement (dash, hop, run) | 11 | 64% | 1.18 |
| Special | 20 | 60% | 1.42 |
| Grab, being thrown | 11 | 55% | 1.27 |
| Attack that starts from a run frame | 6 | 50% | 1.50 |
| Air (filmed as a tucked squat) | 9 | 44% | 1.62 |

### Things that are never filmed

- **Jumps.** Almost every jump left the frame (one "hop no higher than the knees" stayed in, once). Air poses are filmed as "a very tight squat balanced on the toes, knees
  tucked, feet never leave the ground", and the game lifts the sprite.
- **Travel.** Walks and runs are "on the spot, like on a treadmill, continuously, at least eight steps". A walk or
  run gets a whole clip to itself.
- **A prop that appears only during attacks** (a chair, a bag the weapon comes out of). Never ask the AI to make it
  appear. Make **two start images** of the same design, empty-handed and holding the prop: movement, hits and
  blocks start from the empty one, attacks from the other. One clip of pulling the prop out gives a short
  "whip-out" (two drawings) to play at the start of each attack, and the whole pull-out for the intro.
- **Thrown objects.** Film the throw with the object still in the hand. Cut the object from a frame where it is
  held still, and let the game fly it.
- **Effects.** Every filmed effect was drawn badly or baked into the body frames. Effects are separate images (on
  black for glowing things, on green for solid ones) or are drawn in code. For trails, impacts and rings the
  owner preferred code-drawn effects to both.

**Gate:** the prompt part of the pre-flight checklist. A search for the "never write" words is part of it.

## 5. Stages 4 and 5: test clip, then film

**The test clip** is the first clip of a character: the idle and the simple stance actions. Check that the face,
hair, clothes and weapon still match the start image at the end, and that the size held. If not, fix the design,
the start image or the lock, and film nothing else until it passes.

**The loop for every clip** (about 50 s to generate a 15 s clip, about 2 minutes end to end):

1. Check the composer settings just before submitting: video mode, resolution, length. The length reset itself
   once.
2. Submit, wait, download.
3. **File the download before starting the next generation.** Filing means: move it into the clip's folder, refuse
   a file identical to one already filed, cut the frames, run the automatic check, build the contact sheet.
4. **Log the submit**, including refused and failed ones: date, time, type, clip, result, take number.
5. Keep every take. Move a rejected take aside with a one-line note saying why. The post-mortem was only possible
   because nothing was deleted.

**Film in an order that survives a cut-off.** Safe kinds first (stance, crouch, combo, fall), risky kinds last
(air, specials, grabs). If the quota stops you, what exists is still a usable set, and the clips most likely to need
a retake are the ones still open the next day.

**Retakes.** A retake always changes the prompt: add one sentence that names the failed check. At most two retakes
per clip; after that, change the move or ask the owner.

## 6. Stage 6: look at the frames

Three passes, cheapest first.

### Pass 1: automatic (seconds per clip)

A silhouette measurement against the green background, sampled over the clip (`pipeline/check.py`):

| Measure | Meaning | Warn | Fail |
|---|---|---|---|
| Size at the end against the first frames | Camera drift (clips end in the start pose) | over 1.15 | over 1.30 |
| 90th percentile size over the clip | A close-up or dolly-in mid-clip | | over 1.30 |
| Frames where the figure touches the edge | Something was cut off | more than 1 | more than 5 |
| Non-green share of the outer 3% strip | Background not flat, or the figure leaving | over 2% | |

On the 172 measured clips this flagged 25. It caught every clip whose main fault was zoom, a close-up or leaving
the frame (21 of 21), and 10 more that were usable after scaling. That is the intended behaviour: warn, then scale.

**What it can't see:** turning to the camera, the look, the weapon count, drawn effects. Those need eyes.

Note on history: during filming, the check in use compared only the first and last frame with the start image
(height within 4%, feet within 3% of the frame, nothing touching the edge; `check.py --start`). The whole-clip measure above was built
for the post-mortem and validated on the finished clips, so its thresholds are tested on past data, not yet in a
new production run.

### Pass 2: the contact sheet and one frame at full size

Numbered frames, cropped to the figure so it is large enough to read (`review.py --crop`, with `--from`, `--to`
and `--step` for a long clip). Answer yes or no:

1. Side view for the whole clip? Look hardest at wind-ups and victory poses.
2. Same look as the start image (hair, face, clothes, attached parts)?
3. Exactly the right weapons and props, in the right hands? **Count them at full size**: a second sword was
   invisible on the sheet.
4. No drawn effects?
5. Did each move happen, in the right direction, with a clear held wind-up and a clear end pose?
6. Back in the start pose at the end?

Build frame file names from the number. Sorting names puts frame 100 before frame 11, which scrambled a sheet and a
loop search before it was fixed.

**A vision model for questions 1 and 3 is proposed, not built (untested):** send about 8 sampled frames with yes/no
questions ("is the chest or face turned to the viewer?", "how many swords?"). Those two faults are the ones the
automatic pass misses most often.

### Pass 3: choose the cheapest fix

| Level | Fix | Use it for | Costs |
|---|---|---|---|
| 0 | **Skip** the bad frames, or use a neighbour frame twice | Blur, an extra arm for a few frames, a flash, a camera-facing wind-up | Nothing |
| 1 | **Borrow** drawings from another clip of the same character | A move that doesn't return to the start pose; a missing in-between | Nothing |
| 2 | **Reverse** a clip or part of one | A missing recovery, rise or walk back | Nothing |
| 3 | **Scale and shift** each drawing when packing | The character drawn bigger (corrected up to 1.7x) or slid across the frame | Nothing |
| 4 | **Edit one frame**: erase a stray piece, or redraw the frame with an image edit | A loose object after a throw; one frame turned to the camera | Nothing, or one image |
| 5 | **Retake** with the failed check written into the prompt | The move is wrong, faces the camera throughout, or left the frame | One video |
| 6 | Fix the lock, the start image or the design, then retake | The look drifted | One image and the videos after it |

How far the cheap levels go: one character's first 8 clips needed no retake at all, although they contained a
close-up cut, a chest turned to the camera, a third arm and size drift. All were fixed at levels 0 to 3.

Evidence for level 4: erasing was used on two clips. Redrawing a frame with an image edit is in the pipeline's
design but **was not used in this project (untested here)**.

An early rule said a clip that fails the size check is regenerated, not scaled. Practice reversed it: 34 clips
grew more than 15% and were corrected by scaling at no cost. Retake for size only above about 1.30, or when the
figure leaves the frame.

## 7. Stage 7: decide the final cut

- **Write the picks as a script, not by hand.** One line per animation: the clip, the frame numbers, the timing,
  and a comment on every choice ("123 skipped: the blade tip touches the top edge"). Re-picking a move is then a
  one-line change, and the reasons survive.
- **Ground every drawing automatically** (lowest body pixel onto the feet line) before judging anything by eye.
- **Find loops by measurement.** Compare silhouettes to find the cycle of a walk or idle. A good loop scored above
  0.95; walks that "looked weird" scored 0.75.
- **Correct size by silhouette area**, not by height or head width: the square root of the area against the idle's.
  Use one value per animation for held poses so they don't pulse. Area fails on upright poses (size them by height;
  standing straight was about 1.10 times the ready-pose height) and when a prop or wings change the area (mask
  them out, or set the value by hand).
- **Take the idle from a held part of a clip, not from frame 1.** Frame 1 is the still start image and the first
  second drifts.
- **Pack with one shared cell and one anchor** for all animations of a character, so nothing jumps when the game
  switches animation.
- **The audit sheet:** every drawing of every animation on one sheet, with a feet line and the idle's head line.
  Look at all of it before anyone else sees the result. It caught camera-facing wind-ups in four moves and a third
  arm that the automatic checks and the per-clip review had both missed. Also compare one drawing of every
  animation with the idle at full size: the half-size sheet hid cut heads.
- **Then a viewer page** with every animation looping at game speed, and only then a play test.

**Gate:** a clean audit sheet, then the owner's sign-off in the viewer. Every stand-in (a borrowed move) is marked
in the picks script and named in the report.

## 8. Typical numbers

| Measure | Value | Scope |
|---|---|---|
| First take clean | 68% | 132 clips; by character 50% to 88% |
| First take at least partly usable | 91% | |
| Videos per usable clip | 1.32 | |
| Clips that needed a retake | 31 of 132 | 40 retakes in all |
| Drawings used per usable clip | 15 (median) | 8.6% of the frames cut at 12 fps |
| Animations per clip | 2.5 | |
| Drawings per video, retakes included | 12.7 | |
| Clips for a full playable character | 13 planned; budget about 16 videos | |
| Clips for a simple enemy | 4; budget 5 | |
| Videos lost before filming rules were in place | 31 of 197 (16%) | |

The first-take rate did not climb steadily over the week, because each new character brought new risks. What fell
was the severity: after the flat start image and the tripod wording there were no camera runaways, and the last
day reached 82% first take on 22 clips.

## 9. Failure modes, by what they cost

| # | Failure | Cost in videos | What triggers it | What fixed it |
|---|---|---|---|---|
| 1 | Design or start image changed after filming | 24 | Filming before approval | The stage 1 and 2 gates |
| 2 | Choreography misread | 12 | Moves where the body bends or twists; the key action at the end; abstract verbs ("point", "shuffle"); a second job for the weapon hand | Describe the pose (where each hand, foot and the weapon is); put it early; do it twice |
| 3 | Turning to the camera | about 8 | "Pulls the arm far back", hip twists, arms spread wide, victory poses, a frontal design face | The wind-up as a still, side-on pose; "nose points at the right edge"; a profile design |
| 4 | Zoom, close-up, dolly-in | about 7 | A seam in the start image; drama words; prop actions near the face | A flat start image; tripod block first, reminder last; plain words |
| 5 | Weapon or prop errors | about 4 | The weapon not placed per move; the weapon hand given another job | "Exactly one ... the other hand is always an empty fist"; "stays gripped in the front hand during every movement" |
| 6 | Look drift | about 2 | Describing clothing actions; folding wings; violent airborne motion | Name every item in the lock with "never changes"; never describe clothing coming open |
| 7 | Start image or design wrong for video | 3 (+4 pending) | A three-quarter or viewer-facing design | The design check in stage 2 |
| 8 | Leaving the frame | 2 | Any jump | The tucked squat |
| 9 | Effects drawn | 1 | Fast impacts | The explicit no-effects list; skip the odd frame |
| 10 | Strike too fast for the frames | 0 (quality) | A one-second strike at 12 fps gives 2 to 5 frames | Slow the strike; cut at the video's own frame rate |

Words that caused failures, and what to write instead, are in `SCRIPT-PROMPTS.md`, section 8.

## 10. Quota and cost planning

The two billing models pull in opposite directions. Find out which one applies before writing the clip plan.

| | Limit counts **videos** (a subscription) | Billed **per second** (an API) |
|---|---|---|
| Cheapest clip | The longest one, filled | The shortest one that holds the moves |
| Clip length | 15 s: two moves done twice, or three short poses | 10 s for two moves, about 6 s for one move or a loop **(untested)** |
| What to save | Videos: salvage before any retake | Seconds: cut settles and holds to 1 s each |
| Risk | The cap arrives without warning | Long holds cost money and give no drawings |

**Frame rate.** The videos were 24 fps but were cut at 12 fps, which discards half the frames. Cutting at the
video's own rate is free and gives more drawings for fast strikes. A 10 s clip at 24 fps has more frames than a
15 s clip at 12 fps. This is a recommendation **(untested)**: all the numbers in this guide come from 12 fps cuts.
Don't mix two rates in one clip's picks, because the frame numbers change.

### When the limit counts videos

What was observed on one provider's subscription, as a pattern to expect, not as that provider's rules:

- The limit counted videos, not seconds. A 6 s clip cost the same as a 15 s clip.
- The "N videos left" label was unreliable: it read "1 left" through 7 more videos, and "2 left" while submits
  were refused.
- Daily stops varied widely. A stop late in a heavy week is most likely a **weekly** cap (inferred, not
  confirmed).
- Once capped, retrying every few hours only used up submits and returned nothing until the reset.
- Images had their own allowance and kept working when video stopped; image edits were capped later the same day.

So: check the usage page at the start of a session, stop probing once capped, and do image work (designs, start
images, effect images, backgrounds) while video is blocked. Prepare every prompt and start image in advance, so a
character costs only its clips and about half an hour at the keyboard when video returns.

### When billed per second

**All dollar figures here are estimates.** They use an assumed price range of $0.05 to $0.08 per second. The project itself
ran on a subscription, so they are what the same work would cost on such an API, not a bill.

| | Measured | With 10 s clips, 24 fps and the gates (estimate) |
|---|---|---|
| Seconds per usable clip | 19.4 (1.32 takes x about 14.7 s) | about 13 (1.15 takes x about 11.5 s) |
| Cost per usable clip | $0.97 to $1.55 | about $0.65 to $1.05 |
| Cost per drawing | $0.063 to $0.10 | |
| A full character | about $14 to $35 in videos (five characters; a sixth, filmed twice after a redesign, cost $30 to $47) | |
| A simple enemy (4 clips) | $3.0 to $4.8 | |

In a typical 15 s two-attack clip, only 6 to 8 seconds give drawings (the wind-up, strike and freeze of each
move). The rest is settling, returning and the end hold, and the first second is never usable.

### A budget rule of thumb

Clips planned plus about 20% for retakes (13 clips became a budget of about 16). The test clip is the first of the planned clips, not an extra one. Add the design and start-image images,
which are cheap and worth spending freely: every fault caught in an image saves videos.

## 11. A short summary, and where the evidence differs

The method can be summarised as: plan, write, combine, look, decide. The files support that, with these
corrections and additions.

| Summary says | The files show |
|---|---|
| Plan, then write | There is a gate between them that matters more than either: the **start image**. It explained more of the zoom failures than any wording |
| Two moves per clip | True for attacks. Simple-action clips hold four or five poses, chains hold three hits or a whole fall, and walks and runs get a clip each |
| "Done twice" | Well supported, but from a handful of targeted cases, not a controlled comparison |
| Automatic checks for zoom, edge and background | During filming only the first and last frame were checked. The whole-clip check was written afterwards and validated on past clips |
| Vision checks for profile and weapon count | Proposed in the post-mortem. Not built, not used |
| Salvage: skip, borrow, reverse, scale, edit one frame | Skip, borrow, reverse and scale are well evidenced. Editing was only erasing (two clips); the AI redraw of a frame was not used |
| Decide the final cut | Two steps are missing from the summary: a **test clip** before the batch, and **filing and logging every take at once**. Both were essential |
| (not mentioned) | **Effects are never filmed**, and jumps, travel and thrown objects are left to the game |
| (not mentioned) | **Check what you already own** before scripting a clip: spare poses and reversed clips supplied whole moves |
| (not mentioned) | 10 s clips and 24 fps cutting are recommendations from the analysis. Neither was used in production |
