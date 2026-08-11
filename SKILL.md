---
name: topic-to-whiteboard-video
description: >-
  Turn a Chinese topic, idea, article, or narration recording into a complete
  hand-drawn whiteboard MP4 within one standalone Skill: write and confirm the
  narration, plan 3–4 semantic scenes, generate animation-ready illustrations,
  synthesize or align Chinese narration, render object-by-object drawing with a
  female hand, create matching 16:9 and 4:3 covers with a 3-second 16:9 intro,
  burn Chinese subtitles, and verify the final video.
  Use for 主题生成手绘视频、一句话生成完整白板动画、口播手绘成片、多段手绘视频拼接、录音配画面、封面字幕成片,
  or requests that should not require coordinating other installed Skills.
---

# Topic to Whiteboard Video

Own the complete production. Do not invoke or require another installed Skill. Use the image-generation tool built into the current Codex environment, the local Voicebox client under `scripts/` when available, the renderer bundled under `scripts/vendor/`, and the finishing utility in this Skill.

Read:

- `references/illustration-spec.md` before generating source images.
- `references/quality-checklist.md` before accepting images or video.

## Modes

Choose automatically:

- **Complete mode (default):** 45–75 seconds, 3–4 narration sections, one illustration and drawing clip per section, supplied or generated narration, Chinese subtitles, matching 16:9 and 4:3 covers, and a 3-second 16:9 cover intro.
- **Quick mode:** one 12-second silent 16:9 scene only when the user explicitly asks for a short, silent, test, or preview clip.

Never ask the user for JSON, coordinates, bounding boxes, or command-line arguments.

## Complete mode

### 1. Prepare

Use:

```text
work/<slug>/       plans, audio, SRT, layouts, silent clips, and review frames
outputs/<slug>/    source images, covers, preview, and final MP4
```

Run:

```bash
python3 "<this-skill>/scripts/doctor.py"
```

Require FFmpeg, FFprobe, Pillow, NumPy, and the bundled renderer. Voicebox with a Chinese cloned profile and a local speech recognizer are optional; `doctor.py` reports both separately.

### 2. Write the narration

Turn the topic into one focused argument, not an expanding list of points. Default structure:

1. a concrete hook that names the viewer's contradiction or pain;
2. two or three causal sections, each adding a distinct mechanism;
3. one actionable resolution that closes the opening tension.

Keep 3–4 total sections. Write for speech, with short sentences and no section headings inside the spoken text. Target 180–260 Chinese characters unless the user asks for another duration.

Present the complete narration for confirmation before generating all scenes. Content confirmation is the only default pause in complete mode.

### 3. Obtain narration audio

After the narration is confirmed and before final scene timing, choose the first available path:

1. Use the user's supplied recording when one exists.
2. Otherwise use this Skill's Voicebox client when `doctor.py` reports both `voicebox_service` and `voicebox_chinese_profile`.
3. If neither path is available, continue with silent scene previews but do not claim that the publishable final video is complete.

For Voicebox narration, save the confirmed spoken text as UTF-8 and run:

```bash
python3 "<this-skill>/scripts/voicebox_tts.py" \
  --text-file work/<slug>/narration.txt \
  --output work/<slug>/narration.wav \
  --model-size 0.6B
```

The client auto-selects the only usable Chinese cloned profile. When multiple profiles exist, list them from `http://127.0.0.1:17493/profiles`, choose the intended human-readable name, and pass `--profile-name`; never hard-code a profile ID. Prefer 0.6B on a 16 GB Apple Silicon Mac. Disclose the selected profile name and model size.

Extract audio from an uploaded screen recording or video with FFmpeg. Transcribe the actual recording when a local recognizer is available. Treat actual audio as timing truth; do not stretch or cut speech merely to match planned clip lengths.

Create an SRT from the actual audio. For synthesized narration, use the confirmed script as the textual truth and the generated WAV as timing truth; use a local recognizer for timings when available. Segment boundaries must follow semantic sentence endings, not equal time divisions. Map the 3–4 confirmed narration sections to those boundaries.

### 4. Plan the visual story

For each narration section, write one internal takeaway and 3–5 ordered visual beats. Each beat must be a distinct object or mini-scene that can be drawn completely before the next.

Across the full video:

- change the central metaphor between sections;
- keep the same warm ivory, black ink, orange accent, and optional soft-blue system;
- avoid repeating the same person-at-desk composition;
- make every scene understandable without on-image prose.

Do not expose the internal layout plan unless the user asks.

### 5. Generate and inspect illustrations

Build each prompt from `references/illustration-spec.md` and call the current image-generation tool directly. Do not call another illustration Skill.

Default source:

- 16:9;
- 3–5 separated semantic groups;
- bold black wobbly lines at their final visible weight;
- sparse local orange and optional blue accents;
- no title, labels, pseudo-text, numbers, watermark, gradients, shadows, or paper texture;
- visually centered foreground with safe margins.

Save accepted images as `outputs/<slug>/<NN>-source.png`. Visually inspect each against the checklist. Retry at most twice when groups overlap, outlines are thin or pale, text appears, fill is dense, or composition is off-center.

### 6. Build layouts and render clips

Use this Skill's bundled CLI:

```bash
python3 "<this-skill>/scripts/whiteboard_cli.py" plan-layout \
  outputs/<slug>/<NN>-source.png \
  -o work/<slug>/<NN>-layout.json \
  --preview work/<slug>/<NN>-layout-preview.png \
  --region "对象一:x0,y0,x1,y1" \
  --region "对象二:x0,y0,x1,y1"
```

Treat layout JSON as internal. Inspect the numbered preview and revise it yourself once when needed.

Render each clip to its actual audio-section duration:

```bash
python3 "<this-skill>/scripts/whiteboard_cli.py" render-layout \
  outputs/<slug>/<NN>-source.png \
  --layout work/<slug>/<NN>-layout.json \
  -o work/<slug>/<NN>-silent.mp4 \
  --duration <section-seconds> \
  --fps 24 \
  --width 1280 \
  --height 720 \
  --tail-color <min(4, section-seconds*0.28)> \
  --line-thickness 5 \
  --stroke-detail rich \
  --hand female \
  --hand-scale 0.8
```

The traced skeleton controls order and hand motion only. Reveal the source illustration's original black pixels so its line width, antialiasing, and contour detail survive. During color fill, show the hand only at actively changing colored pixels.

Concatenate clips in narration order:

```bash
python3 "<this-skill>/scripts/whiteboard_cli.py" compose \
  work/<slug>/01-silent.mp4 \
  work/<slug>/02-silent.mp4 \
  work/<slug>/03-silent.mp4 \
  -o work/<slug>/body-silent.mp4
```

### 7. Create the cover

Use the image-generation tool directly to create two covers that match the video's illustration system. Use the exact confirmed title, high contrast, and one dominant visual metaphor.

Always deliver both in complete mode:

- `outputs/<slug>/cover-16x9.png`: 16:9 cover used inside the video;
- `outputs/<slug>/cover-4x3.png`: matching 4:3 publishing cover.

Create the accepted 16:9 cover first, then generate or recompose the 4:3 variant from the same title, palette, subjects, and metaphor. Design the 4:3 version natively: reflow and resize its elements instead of center-cropping the 16:9 image. Keep the complete title and all important contours inside safe margins.

Verify both files have their declared aspect ratios and identical title text. The in-video 16:9 cover remains static for 3 seconds. Body video and narration both begin after it. The 4:3 cover remains a separate image and is not inserted into the 16:9 video.

### 8. Finish audio, cover, and subtitles

Run:

```bash
python3 "<this-skill>/scripts/finish_video.py" \
  --video work/<slug>/body-silent.mp4 \
  --audio work/<slug>/narration.wav \
  --cover outputs/<slug>/cover-16x9.png \
  --cover-duration 3 \
  --subtitles work/<slug>/subtitles.srt \
  --output outputs/<slug>/final-cover-subtitles.mp4
```

The finishing utility prepends the cover, delays narration by the same amount, shifts subtitle cues by the same amount, and burns Chinese subtitles without relying on FFmpeg's optional `subtitles` or `drawtext` filters.

Also preserve a narration version without burned subtitles when the user requests a separate clean copy.

### 9. Verify and deliver

Use FFprobe to verify resolution, frame rate, duration, and audio. Extract:

- the last cover frame;
- the first body frame;
- one subtitle frame from every narration section;
- one frame before color fill and the final frame of every scene.

Confirm:

- `cover-16x9.png` and `cover-4x3.png` both exist, use the exact confirmed title, and match the same visual system;
- the 4:3 cover is a true reflow rather than a crop, with no truncated title or illustration;
- cover lasts exactly the requested duration;
- narration and first subtitle begin after the cover by the same offset;
- scene changes follow semantic audio boundaries;
- lines appear at final thickness in one pass;
- the female hand follows only active drawing or color pixels;
- composition remains centered;
- no frame is cropped, blank, or unexpectedly bordered.

Deliver the final MP4 first, then both covers and the final preview. Keep layouts, SRT working copies, and diagnostic frames under `work/`.

## Quick mode

Use one illustration and the same illustration/layout/render checks. Default to 12 seconds, 1280×720, 24 fps, no narration, subtitles, title, music, or cover. Deliver a final MP4 and preview.

## Boundaries

- Do not call another installed Skill at runtime.
- Do not ask the user to write JSON.
- Do not copy text or assets from another illustration Skill; use this Skill's own illustration specification.
- Do not claim the whole codebase is solely original: bundled whiteboard renderer files retain their MIT attribution in `THIRD_PARTY_NOTICES`.
- Do not generate all scene images before narration content is confirmed in complete mode.
- Do not force equal clip lengths when actual speech timing differs.
- Do not deliver a silent preview as a finished narrated video.
