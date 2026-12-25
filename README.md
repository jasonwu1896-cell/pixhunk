# PixHunk

**Find the changed price hiding in a noisy screenshot diff.** Compare two PNGs, then add a second capture of the unchanged baseline. Orange marks changed pixels that varied on that repeat too.

[简体中文](README.zh-CN.md) · [![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

![Example checkout with two edit regions, a clock that also changed on repeat and a magnified price comparison](docs/demo.png)

## Run offline

Open **index.html** in a recent desktop Chromium browser. The whole app is in that file. No server, install, account or API key.

1. In the example, select **#2** to see $18 turn into $48. The button also changed color. The orange clock changed on both runs.
2. For your own comparison, choose a baseline and an edited screenshot. Use equal dimensions, viewport, zoom, browser and fonts.
3. Optionally capture the **original build again** and load it as the repeat. With two files every difference is simply marked changed. Use **Clear files** before switching pairs to avoid retaining an old repeat.
4. Click a region for raw crops or turn off the overlay to inspect the edited screenshot. Increase the threshold to ignore small channel shifts. Copy Markdown for a bug report or save the current map as PNG.

## A reproducible check

Capture the same screen twice without editing it. Choose capture one as baseline and capture two as **both** other files. Every changed pixel should be orange, with zero edit-only pixels. Now use the first file in all three slots. Total changes should be zero.

For a UI review, paste the Markdown table into an issue with a note like “Check region #2 against the cart subtotal.” The table includes pixel counts, coordinates and dimensions. It omits filenames and images. If clipboard access is unavailable, copy from the text box. **The PNG includes the screenshot** even when markers cover part of it. Check for sensitive content before sharing. The app makes no network requests and uses no persistent storage.

## How to read the result

For each pixel, the largest absolute difference across browser-decoded RGBA channels must exceed the slider value (0–255). We compare the baseline with each other image independently. Only changes in the edited image count. A change at the same position in the repeat is overlap, even if its color or direction differs. Neither class proves cause or importance. A single repeat can miss variability, and a real defect may overlap it.

Within each class, occupied 16 × 16 tiles touching at edges or corners form a region. Boxes use tight pixel bounds, origin at top left, zero-based. Nearby changes can merge. All pixels count and are tinted with markers on, but only the largest 100 regions get labels, crops and report rows. Labels can overlap. Rendering, transparency and color management can affect results. There is no alignment, antialias filter or Playwright pass/fail emulation.

Use static PNGs up to 8 million pixels, 16,000 pixels per side and 32 MiB each. Large comparisons run on the main thread and may pause the page.

## Development

The initial version was built with AI-assisted coding and reviewed against the included browser tests.

Edit index.html directly. Optional browser checks require Python 3.10+ and Playwright.

```sh
python -m pip install playwright
python -m playwright install chromium
python tests/smoke.py
```

Set CHROMIUM to a local executable to override Playwright's browser. For bug reports, please include browser version, image dimensions, threshold and a synthetic reproduction. Avoid private screenshots.
