# Profile visual system

The profile uses an editorial, paper-and-ink design with custom artwork. The existing original Blender mascot, Patch, was color-graded to a muted ceramic-and-brass finish; the previous world graphics remain available in the repository but are no longer displayed.

| Color | Hex | Role |
|---|---|---|
| Ivory | #F2EFE6 | Main background |
| Forest | #25382F | Dark surfaces |
| Ink | #202C27 | Primary text |
| Sand | #E4DFD1 | Secondary surfaces |
| Rust | #B54F34 | Focus and motion accents |
| Moss | #829B7D | Secondary graphics |

The README uses GitHub-native Markdown for meaningful content and self-hosted GIFs for animation. Artwork source: `tools/render_studio.py` (requires Pillow, NumPy, the listed font families, and the original Blender frame renders). PNG stills are retained for static use. The game reuses the same character and color palette. The contribution workflow still reads actual GitHub contribution data.

To regenerate the game and portfolio artwork, render the original character using `tools/render_mascot.py`, then run `python tools/render_studio.py /tmp/ak_robot_frames`.
