# Provider: Grok Imagine (grok.com)

These are the browser steps for each generation, driven through Claude in Chrome (or by
hand). They were tested on the grok.com/imagine UI. If the UI changes, update this file.

## Before you start
- Use the Chrome **on the machine that runs the scripts**, so downloads land in the
  Downloads folder in `config.json`. If downloads never appear, the session is driving
  another machine's Chrome. Connect the right one (`switch_browser`; the user clicks
  Connect in the extension side panel).
- Log in to grok.com in that browser yourself.

## Image (clean / pose)
1. Open `https://grok.com/imagine`.
2. Upload the reference by setting the hidden `input[type=file]` (`find` "file input" +
   `file_upload`). **Never click Upload**: it opens a native dialog.
3. Optional: for poses that need horizontal room (a long reach), open the composer's
   aspect-ratio button and pick **16:9**.
4. Click the prompt box, type one throwaway character, clear it (Ctrl+A, Delete), then
   type the image prompt. The first keystrokes in a fresh box are sometimes dropped.
5. Press Enter and wait about 20 s. The page becomes `.../imagine/post/<post id>?conversation=...`.
6. If the result drifts (wrong angle, extra props, wrong facing), use **Regenerate** once.
7. Download: `find` the Download button in the image toolbar (the one inside the
   "Segments / Precise Edit / ..." bar, **not** "Download All", which gives `segments.zip`).
   The file is `grok-image-<post id>.jpg`.
   `python pipeline/grab.py <char> <action> image <post id>`

## Video
1. On the pose image post: **Make Video** (right panel) > **Add Prompt**.
2. Click the prompt box, type a throwaway character, clear it, then type the video prompt.
3. Check the composer is in **video** mode (camera icon selected, it shows "720p 6s").
   Add Prompt sometimes opens it in image mode, so click the video icon.
4. Click submit (bottom-right of the box) and wait about 30 s.
5. If Grok asks **"Which video do you prefer to keep?"**, compare both mid-motion and
   click "I prefer this" under the better one.
6. Download: `find` "Download" next to "Post to X". The file is
   `grok-video-<conversation id>.mp4`.
   `python pipeline/grab.py <char> <action> video <conversation id>`
   This also writes `pose.jpg` from frame 1 when the image download wasn't kept.

## Reusing a pose for more videos
Note the image post URL (`.../imagine/post/<post id>`) and `navigate` back to it for
each video, then Make Video again. Several videos from one pose share a conversation id,
so grab each before starting the next.

## Gotchas
- Escape closes the post. Don't use it on Grok's survey popup; navigate back instead.
- Regenerate on a video post makes another take of the same prompt. Extend continues a
  video that ends too early.

## Seen in December 2026 (may change)
Notes from one project's run of about 200 image-to-video clips on one subscription account.
- **Video:** 24 fps. Lengths 6, 10 and 15 s; resolutions 480p, 720p and 1080p. A 15 s clip
  gives room to do the key move twice and still return to the start pose.
- **The composer can reset** the length to 6 s (and the mode to image). Check mode,
  resolution and length before every submit.
- **Limits:** on the subscription the video limit counted videos, not seconds, and the
  "N videos left" label was not reliable. There is a weekly allowance as well as a shorter
  one; image generation has its own. A refused submit shows "Usage limit reached" at about
  50% progress, and retrying does not help: wait for the reset.
- **Downloads:** after clicking Download, wait a few seconds before navigating away, or
  the file is lost.
- **Long prompts:** prompts of about 3,600 characters froze the page. 2,000 to 3,000
  worked.
- **Extend** continued from the exact last frame, but in the one try the character turned
  to the camera and gained a prop.
- **Start image:** a figure inside a box of a different green went with zooming in, but an
  A/B test (2026-12-06) showed the seamless image zooms too with an old prompt. What held the
  camera was the prompt's CAMERA block first and REMINDER line last. Still use
  `pipeline/start_image.py` for a clean picture (see "The start image" in `docs/PIPELINE.md`).
- **Typed prompts can lose their start.** Typing a long prompt into the "Describe your
  edit" box once kept only its last 200 of 870 characters. Put the text in at once (paste,
  or a script's insertText) and read the box's length back before sending.
- **Submit once.** Clicking Submit can start the video while the page stays on the
  composer; a second click made a second video. Wait for "Generating" or a new post URL.
- **Images (2026-12-07):** a text-and-reference image prompt returned one picture, not
  four. Aspect ratios include 2:3 (good for a standing design). Image prompts and edits
  did not move the weekly usage figure.
- **Usage:** the dashboard's billing page shows the weekly included usage as a whole
  percent; a 15 s 720p video took about 0.5 to 0.75%. "Additional usage" (paid credits)
  stays off unless the owner chooses it.
- **Image to video changes the size:** a 1792x1008 start image gives a 1280x704 video at
  720p, so measure clips against the image in fractions of the frame, not pixels.
