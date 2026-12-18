# ShortsSeeker

Local vertical Shorts pipeline in pure Python: script text in, scene plan +
English SRT captions out, then a 1080x1920 MP4 render with FFmpeg and a QC
check. No cloud GPU, no API keys, no accounts - everything runs on your own
machine. Bring your own voiceover audio file (any language) and still images.

Inspired by digitalsamba/agent-video-toolkit (3,066 stars, MIT) - an agent
video pipeline using cloud models. ShortsSeeker is original code and takes
the fully-local slice: planning, captions, slideshow render and QC.

## Quick start

Step 1 - clone and enter:
```bash
git clone https://github.com/CyberBoy50/ShortsSeeker.git
cd ShortsSeeker
```
Expected: a `ShortsSeeker` folder with `shortsseeker/`, `examples/`, `tests/`.

Step 2 - make the plan and captions from the example script:
```bash
python3 -m shortsseeker plan examples/script.txt --out plan.json --srt captions.srt
```
Expected: `3 scenes, ...s total -> plan.json, captions.srt`

Step 3 - QC the plan:
```bash
python3 -m shortsseeker qc plan.json
```
Expected: `QC OK`

Step 4 - render (needs FFmpeg; one image per scene, voiceover optional):
```bash
python3 -m shortsseeker render plan.json --images scene1.jpg scene2.jpg scene3.jpg --audio voice.mp3 --srt captions.srt --out short.mp4
```
Expected: FFmpeg renders a 1080x1920 `short.mp4` with burned captions.

Step 5 - QC the rendered file:
```bash
python3 -m shortsseeker qc short.mp4
```
Expected: ffprobe JSON showing h264 video 1080x1920 and duration.

## Script format

Blank line between scenes. First line of each block is the on-screen
caption, the rest is the voiceover line used for timing:

```
Caption shown on screen
Voiceover words spoken during this scene.

Next caption
Next voiceover line.
```

## Commands

- `plan` - script -> `plan.json` (scene timings) + `captions.srt`
- `render` - plan + images (+ optional audio) -> vertical MP4 via FFmpeg
- `qc` - check a plan (length, caption size) or probe a rendered MP4

## Tests

```bash
python3 -m unittest discover -s tests -v
```
Expected: all tests pass.

## License

MIT - see LICENSE. Upstream inspiration credited above; no upstream code copied.
