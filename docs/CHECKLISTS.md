# Checklists

Generic pre-flight and QA checklists for image-to-video sprite clips. They go with `SCRIPT-PROMPTS.md`; the
reasons and numbers are in `METHOD.md`. Every "no" in the pre-flight lists cost real retakes on the project these
come from. Fix a "no" with an image, not with a video: images are cheaper and usually have their own allowance.

Lines marked *example* hold one project's values. Replace them with your own.

## A. Before any video: the plan (once per character)

- [ ] The move list is written as one table and the owner has approved it.
- [ ] Each move has its number of drawings.
- [ ] Travel, jumps, thrown objects and effects are marked as the game's job, not the video's.
- [ ] The moves are grouped into clips: at most two attacks per clip, similar body heights together, risky kinds
      (air, grabs, prop actions) in their own clips.
- [ ] Existing clips were checked for spare poses and for parts that work reversed.
- [ ] The clips are in filming order, safest first.
- [ ] You know which billing applies (per video or per second) and chose the clip length for it.

## B. Before any video: the design (once per character)

- [ ] The owner has approved the design. Nothing is filmed from an unapproved design.
- [ ] The face is in profile, looking the way the character faces.
- [ ] The body is side-on. A shield or other wide prop shows its edge, not its face, to the camera.
- [ ] The character holds exactly the props it will always have, drawn clearly.
- [ ] Nothing in the design has to fold, open, come off or fly.

## C. Before any video: the start image (once per character)

Every clip of the character uses this one file.

- [ ] Wide format at the largest size the provider accepts (*example:* 16:9, 1792x1008).
- [ ] Whole body inside the frame with space all round (*example:* body about 57% of the frame height, feet
      about 80% down, centred).
- [ ] **One flat background colour over the whole frame. No box, seam or change of texture around the figure.**
      If you shrink a picture onto a bigger canvas, cut the figure out first and fill the canvas with the same
      green the provider itself produces (*example:* for Grok about RGB 43,174,62).
- [ ] Checked by stretching the green channel: the background is one flat tone (`pipeline/start_image.py` writes
      this check image).
- [ ] No floor, no shadow, no text, no second figure.
- [ ] The start image's size and feet position are measured and saved, so every clip can be compared with it.

## D. Before each submit: the prompt

- [ ] It starts with the CAMERA block and ends with the REMINDER line.
- [ ] The LOCK block is pasted unchanged, with the no-effects list.
- [ ] One or two moves only, or one move done twice. Each has its own wind-up second, action second and frozen
      second.
- [ ] Every second has one job.
- [ ] The wind-up is described as a still pose: where each hand, the prop and the feet are.
- [ ] The last action ends at least 2 seconds before the end of the clip.
- [ ] It says what each hand holds during each move.
- [ ] It contains none of the "never write" words (`SCRIPT-PROMPTS.md`, section 8). Run a text search,
      or let `pipeline/script_prompt.py` warn.
- [ ] It is under about 3,000 characters.
- [ ] **The whole prompt is in the box:** read the box's text length back (a script, or select all) and compare it
      with the file. Typed text can lose its start.
- [ ] The composer shows the right mode, resolution and length **just before** you submit.
- [ ] Submit **once**, then confirm the job started ("Generating", or the page moved to a new post). A second click
      makes a second video.

## E. The test clip (the first clip of a character)

- [ ] The face, hair, clothes and props still match the start image at the end of the clip.
- [ ] The automatic check shows no zoom warning.
- [ ] The character looks the way it faces, not at the viewer, while standing and while moving.
- [ ] The owner has seen it, if the character is new.

If any answer is "no": fix the design, the start image or the LOCK. Film nothing else until it passes.

## F. After each clip: file and log (before the next submit)

- [ ] The download is in the clip's folder. A file identical to an earlier clip was refused.
- [ ] The frames are cut and a numbered contact sheet exists.
- [ ] The submit is logged: date, time, type and length, character and clip, take number, result.
- [ ] Refused and failed submits are logged too, with the exact message and any reset time shown.
- [ ] A rejected take is moved aside with a one-line note. Nothing is deleted.

## G. After each clip: QA (about 2 minutes)

**Automatic** (`pipeline/check.py <char> <action> --start <image>`)

- [ ] Size at the end against the first frames is under 1.15 (over 1.30 fails).
- [ ] The 90th percentile size over the clip is under 1.30.
- [ ] The figure touches the frame edge in at most 1 sampled frame (more than 5 fails).
- [ ] The outer strip of the frame is clean background (under 2% other pixels).

**By eye: the contact sheet, and one frame at full size**

- [ ] Side view for the whole clip. Check wind-ups and victory poses first.
- [ ] The same look as the start image: hair, face, clothes, attached parts.
- [ ] Exactly the right props, in the right hands. Count them at full size.
- [ ] No drawn effects: streaks, sparks, smoke, glow, speed lines.
- [ ] Each move happened, in the right direction, with a clear held wind-up and a clear end pose.
- [ ] The character is back in the start pose at the end.
- [ ] *Project rules, example:* the game's own rules for this character (one project's were "only one named
      character may carry a certain weapon" and "an enemy's wind-up is held 1 to 2 s, because it becomes the attack
      warning").

**Decide: the cheapest fix first**

| Problem | Fix | Costs a video? |
|---|---|---|
| A few bad frames (blur, an extra arm, a flash) | Skip them, or use the neighbour frame twice | No |
| A move ends wrong or doesn't return to the start pose | Borrow frames from another clip of the character | No |
| A recovery, a rise or a walk back is missing | Play the clip, or part of it, reversed | No |
| The figure grew (up to about 1.3; 1.7 was still corrected) or slid | Shrink and shift each drawing when packing | No |
| A stray piece away from the body | Erase it in those frames | No |
| One frame turned to the camera | Skip it. Or redraw that frame with an image edit *(in the pipeline's design; not tried on this project)* | No, or one image |
| The move is wrong, faces the camera throughout, or left the frame | Retake, with the failed check written into the prompt | Yes |
| The look drifted | Fix that item's line in the LOCK, then retake | Yes |

- [ ] A retake changes the prompt. At most two retakes per clip; then change the move or ask the owner.

## H. Before sign-off: picks, pack and audit (once per character)

- [ ] The picks are a script: one line per animation, a comment on every skipped or borrowed frame.
- [ ] The number of drawings of each move matches what the game needs.
- [ ] Every drawing was put on the feet line automatically.
- [ ] Loops (idle, walk) were found by comparing silhouettes, and score above about 0.95.
- [ ] The idle comes from a held part of a clip, not from frame 1.
- [ ] Sizes were corrected by silhouette area against the idle; upright poses and prop poses were sized by hand.
- [ ] All animations share one cell and one anchor.
- [ ] The audit sheet shows every drawing of every animation with a feet line and a head line, and you looked at
      all of it.
- [ ] One drawing of every animation was compared with the idle at full size.
- [ ] Every stand-in (a move borrowed from another) is marked in the script and listed in the report.
- [ ] The owner has seen every animation looping at game speed and has signed off.

## I. Start of each session: quota

- [ ] The provider's usage page was checked (daily and weekly, if it shows both).
- [ ] Today's logged submits were counted.
- [ ] If the limit counts videos: the clips are the longest length, and filled.
- [ ] If billing is per second: the clips are the shortest length that holds their moves.
- [ ] If a submit is refused for a usage limit: stop submitting, log it, and switch to image work or picking.
