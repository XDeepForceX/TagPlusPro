"""Developer preview: flat front/side views of every pet built from pets.json + the PNGs.

Not part of the mod. It exists to verify that the UV nets in pets.json put each texture
region on the correct model face (eyes on the front of the head, etc.).
Usage: python3 -I preview.py <textures_dir> <out.png>
"""
import json
import os
import sys
from PIL import Image


def view(tex, pet, scale, axis):
    S = pet['_S']
    boxes = pet['boxes']
    # axis 'front': depth=z, paste front faces ordered back->front; 'side': depth=x, paste sideA/B
    items = []
    for b in boxes:
        w, h, d = b['size']
        u, v = b['uv']
        px, py, pz = b['pos']
        if axis == 'front':
            region = (u + d, v + d, u + d + w, v + d + h)
            items.append((-pz, px, py, w, h, region))
        else:
            region = (u, v + d, u + d, v + d + h)
            items.append((-px, pz, py, d, h, region))
    items.sort(key=lambda t: -t[0])
    W, H = 22 * 2 * scale, 14 * 2 * scale
    canvas = Image.new('RGBA', (W, H), (88, 94, 104, 255))
    for _, x, y, w, h, region in items:
        im = tex.crop(region).resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.NEAREST)
        cx = W // 2 + int(x * scale)
        cy = H - 6 * scale - int((y + h) * scale)
        canvas.alpha_composite(im, (cx, cy))
    return canvas


def main(tdir, out):
    data = json.load(open(os.path.join(tdir, 'pets', 'pets.json')))
    order = data['order']
    scale = 6
    cols = 4
    rows = (len(order) + cols - 1) // cols
    tile_w, tile_h = 22 * 2 * scale, 14 * 2 * scale
    sheet = Image.new('RGBA', (cols * tile_w * 2, rows * tile_h), (0, 0, 0, 255))
    for i, pid in enumerate(order):
        pet = data['pets'][pid]
        pet['_S'] = data['scale']
        tex = Image.open(os.path.join(tdir, 'pets', pid + '.png')).convert('RGBA')
        f = view(tex, pet, scale, 'front')
        s = view(tex, pet, scale, 'side')
        x, y = (i % cols) * tile_w * 2, (i // cols) * tile_h
        sheet.paste(f, (x, y))
        sheet.paste(s, (x + tile_w, y))
    sheet.save(out)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
