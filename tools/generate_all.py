"""Regenerate every TagPlus texture.   Usage:  python3 -I tools/generate_all.py

Needs Python 3 with numpy, scipy and Pillow.  Output goes to
src/main/resources/assets/tagplus/textures plus the mod icon, and each PNG gets a
.png.mcmeta requesting linear (blur) filtering and edge clamping.
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np
from PIL import Image

import gen_cracks
import gen_hud_fx
import gen_pets

ASSETS = os.path.join(HERE, '..', 'src', 'main', 'resources', 'assets', 'tagplus')
TEX = os.path.join(ASSETS, 'textures')


def make_icon():
    frame = Image.open(os.path.join(TEX, 'hud', 'nametag_frame.png')).convert('RGBA')
    heart = Image.open(os.path.join(TEX, 'hud', 'heart.png')).convert('RGBA').resize((84, 84), Image.LANCZOS)
    icon = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
    icon.alpha_composite(frame)
    icon.alpha_composite(heart, (22, 24))
    icon.save(os.path.join(ASSETS, 'icon.png'), optimize=True)


def write_mcmeta():
    meta = json.dumps({'texture': {'blur': True, 'clamp': True}})
    n = 0
    for p in glob.glob(os.path.join(TEX, '**', '*.png'), recursive=True):
        with open(p + '.mcmeta', 'w') as fh:
            fh.write(meta)
        n += 1
    return n


def main():
    gen_hud_fx.generate(TEX)
    print('hud + fx done')
    gen_pets.generate(TEX)
    print('pets done')
    gen_cracks.generate(TEX)
    print('armor cracks done')
    make_icon()
    print('mcmeta files:', write_mcmeta())


if __name__ == '__main__':
    main()
