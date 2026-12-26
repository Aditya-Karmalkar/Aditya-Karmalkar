# Developer Quest

An original browser mini-game featuring Patch, the 3D robot mascot. Three playable sectors, keyboard and touch controls, collectible data cores, roaming sentries, score and a locally saved best score. No backend, account, or tracking.

## Run locally

From the repository root:

```bash
python -m http.server 8000 --directory docs
```

Open http://localhost:8000 in a browser.

## Publish on GitHub Pages

In repository **Settings → Pages**, choose **Deploy from a branch**, select **main** and **/docs**, then click **Save**.

Once the initial deployment is successful, the game is available at:

https://aditya-karmalkar.github.io/Aditya-Karmalkar/

The game source uses only HTML, CSS, JavaScript and the original Blender-rendered sprites. It does not require a build step.
