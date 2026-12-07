# Script prompts: video prompts written to the second

An optional way to write the **video prompt** for side-view sprite clips. Instead of one sentence ("she swings her
sword"), the prompt is a short script: a fixed camera block, then every second of the clip has one job, then a lock
block that pins the character down, then a one-line reminder. It came out of about 170 measured image-to-video clips
of 11 characters made with Grok Imagine for one game (late 2026). Rules marked *example* show one project's wording;
replace them with your own. `METHOD.md` has the numbers behind them.

Nothing here adds an animation type or changes the pipeline. A script is the text you give the provider in the
video step. In the pipeline's own terms, the ACTION part is the character's `motion` line for an action, the LOCK is
character detail, and CAMERA and REMINDER are the shared, generic template.

What it gives that one-sentence prompts did not:
- **Several animations from one generation.** A 15 s clip holds a chain (two attacks, or knockdown, lying, get-up).
- **Sharp frames where you need them.** Each action ends in a frozen pose, so there is an unblurred frame to pick.
- **Animations that join.** Every clip starts and ends in the start pose, so the picked animations connect.

## 1. The rules
1. **One clip = one action, or one chain that belongs together** (an attack and its follow-up; crouch, hold, stand
   up; knockdown, lie, get up). Unrelated actions in one clip gave wrong directions and camera-facing poses.
2. **Fixed beats.** Write the time into the prompt: `Second 0 to 1: ... Second 1 to 2: ...`. One job per beat:
   a wind-up second, an action second and a frozen second for each action.
3. **Hold poses.** "He freezes with the blade low beside his hip" gives clean frames. Fast motion gives blur.
4. **Start and end in the start pose,** written as "exactly as in the first frame" and "exactly as at the start".
5. **The key action early, and twice.** An action placed in the last 1 to 2 seconds was never performed. The second
   copy of a risky move is a free spare.
6. **One LOCK block per character,** identical in every prompt for that character. Change it in one file only.
7. **The camera block first and the reminder last.** Together they cut the dolly-ins; the start image mattered even
   more (see "The start image" in `PIPELINE.md`).
8. **Yes/no checks.** Each script lists what the clip must show. A "no" = a retake, with the failed check written
   into the prompt as a sentence (section 7). Run `check.py` first: it measures the camera.

## 2. Keeping the character the same size in every clip
- Start every clip of a character from the **same** start image, at the same size (`start_image.py`).
- The CAMERA, LOCK and REMINDER forbid camera moves, zoom and turning to the camera.
- Measure each clip with `check.py --start <image>`. A clip that grows a little (up to about 1.15 to 1.30) is
  fixed by **scaling it back at export**, frame by frame, at no cost. Retake only above about 1.30, or when the
  figure is cut off.

## 3. The template

Fill the `{slots}`. Keep CAMERA, LOCK and REMINDER word for word the same in every clip of one character.
`{facing}` is the side the character faces (the pipeline's `config.json` value). Use the character's pronoun
throughout.

```
CAMERA (always first)
One single locked-off wide shot, filmed from a tripod far away. The framing of the first frame never changes from
the first second to the last: the same wide view, and {he} stays the same small size, filling only the middle half
of the frame's height, with plenty of empty {background colour} all around {him}, {his main prop} and {his feet}.
There is never a close-up, not even during small hand movements: every action is seen from far away as a
whole-body movement.

ACTION
A {N} second clip of {one plain sentence: what happens}, all on the same spot. {He} is completely alone: no second
person and no other hand ever appears.
Second 0 to 1: {he} stands in {his} start pose exactly as in the first frame.
Second 1 to 2: {the wind-up, described as a still pose: where each hand, the prop and the feet are}, and freezes
               in that pose.
Second 2 to 3: {the action: direction ("straight forward to the {facing}"), height ("at chest height"), which hand}.
Second 3 to 4: {he} freezes at the end of the {action}.
Second 4 to 5: {he} returns to {his} start pose and holds it still.
{Second 5 to 9: the second move in the same pattern, or "the same {move} again"}
Second {N-1} to {N}: {he} stands in {his} start pose, exactly as at the start, and holds it.

PROPS
{What each hand holds during every move, e.g.: The {prop} stays gripped in {his} front hand during every movement;
{his} other hand stays an empty fist and never holds the {prop}.}

LOCK (identical in every clip of this character)
{He} stays in the centre of the frame, in strict side view facing {facing} the whole time: {his} nose points at
the {facing} edge of the frame, {his} eyes look at the {facing} edge of the frame, never at the viewer; {his} torso
stays side-on and {he} never opens {his} chest toward the camera, never turns {his} back to the camera and never
faces the camera. {His} whole body and the whole {prop} stay inside the frame at all times. Camera completely
static, no zoom, no cuts, no close-up: {his} whole body from head to {feet} is visible in every frame, at the same
small size as in the first frame. Keep the {style} style and every detail identical through the whole clip:
{hair: colour, length, style} that never gets shorter or changes colour, {face details} that never change,
{clothes, top to bottom, with colours}, {footwear}. {He} holds exactly one {prop: material, shape, colour, size
relative to the body} in {his} front hand the whole time: it never leaves {his} hand, never changes size or shape,
and no second {prop} ever appears. {Other items: where they are, and "never touched" or "never comes off".}
No glow, no sparkles, no smoke, no motion trails, no speed lines, no sparks, no dust, no impact effects.
Background: {background}, no shadow, nothing else appears.

REMINDER (always last)
Reminder: the camera stays wide and completely still for all {N} seconds and never moves closer to {his} face,
hands or feet.
```

Send it as one paragraph. Aim for 2,000 to 3,000 characters in all. A prompt of about 3,600 characters froze the
provider's page; if yours is that long, type it in two parts (the action, then the lock).

A character with no prop replaces the prop sentence with: "{His} hands are always empty: no weapon and no object
ever appears in them."

## 4. Where each part lives

| Part | Scope | Suggested home |
|---|---|---|
| CAMERA, REMINDER | The same for every character, except the pronoun and the prop name | One shared text, with slots |
| LOCK | One per character | One file or one `characters.json` entry per character, never edited per clip |
| ACTION, PROPS | One per clip | One prompt file per clip |

In the pipeline's own terms: ACTION and PROPS are the character's `motion` line for an action, the LOCK is
character detail, and CAMERA and REMINDER belong in the shared, generic template.

## 5. Clip length and pacing

| Clip | What fits | Use it when |
|---|---|---|
| About 6 s | One move, or one pose and a hold; a walk or idle loop | Billing is per second |
| About 10 s | Two attacks, or one attack done twice | Billing is per second *(recommended, not yet tested in production)* |
| About 15 s | Two attacks with long holds, a chain (a 3-hit combo; fall and get-up), or four or five simple poses | The limit counts videos, not seconds |

- An attack needs about 4 to 5 s in the video: settle 1 s, held wind-up 1 to 2 s, strike 1 s, freeze 1 s, return.
- At most two attacks per clip. Three were judged too crowded.
- **Do a risky move twice.** The second copy is a free spare.
- Put the key action early. The last action must end at least 2 s before the end of the clip; an action placed in
  the last second was never performed.
- The video plays the move slowly and clearly. The engine sets the real speed.
- Cut the frames at the video's own frame rate when you can. Cutting a 24 fps video at 12 fps discards half the
  candidate drawings *(recommended, not yet tested in production)*.

## 6. How to film things that don't film well

| Wanted | Write | The engine does |
|---|---|---|
| A jump or an air pose | "a very tight squat balanced on {his} toes, knees tucked to {his} chest, feet never leave the ground" | Lifts the sprite |
| A walk or a run | "on the spot, like on a treadmill, continuously, at least eight steps, never stands still", in a clip of its own | Moves the sprite |
| A throw | The throw with the object still in the hand | Flies the object (cut from a frame where it is held still) |
| A move that starts from a run | Use a frame of the character's own run clip as the start image | |
| A grab | A reach into empty air, with "completely alone: no second person and no other hand ever appears" | Places the opponent |
| Magic, smoke, sparks, trails | Nothing: add the no-effects list | Draws effects from separate images or in code |
| A projectile that must animate | One image of it, then one clip of it "in place, same place and size" on plain black | Flies the loop |

## 7. Wording that fixed a named fault

Each line was added after one failure, and the retake came out right. No phrase raises the first-take rate on its
own (see `METHOD.md`).

| Fault | Wording |
|---|---|
| Close-up or dolly-in | The CAMERA block first and the REMINDER last |
| Two weapons appear | "exactly one {prop} in the whole picture ... {his} other hand is always an empty fist. No second {prop} ... ever appears" |
| The prop vanishes when its hand does other work | "The {prop} stays gripped in {his} front hand during every movement; {his} other hand stays empty" |
| The wind-up faces the camera | The wind-up as a still, side-on pose: "draws the {prop} back low behind {his} hip ... chest and face still turned to the {facing} edge" |
| Looks at the camera | "{his} eyes always looking at the {facing} edge of the frame, never at the viewer", plus a profile face in the design |
| A kick lands with a pointed toe | "foot flexed, toes pointing straight up at the sky, the whole flat sole faces the {facing} edge, heel leading" |
| Clothing flies off | Describe the arms' pose instead of the clothing, and add "the {coat} never comes off" |
| A feature drifts (beard, hair) | Add "that never grows or changes" to that item in the LOCK |
| The move never ends in the start pose | "exactly as at the start"; if it still fails, borrow the last drawing from the idle |
| Unclear count | State the number and the pace: "six clear slashes, one per second" |

## 8. Never write

Each of these caused a failed or partly failed clip.

| Avoid | What happened | Write instead |
|---|---|---|
| jump, leap, hop high, somersault, flip | Leaves the frame, turns to the camera, blurs | The tucked squat; the engine lifts it |
| Drama words: ultimate, huge, massive, focused, epic, powerful, gigantic | A dolly-in to a waist-up close-up | Plain sizes: "a big cut", "a club as long as she is tall" |
| arms spread wide, opens the coat, throws the cape, folds the wings | Chest to the camera; clothing flies off and never returns; wings vanish | The arms' pose; "the coat never comes off" |
| Loose words for clothing or shoes: drag, slip, flap, loose | The shoes came off in the first second and stayed on the floor | "{his} shoes stay on {his} feet the whole time" |
| points it at, points at | A pointing finger appears | Say where the body part is |
| a shuffle, footwork in the stance | An ordinary walk | A lunge and a step back, each done twice |
| The key action in the last 1 to 2 seconds | It is never performed | Put it early; do it twice |
| Two-hand moves that bend the body (a stab straight down) | The body stays upright | Film it standing, or accept the upright version |
| A second job for the prop hand (grab, slap) | The prop vanishes or moves to the hip | The free hand does it |
| "flies through the air" for a knockback | The figure breaks apart or loses parts | "is knocked back off {his} feet and lands on {his} back" |
| magic, glow, smoke, muzzle flash, sparks | Drawn badly and baked into the body frames | Never film effects |
| The name of an existing game, film or character | The AI copies it | Describe your own design |

A text search for these words is the last step before submitting.

## 9. A filled example (labelled: one project's enemy clip, 15 s)

Only the ACTION part is shown; CAMERA, LOCK and REMINDER are as in the template.

```
A 15 second clip of two attacks of a hunched raider with a skull mask and a heavy cleaver. Second 0 to 2: he stands
in his hunched pose exactly as in the first frame, the cleaver held low in front of him. Second 2 to 4: still seen
exactly from the side, he draws the cleaver back low behind his hip, his arm bent, the blade pointing back toward
the left edge of the frame, his chest and face still turned to the right edge, and freezes in that pose for one
full second. Second 4 to 5: he jabs the cleaver straight forward to the right at chest height, a short fast thrust,
his arm stretched out, his body still side-on. Second 5 to 7: he pulls the cleaver back and stands in his pose, and
holds it still for one second. Second 7 to 10: he raises the cleaver high above his head with both hands on the
grip, the blade pointing up, and freezes in that pose for one full second. Second 10 to 11: he hacks the cleaver
straight down in front of him to the height of his knees, bending forward. Second 11 to 12: he freezes at the
bottom of the swing. Second 12 to 15: he straightens up and stands in his pose, exactly as at the start.
```

This is the retake, as sent. The first take pulled the cleaver back "beside his right shoulder" and the chest
turned to the camera; the low, side-on wind-up behind the hip worked. The two held wind-ups are the
drawings an engine can show as the attack warning.

## 10. Printing a prompt
Keep scripts in `characters/<char>/scripts/` (one `.md` per clip, plus `_LOCK.md` with `## Camera`, `## Lock` and
`## Reminder` sections), then:

    python pipeline/script_prompt.py <char> <clip>

prints CAMERA + the script's `## Prompt` section + LOCK + REMINDER as one paragraph, ready to paste. Lines that start
with `_` are notes and are not sent. It warns when the prompt is over 3,000 characters or uses a word from section 8.
See `docs/examples/` for a filled-in script and lock file (an invented character).

A script file:

    # <Character>: <clip name>  (clip `<clip>`)

    | | |
    |---|---|
    | Gives | <animations this clip is cut into, with frames wanted for each> |
    | Start image | <the character's start image> |
    | Clip | <6, 10 or 15> s, 720p |

    ## Timeline
    | Time | What the body does | Frames to pick |
    |---|---|---|
    | 0-1 s | Holds the start pose. | none (settle) |
    | 1-2 s | ... | A1, A2 |

    ## Prompt
    <one paragraph built from the timeline, with the seconds written in>

    ## Checks
    - [ ] ...

## 11. Getting more out of each clip
A 15 s clip has 181 frames at 12 fps (361 at 24) and an animation needs 4 to 10, so most frames are spare.
- **Play it backwards.** A wind-up reversed is a recovery; crouching down reversed is standing up.
- **Borrow poses.** A frozen pose in one clip can start or end an animation from another clip of the same start image.
- **Note the spares.** Unused good poses are worth listing; later animations can use them.
