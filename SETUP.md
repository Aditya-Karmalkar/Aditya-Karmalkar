# Maintaining the profile

The README uses local GIFs, so both main animations work without an external image service.

- `assets/identity.gif`: animated identity banner
- `assets/build-loop.gif`: animated build pipeline
- Matching PNG files provide static alternatives.
- `tools/render_assets.py`: source for recreating the two original animations with Python and Pillow.

## Live contribution signal

The `Refresh contribution signal` GitHub Actions workflow runs daily, can be triggered manually in the Actions tab, and also runs on a push changing the workflow or renderer. It uses GitHub's own contribution calendar API with its built-in workflow token. No fabricated counts or fake user commits are generated.

After the first successful run, the renderer inserts the generated image into the README only when that image exists, so there is no broken placeholder. It commits only changes to the generated image and README using the GitHub Actions bot identity.

GitHub Actions must be enabled. The workflow needs its scoped `contents: write` permission, API access, and a branch that accepts the bot's push. If it fails, the original two animations still work. Disable the workflow in the Actions tab to stop scheduled refreshes.

## Reduced motion

If you prefer static graphics, replace the two GIF references in the README with their matching PNG files.

