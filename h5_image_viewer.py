#!/usr/bin/env python3
"""
h5-image-viewer: Interactive HTML viewer for HDF5 image datasets.

This tool was developed with the assistance of Claude (Anthropic).

Author: Christian Holz (https://github.com/christianholzDE)
License: MIT
"""

import os, sys, base64, io, argparse, json
import numpy as np
import h5py
from PIL import Image

parser = argparse.ArgumentParser(description="Browse HDF5 dataset as HTML with slider.")
parser.add_argument("--dataset", default=os.path.expanduser("~/mimo-v2/datasets/mirror_cltt_200k.h5"),
                    help="Path to HDF5 dataset file")
parser.add_argument("--output", default=os.path.expanduser("~/mimo-v2/datasets/dataset_viewer.html"),
                    help="Path to output HTML file")
parser.add_argument("--sample", type=int, default=100,
                    help="Sample every Nth frame (default: 100)")
parser.add_argument("--images-key", default="images",
                    help="HDF5 key containing image frames (default: 'images')")
parser.add_argument("--title", default="MIMo Mirror Dataset Viewer",
                    help="HTML page title (default: 'MIMo Mirror Dataset Viewer')")
parser.add_argument("--header", default="MIMo mirror dataset",
                    help="HTML page header (default: 'MIMo mirror dataset')")
args = parser.parse_args()

dataset = args.dataset
output = args.output
SAMPLE_EVERY = args.sample
images_key = args.images_key
title = args.title
header = args.header

# Validate dataset file
if not os.path.exists(dataset):
    print(f"Error: Dataset file not found: {dataset}")
    sys.exit(1)

try:
    with h5py.File(dataset, 'r') as f:
        if images_key not in f:
            print(f"Error: Invalid HDF5 file. Missing '{images_key}' dataset.")
            sys.exit(1)
except Exception as e:
    print(f"Error: Failed to open HDF5 file: {e}")
    sys.exit(1)

# Check if output file exists
if os.path.exists(output):
    response = input(f"Warning: Output file already exists: {output}\nOverwrite? (y/n): ").strip().lower()
    if response != 'y':
        print("Cancelled.")
        sys.exit(0)

# Check if output will have many images
with h5py.File(dataset, 'r') as f:
    n_total = f[images_key].shape[0]
    n_samples = len(range(0, n_total, SAMPLE_EVERY))
    if n_samples > 2000:
        response = input(f"Warning: Output will contain {n_samples} images, resulting in a large HTML file.\nContinue? (y/n): ").strip().lower()
        if response != 'y':
            print("Cancelled.")
            sys.exit(0)

with h5py.File(dataset, 'r') as f:
    imgs = f[images_key]
    n_total = imgs.shape[0]
    indices = list(range(0, n_total, SAMPLE_EVERY))
    n_samples = len(indices)
    joint_data = None

    if 'joint_angles' in f:
        joints = f['joint_angles']
        joint_data = [joints[idx].tolist() for idx in indices]

    print(f"Dataset: {n_total} frames, sampling every {SAMPLE_EVERY} = {n_samples} frames")
    print(f"Image shape: {imgs.shape[1:]}")
    if joint_data is not None:
        print(f"Joint angles: {len(joint_data[0])} dimensions")

    # Encode images as base64
    b64_imgs = []
    for i, idx in enumerate(indices):
        img = Image.fromarray(imgs[idx])
        # Scale up for visibility (64x64 is tiny)
        img = img.resize((256, 256), Image.NEAREST)
        buf = io.BytesIO()
        img.save(buf, format='PNG')
        b64_imgs.append(base64.b64encode(buf.getvalue()).decode())
        if (i + 1) % 500 == 0:
            print(f"  Encoded {i+1}/{n_samples}")

if joint_data is not None:
    joint_section_html = "  <span id=\"joints\"></span>"
    joints_js = f"const joints = {json.dumps(joint_data)};"
    joint_show_js = "  document.getElementById('joints').textContent = 'Joints: ' + joints[i].map(v => v.toFixed(2)).join(', ');"
else:
    joint_section_html = ""
    joints_js = ""
    joint_show_js = ""

html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8">
<title>{title}</title>
<style>
body {{ font-family: system-ui; background: #1a1a1a; color: #ccc; margin: 20px; }}
.viewer {{ max-width: 600px; margin: 0 auto; }}
img {{ image-rendering: pixelated; width: 384px; height: 384px; display: block;
       margin: 10px auto; border: 1px solid #333; }}
input[type=range] {{ width: 100%; }}
.info {{ font-size: 13px; margin: 8px 0; font-family: monospace; }}
.grid {{ display: flex; flex-wrap: wrap; gap: 2px; margin-top: 20px; }}
.grid img {{ width: 64px; height: 64px; cursor: pointer; border: 1px solid transparent; }}
.grid img:hover {{ border-color: #4af; }}
h2 {{ color: #eee; font-weight: 400; }}
</style></head>
<body>
<div class="viewer">
<h2>{header} — {n_total:,} frames ({n_samples} sampled)</h2>
<img id="main">
<input type="range" id="slider" min="0" max="{n_samples-1}" value="0"
       oninput="show(this.value)">
<div class="info">
  <span id="lbl">Frame 0 / {n_total}</span>
{joint_section_html}
</div>
<div>
  <button onclick="play()">▶ Play</button>
  <button onclick="stop()">⏹ Stop</button>
  <span style="margin-left:10px;font-size:12px">Speed:
    <input type="range" id="speed" min="10" max="200" value="80" style="width:100px">
  </span>
</div>
<h2 style="margin-top:30px;font-size:14px">Overview (click to jump)</h2>
<div class="grid" id="grid"></div>
</div>
<script>
const imgs = {str([f'data:image/png;base64,{b}' for b in b64_imgs])};
{joints_js}
const indices = {str(indices)};
const N = imgs.length;
let timer = null;

function show(i) {{
  i = parseInt(i);
  document.getElementById('main').src = imgs[i];
  document.getElementById('slider').value = i;
  document.getElementById('lbl').textContent =
    'Frame ' + indices[i].toLocaleString() + ' / {n_total:,} (sample ' + i + '/' + N + ')';
{joint_show_js}
}}

function play() {{
  stop();
  let i = parseInt(document.getElementById('slider').value);
  timer = setInterval(() => {{
    i = (i + 1) % N;
    show(i);
  }}, 210 - parseInt(document.getElementById('speed').value));
}}

function stop() {{ if(timer) clearInterval(timer); timer=null; }}

// Build overview grid (every 10th sample = ~200 thumbnails)
const grid = document.getElementById('grid');
for(let i = 0; i < N; i += 10) {{
  const img = document.createElement('img');
  img.src = imgs[i];
  img.style.width = '48px';
  img.style.height = '48px';
  img.onclick = () => show(i);
  grid.appendChild(img);
}}

show(0);
</script></body></html>"""

with open(output, 'w') as f:
    f.write(html)

size_mb = os.path.getsize(output) / (1024**2)
print(f"\nSaved: {output} ({size_mb:.0f} MB)")
print(f"Open in browser or VS Code: {output}")
