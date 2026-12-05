# Example: two sword attacks  (clip `attacks`)

An invented character. The key attack comes early, each attack has a held wind-up and a freeze, and the last action
ends 3 seconds before the end of the clip.

| | |
|---|---|
| Gives | Attack 1 (6 frames), attack 2 (7 frames), and the two held wind-ups as attack warnings |
| Start image | the character's start image (`start_image.py`) |
| Clip | 15 s, 720p |

## Timeline
| Time | What the body does | Frames to pick |
|---|---|---|
| 0-1 s | Stands in the start pose. | none (settle) |
| 1-2 s | Draws the sword back low behind her hip, chest still side-on; freezes. | attack 1: 1, 2 (warning) |
| 2-3 s | Attack 1: a quick slash forward to the right at chest height. | attack 1: 3, 4 |
| 3-4 s | Freezes at the end of the slash. | attack 1: 5 |
| 4-6 s | Returns to the start pose and holds it. | attack 1: 6 |
| 6-8 s | Raises the sword high above her head with both hands; freezes. | attack 2: 1, 2 (warning) |
| 8-9 s | Attack 2: cuts straight down in front of her to knee height. | attack 2: 3, 4 |
| 9-10 s | Freezes at the bottom of the cut. | attack 2: 5 |
| 10-12 s | Straightens up into the start pose. | attack 2: 6, 7 |
| 12-15 s | Holds the start pose, exactly as at the start. | none |

## Prompt
A 15 second clip of two sword attacks, all on the same spot. She is completely alone: no second person and no other hand ever appears. Second 0 to 1: she stands in her start pose exactly as in the first frame. Second 1 to 2: still seen exactly from the side, she draws the sword back low behind her hip, the blade pointing back toward the left edge of the frame, her chest and face still turned to the right edge, and freezes in that pose. Second 2 to 3: she slashes the sword quickly forward to the right at chest height, her arm stretched out. Second 3 to 4: she freezes at the end of the slash. Second 4 to 6: she returns to her start pose and holds it still. Second 6 to 8: she raises the sword high above her head with both hands on the grip and freezes in that pose. Second 8 to 9: she cuts straight down in front of her to the height of her knees. Second 9 to 10: she freezes at the bottom of the cut. Second 10 to 12: she straightens up into her start pose. Second 12 to 15: she stands in her start pose, exactly as at the start, and holds it. Exactly two attacks. The sword stays gripped in her front hand during every movement.

_Sent with the camera, lock and reminder added: `python pipeline/script_prompt.py <char> attacks`_

## Checks
- [ ] Exactly two attacks, in this order, each with a held wind-up and a sharp frozen frame
- [ ] Side view facing right in every frame; chest never turned to the camera
- [ ] `check.py` passes (no zoom); feet end where they started
- [ ] Head, feet and sword inside the frame in every frame
- [ ] No trails, sparks or dust drawn
- [ ] Hair, armour, cape and sword unchanged from the start image
