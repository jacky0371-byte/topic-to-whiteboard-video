# Quality checklist

## Source illustration

All items must pass before layout rendering:

- Aspect ratio and orientation match the requested video.
- Three to five semantic groups are visually separable.
- Reading order matches the planned beats within one second.
- No important contour crosses between two group regions.
- Foreground has safe margins and is visually centered.
- Background is flat white or warm ivory.
- Main outlines are bold black and continuous enough for raster tracing.
- Most objects remain unfilled line art.
- Color is sparse, local, and semantically meaningful.
- No unintended text, pseudo-text, numbers, signatures, or watermarks.
- No gradients, shadows, dense hatching, texture, or large dark fills.

Retry generation rather than repairing a fundamentally unsuitable image.

## Narration

- The selected Voicebox profile has at least one sample and uses Chinese.
- Use Qwen3-TTS 0.6B by default on a 16 GB Apple Silicon Mac.
- The WAV opens, contains speech, and matches the confirmed narration.
- No sentence is truncated, duplicated, or reordered.
- Loudness is consistent and speech has no obvious clipping.
- Use the generated WAV duration, not estimated reading time, for scene timing.

## Cover variants

- Complete mode outputs both `cover-16x9.png` and `cover-4x3.png`.
- Both covers use the exact confirmed title and the same palette, subjects, and central metaphor.
- The files have true 16:9 and 4:3 aspect ratios respectively.
- The 4:3 cover reflows and resizes elements instead of cropping the 16:9 cover.
- Title text and important illustration contours stay inside safe margins in both variants.
- Only the 16:9 cover is inserted into the video for the requested static duration.

## Layout preview

- Every important foreground object belongs to exactly one intended beat.
- No beat loses small but meaningful details.
- Connecting arrows draw with their destination beat.
- Number order matches the planned story.
- Region boxes cover the complete artwork without relying on the user to edit JSON.

## Final video

- MP4 opens and reports the requested resolution, frame rate, and duration.
- Each semantic group finishes before the next begins.
- Lines appear at their final bold weight immediately; no second thickening occurs.
- Before color fill, visible neutral-black lines retain the source illustration's antialiasing and natural width variation; traced skeletons must not become uniform replacement strokes.
- In a numeric comparison that excludes the overlaid hand and codec tolerance, pre-color effective line width should remain within 5% of the transformed source.
- Ink stays black and does not become pale gray during color fill.
- The complete composition is visually centered.
- Color appears only in intended accent regions.
- During color fill, the hand's pen tip stays on actively changing colored pixels.
- The hand disappears between colored regions instead of scanning blank canvas.
- Final frame retains the same line width as the pre-color frame.
- No source edge is cropped and no unexpected border appears.

## Retry limits

- Source-image retries: at most two.
- Layout revisions: one automatic revision before asking for help.
- Render retries: continue when the cause is deterministic and in scope; do not hide a failed verification.
