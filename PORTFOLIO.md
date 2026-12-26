# Portfolio-branded GitHub profile

The profile is adapted from [Aditya's public portfolio](https://adityakarmalkar.netlify.app/), using the actual portfolio character poses, project artwork, General Sans and Quicksand fonts, and the charcoal / acid-lime brand palette.

| Token | Color |
|---|---|
| Background | #10110F |
| Deep | #0A0B09 |
| Foreground | #F2F0E8 |
| Surface | #1A1B18 |
| Muted | #A3A59D |
| Accent | #C7FF3E |

All README graphics are locally hosted, with still-image fallbacks for reduced motion. The original portfolio artwork was composited into GitHub-compatible GIFs; the robot companion is isolated from the hero artwork and reused in the game sprite sheet. The five project thumbnails in the website source remain unmodified; the README composite uses the CrashedQA, Becomes and CodeNest images.

To re-render, use the portfolio's source directory (containing its `assets/` and `fonts/` folders):

```bash
python tools/render_portfolio.py /path/to/portfolio/src
```

Requires Pillow, NumPy and SciPy. The prior studio and world artwork remain in the repository history and existing paths; only the active README uses this design. The live contribution calendar is still based on the real GitHub API.
