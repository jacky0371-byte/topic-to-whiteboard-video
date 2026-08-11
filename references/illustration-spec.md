# Animation-ready illustration specification

Use this reference for the visual-story plan, image prompt, and source-image retries.

## Composition

- Default aspect ratio: 16:9 landscape.
- Create three to five separated semantic groups in one composition.
- Arrange groups left-to-right, then top-to-bottom when a second row is necessary.
- Keep at least one object-width of whitespace between groups.
- Keep a safe outer margin of about 5%.
- Make the complete foreground occupy roughly 65–82% of the canvas and remain visually centered.
- Use simple black arrows only when they clarify reading order.
- Give every group a complete local silhouette; do not let one character or object bridge two regions.

Each group may contain one main subject and up to three supporting objects. Prefer concrete nouns from the topic over generic icons.

## Drawing style

- Warm ivory or nearly white, flat background.
- Bold black hand-drawn ink, visually equivalent to about 5px at 1280×720.
- Wobbly, slightly imperfect lines with simple open contours.
- Simple anonymous round-headed figures unless an IP is explicitly requested.
- No photorealism, 3D, smooth vector art, shadows, gradients, paper noise, or detailed textures.
- Avoid hatching and large solid black areas because raster skeleton tracing turns them into noisy strokes.

## Color

- Keep at least 88% of the visible artwork as black line art.
- Use warm orange for small semantic accents.
- Soft blue is optional for one secondary concept.
- Use local color on at most four objects; color no more than about 30% of any object.
- Do not fill whole characters, screens, backgrounds, or large containers unless the user explicitly requests a full-color IP.

## Text

Default to:

```text
no title, no labels, no letters, no words, no numbers, no captions, no watermark
```

Text generated inside a raster illustration becomes hundreds of low-value drawing strokes. Add short text later through the renderer only when the user requests it.

## Prompt skeleton

Adapt the bracketed content:

```text
Create a horizontal 16:9 hand-drawn whiteboard-ready illustration about [TOPIC].
Reader takeaway: [ONE SENTENCE].

Show exactly [N] visually separated mini-scenes in this story order:
1. [BEAT ONE]
2. [BEAT TWO]
3. [BEAT THREE]
[4–5 when needed]

Each mini-scene is a coherent isolated object group with generous whitespace around it.
Arrange the reading order left-to-right, then top-to-bottom if needed.
Use simple black arrows only where needed to connect the story.

Style: bold pure-black wobbly hand-drawn ink, about 5px visual line weight at 1280x720;
simple anonymous round-headed people; concrete recognizable objects;
warm flat ivory background; sparse warm-orange accent marks and optional soft blue on one secondary idea;
mostly unfilled black line art; no overlap between mini-scenes; safe outer margins; visually centered composition.

No title, no labels, no letters, no words, no numbers, no captions, no watermark.
No photorealism, no 3D, no smooth vector art, no gradients, no shadows, no paper texture,
no dense hatching, no large solid fills, no PPT infographic, no decorative background.
```

## Explicit IP variant

When the user explicitly requests Gimi or a custom IP:

- attach the required character reference images;
- preserve all identity anchors and colors;
- use the full-color character in one group only;
- keep all other groups mostly black line art;
- keep the character entirely inside its group boundary;
- reduce supporting detail to compensate for the character's additional stroke density.
