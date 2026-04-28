# h5-image-viewer

Interactive HTML viewer for HDF5 image datasets. Generates a self-contained HTML file with slider navigation, animation controls, keyboard navigation, and a thumbnail overview grid.

Built for browsing large machine learning datasets (e.g., reinforcement learning rollouts, self-supervised learning training data) without needing Jupyter or any special tools — just a browser.

## Usage

```bash
python h5_image_viewer.py --dataset data.h5 --output viewer.html
```

### Options

| Argument | Default | Description |
|----------|---------|-------------|
| `--dataset` | (required) | Path to HDF5 file |
| `--output` | (required) | Path to output HTML file |
| `--sample` | 100 | Sample every Nth frame |
| `--images-key` | `images` | HDF5 dataset key containing images |
| `--title` | `Dataset Viewer` | HTML page title |
| `--header` | `Dataset` | Header text shown in the viewer |
| `--no-embed` | off | Store images as separate files instead of base64 (recommended for very large datasets) |

### Examples

```bash
# Basic usage — sample every 100th frame
python h5_image_viewer.py --dataset rollout.h5 --output viewer.html --sample 100

# Dense sampling for short datasets
python h5_image_viewer.py --dataset test_500.h5 --output viewer.html --sample 1

# Large dataset — save images as files instead of embedding
python h5_image_viewer.py --dataset big_dataset.h5 --output viewer.html --no-embed

# Custom image key
python h5_image_viewer.py --dataset data.h5 --output viewer.html --images-key observations
```

### Keyboard Controls

| Key | Action |
|-----|--------|
| ← | Previous frame |
| → | Next frame |

## Features

- **Slider navigation** with frame counter and dataset position
- **Play/Stop animation** for browsing sequences
- **Thumbnail overview grid** for quick navigation (click to jump)
- **Joint angle display** if `joint_angles` key is present in the HDF5 file
- **Automatic image normalization** — handles uint8, float32, CHW/HWC layouts
- **Embedded or external images** — base64 for portability, file-based for large datasets
- **No dependencies at runtime** — the generated HTML is fully self-contained

## Requirements

```bash
pip install h5py numpy Pillow
```

## HDF5 Dataset Format

The viewer expects an HDF5 file with at least one dataset containing image data:

```
dataset.h5
├── images          (N, H, W, C) or (N, C, H, W) — uint8 or float32
├── joint_angles    (N, J) — optional, displayed per frame
└── actions         (N, A) — optional
```

## Attribution

This tool was developed with the assistance of [Claude](https://claude.ai) (Anthropic).

## License

MIT