# Talking Animals • Shot plan

Read [SHOTS.md](SHOTS.md) for cinema mode. Use `examples/fox.json` as a timed sample. Write UTF-8 JSON. This minimal untimed plan illustrates the fields. Replace the short text with a complete script in short beats.

```json
{
  "animal": "cat",
  "style": "cinema",
  "length": "20-30s",
  "scene": "garden",
  "scarf": "#6B46DE",
  "badge": false,
  "highlight": "#ffe171",
  "palette": {"coat": "#ed9343", "bib": "#fff1c9"},
  "beats": [
    {"text": "I planted one seed.", "pose": "talk"},
    {"text": "Who ordered a forest?", "pose": "shock", "zoom": 1.12}
  ]
}
```

- Required fields are `animal`, `length`, `scene` and `beats`. Optional style fields use six-digit hex colors. Set `badge` to true for the security pin.
- Animals include `fox`, `rabbit`, `cat`, `bear`, `panda`, `dog`, `hamster` and `mouse`. Scenes are `night`, `garden` and `studio`. A beat can override `scene`.
- Select `20-30s`, `30-40s`, `40-60s` or `Just over 1 min` (61–75 seconds). Recording duration determines export duration.
- Each beat has `text`, optional `pose` (talk, point, shrug, shock, squint, wave, radio), optional `zoom` (0.8–1.4, default 1). Keep lines short, ideally 3–6 words, max 65 characters. Check ears at larger zooms. Use smaller zooms for waving. This font primarily covers Latin text.
- Timing is optional. To set it, include `"at": 0` in the first beat, then a strictly increasing start time in seconds in every following beat. Last beat ends with the audio. Otherwise the renderer estimates starts using word counts and pauses. This is energy-based mouth animation, not phoneme recognition. Review a draft and correct any drift.
- To add a species locally, extend `CAST` in `stage.py`. Each tuple sets coat, bib, markings, ear interior, ear shape (tip, long, big, round or drop) and face detail (mask, teeth, stripes, bear, patch or spot). For distinct anatomy add parts to `character` using `p(head, (x,y,z), (rx,ry,rz), "#hexcolor")` and test with `--still`. A palette change alone will not create a new silhouette.
