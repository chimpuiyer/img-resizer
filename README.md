# img-resizer

Bulk resize, convert, and compress images from the command line.
Powered by [Pillow](https://pillow.readthedocs.io/).

## Features

- Fit within a bounding box (`--max-side`) or scale by factor (`--scale`)
- Convert between JPG/PNG/WebP
- Quality-tunable compression with size-diff report per file
- Transparency is flattened correctly when converting RGBA → JPEG

## Install

```bash
pip install pillow
```

## Usage

```bash
# fit everything in ~/photos within 1600px, save alongside originals
python img_resizer.py ~/photos --max-side 1600

# shrink to 50% and convert to webp into ./out
python img_resizer.py *.png --scale 0.5 -f webp -o out

# recompress only (no resize), quality 75
python img_resizer.py big.jpg -q 75 --suffix _small
```

## Sample output

```
DSC_0001.jpg: 6000x4000 -> 2400x1600, 8412 KB -> 1103 KB (DSC_0001_resized.jpg)
total: 8,412 KB -> 1,103 KB (-87%)
```

## Requirements

Python 3.10+, Pillow.

## License

MIT
