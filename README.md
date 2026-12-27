# JX AI Video Studio

A browser-based video creation and editing studio powered by FFmpeg, with optional Blender-rendered 3D title animation.

## Features

- Create MP4 videos from 1–30 uploaded photos.
- Optional uploaded B-roll clips (up to 8).
- 9:16, 16:9 and 1:1 output formats.
- Photo motion, fades/cuts, title/subtitle overlays and visual effects.
- Optional background music and uploaded voice-over.
- Optional text-to-speech narration using gTTS (network access required).
- Optional Creative Commons/public-domain archive footage lookup from Internet Archive.
- Optional extruded 3D title animation rendered with Blender.
- Hindi and English interface content; Hindi 3D title font support when the system font is present.

## Runtime

- Python 3.11, FastAPI and FFmpeg.
- Blender is installed in the Docker image for the optional 3D title renderer.
- Uploads and rendered files are temporary and stored under `/tmp`; download outputs before the service restarts or temporary files are cleaned up.
- This is an editing/rendering tool, not a generative AI system that creates complete scenes from a text prompt.

## Run locally

```bash
pip install -r requirements.txt
uvicorn studio_v2:app --host 0.0.0.0 --port 10000
```

For the complete renderer, install FFmpeg and Blender as provided in the Dockerfile.
