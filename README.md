# news-image-20261204

A one-page newspaper front page, "THE WORLD IN ONE DAY", summing up
4 December 2026 in a single image: nine world stories, a Brent crude
chart, and three photos (oil tanker, Senate hearing, Kyiv rubble).

## Run it

```sh
python3 main.py
```

No network access. `main.py` reads the cropped photos in `assets/`,
draws the page with Pillow, and writes:

- `entry.jpg` — 1024x1024, 317,315 bytes (the submitted image)
- `/output/entry.png` — the same page as PNG

Running it twice produces byte-identical files.
