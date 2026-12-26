# Aditya's Developer World

Patch is an original 3D character modeled and animated in Blender. The GIFs in `assets/world` use these rendered frames and original, composited scene artwork. They work in GitHub Markdown without JavaScript or external image services. Matching PNGs provide static alternatives.

## Source and rendering

```bash
blender -b -t 6 -P tools/render_mascot.py -- /tmp/ak_robot_frames
python tools/render_world.py /tmp/ak_robot_frames
```

The second script needs Pillow. It produces the five animated GIFs, their PNGs, and the portrait and sprite sheet used by the game.

## Game

The browser game is in `docs/`. For GitHub Pages setup, see [the game guide](docs/README.md). For local testing, run `python -m http.server 8000 --directory docs` and visit http://localhost:8000.

The existing real contribution visualization and its workflow are independent of Developer World and remain in the repository.
