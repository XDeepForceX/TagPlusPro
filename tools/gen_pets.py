"""13 shoulder pets: box models, UV packing, procedural 128x128 textures and pets.json.

Coordinates in PETS are in 'S=1' units (1/16 block, y up, front = -z, origin at the feet).
Everything is multiplied by SCALE (2) when emitted so 1 model unit = 2 texels; the Java side
renders the models at 1/SCALE size.  Because the Java ModelPart tree is built from the emitted
pets.json, textures and UVs can never drift apart.
"""
import json
import os
import numpy as np
from tp_common import *

SCALE = 2
TEX = 128
GUTTER = 2


def B(name, group, pos, size, mat, **params):
    return dict(name=name, group=group, pos=pos, size=size, mat=mat, params=params)


def eye(box, face, cx, cy, rx, ry, iris=None, pupil='round', sclera=None, lid=0.5, glow=False):
    return dict(box=box, face=face, type='eye', cx=cx, cy=cy, rx=rx, ry=ry, iris=iris, pupil=pupil,
                sclera=sclera, lid=lid, glow=glow)


def patch(box, face, cx, cy, rx, ry, color, strength=0.9, feather=0.45, gloss=0.0):
    return dict(box=box, face=face, type='patch', cx=cx, cy=cy, rx=rx, ry=ry, color=color,
                strength=strength, feather=feather, gloss=gloss)


def rect(box, face, x0, y0, x1, y1, color, strength=0.95):
    return dict(box=box, face=face, type='rect', x0=x0, y0=y0, x1=x1, y1=y1, color=color, strength=strength)


def line(box, face, x0, y0, x1, y1, color, width=0.9, strength=0.9):
    return dict(box=box, face=face, type='line', x0=x0, y0=y0, x1=x1, y1=y1, color=color, width=width,
                strength=strength)


FUR_SILVER = ('#34363c', '#6f727b', '#bfc2ca')
FUR_GOLD = ('#6b4219', '#c08a45', '#ecc880')
FUR_FOX = ('#8f3b0e', '#dd7420', '#f6a850')
FUR_BAT = ('#120f15', '#2a2530', '#524a5c')
FEATH = ('#2e1f12', '#74502f', '#c8a070')
SCALES = ('#0b4d3d', '#16906e', '#6fe0b0')
STONE = ('#4c5256', '#8c9496', '#cdd3d1')

PETS = {}

# ---- 1 CAT
PETS['cat'] = dict(
    groups={'body': (0, 3, 0), 'head': (0, 6, -2), 'tail': (0, 5, 4), 'legs': (0, 3, 0)},
    boxes=[
        B('body', 'body', (-2, 3, -2), (4, 3, 6), 'fur', cols=FUR_SILVER, stripe='#1b1c20', belly='#d9dbe0'),
        B('head', 'head', (-2.5, 4.5, -6), (5, 4, 4), 'fur', cols=FUR_SILVER, stripe='#1b1c20', stripe_freq=1.4, stripe_str=0.35),
        B('ear_l', 'head', (-2.5, 8.5, -4.5), (1.5, 1.5, 1), 'fur', cols=FUR_SILVER),
        B('ear_r', 'head', (1, 8.5, -4.5), (1.5, 1.5, 1), 'fur', cols=FUR_SILVER),
        B('snout', 'head', (-1, 4.7, -7), (2, 1.5, 1), 'fur', cols=('#a9acb4', '#d6d8de', '#f4f5f7')),
        B('tail', 'tail', (-0.5, 4, 4), (1, 1, 5), 'fur', cols=FUR_SILVER, stripe='#1b1c20', stripe_freq=3.5, stripe_str=0.7),
        B('tail_tip', 'tail', (-0.5, 4, 9), (1, 1, 1.5), 'fur', cols=('#16171a', '#2c2d33', '#474850')),
        B('leg_fl', 'legs', (-2, 0, -2), (1.5, 3, 1.5), 'fur', cols=('#8e9199', '#c9ccd3', '#f3f4f6')),
        B('leg_fr', 'legs', (0.5, 0, -2), (1.5, 3, 1.5), 'fur', cols=('#8e9199', '#c9ccd3', '#f3f4f6')),
        B('leg_bl', 'legs', (-2, 0, 2.5), (1.5, 3, 1.5), 'fur', cols=('#8e9199', '#c9ccd3', '#f3f4f6')),
        B('leg_br', 'legs', (0.5, 0, 2.5), (1.5, 3, 1.5), 'fur', cols=('#8e9199', '#c9ccd3', '#f3f4f6')),
    ],
    features=[
        eye('head', 'front', 2.7, 3.4, 1.7, 1.5, '#7fd05a', 'slit'), eye('head', 'front', 7.3, 3.4, 1.7, 1.5, '#7fd05a', 'slit'),
        patch('head', 'front', 5, 5.3, 1.1, 0.8, '#e9a3a8', 0.9, 0.5, 0.5),
        patch('ear_l', 'front', 1.5, 1.8, 1.0, 1.0, '#e8a0a8', 0.75), patch('ear_r', 'front', 1.5, 1.8, 1.0, 1.0, '#e8a0a8', 0.75),
        patch('snout', 'front', 2, 0.9, 1.0, 0.7, '#df8e98', 0.95, 0.5, 0.6),
        line('snout', 'front', 2, 1.5, 2, 2.6, '#3a2a2e', 0.5, 0.7),
    ])

# ---- 2 DOG
PETS['dog'] = dict(
    groups={'body': (0, 3, 0), 'head': (0, 6.5, -2), 'tail': (0, 6, 4), 'legs': (0, 3, 0)},
    boxes=[
        B('body', 'body', (-2, 3, -2), (4, 3.5, 6), 'fur', cols=FUR_GOLD, belly='#f0d8a0'),
        B('head', 'head', (-2, 5, -6), (4, 4, 4), 'fur', cols=FUR_GOLD),
        B('snout', 'head', (-1.5, 5, -8), (3, 2, 2), 'fur', cols=('#a87838', '#dba95a', '#f6dba0')),
        B('nose', 'head', (-1, 6.3, -8.5), (2, 1, 0.5), 'flat', color='#17110f', noise=0.1),
        B('ear_l', 'head', (-3, 5.5, -4.5), (1, 3, 2), 'fur', cols=('#3d2210', '#6e4220', '#95602f')),
        B('ear_r', 'head', (2, 5.5, -4.5), (1, 3, 2), 'fur', cols=('#3d2210', '#6e4220', '#95602f')),
        B('tail', 'tail', (-0.5, 5, 4), (1, 1, 4), 'fur', cols=FUR_GOLD),
        B('leg_fl', 'legs', (-2, 0, -2), (1.5, 3, 1.5), 'fur', cols=FUR_GOLD),
        B('leg_fr', 'legs', (0.5, 0, -2), (1.5, 3, 1.5), 'fur', cols=FUR_GOLD),
        B('leg_bl', 'legs', (-2, 0, 2), (1.5, 3, 1.5), 'fur', cols=FUR_GOLD),
        B('leg_br', 'legs', (0.5, 0, 2), (1.5, 3, 1.5), 'fur', cols=FUR_GOLD),
    ],
    features=[
        eye('head', 'front', 2.3, 3.2, 1.4, 1.4, '#6b3a14', 'round'), eye('head', 'front', 5.7, 3.2, 1.4, 1.4, '#6b3a14', 'round'),
        patch('head', 'front', 2.3, 1.9, 1.4, 0.45, '#5a3516', 0.5), patch('head', 'front', 5.7, 1.9, 1.4, 0.45, '#5a3516', 0.5),
        patch('nose', 'front', 2, 1, 1.7, 0.8, '#050404', 1.0, 0.4, 0.8),
        line('snout', 'front', 3, 3.0, 3, 3.7, '#3b2a1c', 0.5, 0.6),
        line('snout', 'front', 1.0, 3.7, 5.0, 3.7, '#3b2a1c', 0.5, 0.45),
    ])

# ---- 3 GHOST
PETS['ghost'] = dict(
    groups={'body': (0, 1.5, 0), 'arm_l': (-3, 6, 0), 'arm_r': (3, 6, 0), 'wisps': (0, 1.5, 0)},
    boxes=[
        B('body', 'body', (-3, 1.5, -2), (6, 7, 4), 'ecto', cols=('#5f7f9c', '#b0cde6', '#f2fbff'), a_top=0.82, a_bot=0.38),
        B('arm_l', 'arm_l', (-5, 4, -1), (2, 1.5, 1.5), 'ecto', cols=('#5f7f9c', '#b0cde6', '#f2fbff'), a_top=0.7, a_bot=0.4),
        B('arm_r', 'arm_r', (3, 4, -1), (2, 1.5, 1.5), 'ecto', cols=('#5f7f9c', '#b0cde6', '#f2fbff'), a_top=0.7, a_bot=0.4),
        B('wisp_a', 'wisps', (-3, 0, -1.5), (2, 1.5, 3), 'ecto', cols=('#5f7f9c', '#b0cde6', '#f2fbff'), a_top=0.5, a_bot=0.2),
        B('wisp_b', 'wisps', (-1, 0.5, -1.5), (2, 1, 3), 'ecto', cols=('#5f7f9c', '#b0cde6', '#f2fbff'), a_top=0.45, a_bot=0.15),
        B('wisp_c', 'wisps', (1, 0, -1.5), (2, 1.5, 3), 'ecto', cols=('#5f7f9c', '#b0cde6', '#f2fbff'), a_top=0.5, a_bot=0.2),
    ],
    features=[
        eye('body', 'front', 4.2, 4.6, 1.6, 2.1, '#2b6fff', 'none', sclera='#04060d', lid=0.2, glow=True),
        eye('body', 'front', 7.8, 4.6, 1.6, 2.1, '#2b6fff', 'none', sclera='#04060d', lid=0.2, glow=True),
        patch('body', 'front', 6, 9.2, 1.3, 1.9, '#04060d', 0.9, 0.6),
    ])

# ---- 4 MINI DRAGON
PETS['mini_dragon'] = dict(
    groups={'body': (0, 3, 0), 'head': (0, 6.5, -2), 'wing_l': (-2, 6, 0), 'wing_r': (2, 6, 0), 'tail': (0, 4.5, 4), 'legs': (0, 3, 0)},
    boxes=[
        B('body', 'body', (-2, 3, -2), (4, 3.5, 6), 'scale', cols=SCALES, cell=5),
        B('spike_a', 'body', (-0.5, 6.5, -1), (1, 1, 1), 'scale', cols=('#2a1a10', '#6a4a2a', '#c8a070'), cell=3),
        B('spike_b', 'body', (-0.5, 6.5, 1), (1, 1, 1), 'scale', cols=('#2a1a10', '#6a4a2a', '#c8a070'), cell=3),
        B('spike_c', 'body', (-0.5, 6.5, 3), (1, 1, 1), 'scale', cols=('#2a1a10', '#6a4a2a', '#c8a070'), cell=3),
        B('head', 'head', (-2, 5, -6), (4, 3.5, 4), 'scale', cols=SCALES, cell=4),
        B('snout', 'head', (-1.5, 5, -8), (3, 1.5, 2), 'scale', cols=SCALES, cell=3),
        B('horn_l', 'head', (-1.5, 8.5, -4), (0.5, 2, 0.5), 'flat', color='#d6c6a2'),
        B('horn_r', 'head', (1, 8.5, -4), (0.5, 2, 0.5), 'flat', color='#d6c6a2'),
        B('wing_l', 'wing_l', (-9, 6, -1), (7, 0.5, 5), 'membrane', cols=('#5a1230', '#b02a5a', '#f070a0')),
        B('wing_l_bone', 'wing_l', (-9, 5.5, -1), (7, 1, 0.5), 'scale', cols=SCALES, cell=3),
        B('wing_r', 'wing_r', (2, 6, -1), (7, 0.5, 5), 'membrane', cols=('#5a1230', '#b02a5a', '#f070a0')),
        B('wing_r_bone', 'wing_r', (2, 5.5, -1), (7, 1, 0.5), 'scale', cols=SCALES, cell=3),
        B('tail_a', 'tail', (-1, 3.5, 4), (2, 2, 3), 'scale', cols=SCALES, cell=4),
        B('tail_b', 'tail', (-0.5, 4, 7), (1, 1.5, 3), 'scale', cols=SCALES, cell=3),
        B('tail_tip', 'tail', (-1, 4, 10), (2, 0.5, 2), 'membrane', cols=('#5a1230', '#b02a5a', '#f070a0')),
        B('leg_fl', 'legs', (-2, 0, -1.5), (1.5, 3, 2), 'scale', cols=SCALES, cell=3),
        B('leg_fr', 'legs', (0.5, 0, -1.5), (1.5, 3, 2), 'scale', cols=SCALES, cell=3),
        B('leg_bl', 'legs', (-2.5, 0, 2), (2, 3, 2.5), 'scale', cols=SCALES, cell=3),
        B('leg_br', 'legs', (0.5, 0, 2), (2, 3, 2.5), 'scale', cols=SCALES, cell=3),
    ],
    features=[
        eye('head', 'front', 2.0, 2.8, 1.5, 1.3, '#ffb21c', 'slit'), eye('head', 'front', 6.0, 2.8, 1.5, 1.3, '#ffb21c', 'slit'),
        patch('snout', 'front', 1.6, 1.0, 0.45, 0.45, '#071a14', 0.9), patch('snout', 'front', 4.4, 1.0, 0.45, 0.45, '#071a14', 0.9),
        line('snout', 'front', 0.6, 2.4, 5.4, 2.4, '#06150f', 0.45, 0.6),
    ])

# ---- 5 FOX
PETS['fox'] = dict(
    groups={'body': (0, 3, 0), 'head': (0, 6, -2), 'tail': (0, 5, 4), 'legs': (0, 3, 0)},
    boxes=[
        B('body', 'body', (-2, 3, -2), (4, 3, 6), 'fur', cols=FUR_FOX, belly='#f4e8d6'),
        B('head', 'head', (-2.5, 4.5, -6), (5, 3.5, 4), 'fur', cols=FUR_FOX),
        B('snout', 'head', (-1, 4.5, -8), (2, 1.5, 2), 'fur', cols=('#c8b8a0', '#f0e6d4', '#ffffff')),
        B('nose', 'head', (-0.5, 5.4, -8.5), (1, 1, 0.5), 'flat', color='#120d0c', noise=0.05),
        B('ear_l', 'head', (-2.5, 8, -4.5), (1.5, 2.5, 1), 'fur', cols=FUR_FOX),
        B('ear_r', 'head', (1, 8, -4.5), (1.5, 2.5, 1), 'fur', cols=FUR_FOX),
        B('tail', 'tail', (-1.5, 3.5, 4), (3, 3, 5), 'fur', cols=FUR_FOX),
        B('tail_tip', 'tail', (-1.5, 3.5, 9), (3, 3, 2), 'fur', cols=('#cfc4b4', '#f4efe6', '#ffffff')),
        B('leg_fl', 'legs', (-2, 0, -2), (1.5, 3, 1.5), 'fur', cols=('#150f0d', '#2c1f1a', '#4a362c')),
        B('leg_fr', 'legs', (0.5, 0, -2), (1.5, 3, 1.5), 'fur', cols=('#150f0d', '#2c1f1a', '#4a362c')),
        B('leg_bl', 'legs', (-2, 0, 2.5), (1.5, 3, 1.5), 'fur', cols=('#150f0d', '#2c1f1a', '#4a362c')),
        B('leg_br', 'legs', (0.5, 0, 2.5), (1.5, 3, 1.5), 'fur', cols=('#150f0d', '#2c1f1a', '#4a362c')),
    ],
    features=[
        eye('head', 'front', 2.7, 2.8, 1.6, 1.1, '#e8a020', 'slit', lid=0.7), eye('head', 'front', 7.3, 2.8, 1.6, 1.1, '#e8a020', 'slit', lid=0.7),
        patch('head', 'front', 1.3, 5.6, 1.6, 1.3, '#f4ece0', 0.9, 0.7), patch('head', 'front', 8.7, 5.6, 1.6, 1.3, '#f4ece0', 0.9, 0.7),
        patch('nose', 'front', 1, 1, 1.0, 0.7, '#030303', 1.0, 0.4, 0.7),
        patch('ear_l', 'front', 1.5, 1.5, 1.0, 1.4, '#1b110e', 0.85), patch('ear_r', 'front', 1.5, 1.5, 1.0, 1.4, '#1b110e', 0.85),
        line('snout', 'front', 2, 2.0, 2, 2.9, '#3a2a22', 0.45, 0.6),
    ])

# ---- 6 AXOLOTL
SK = ('#c4607c', '#ff9fb8', '#ffd6e2')
PETS['axolotl'] = dict(
    groups={'body': (0, 2, 0), 'head': (0, 3, -3), 'gill_l': (-3, 4, -6), 'gill_r': (3, 4, -6), 'tail': (0, 2, 5), 'legs': (0, 1, 0)},
    boxes=[
        B('body', 'body', (-2.5, 1.5, -3), (5, 3, 8), 'skin', cols=SK),
        B('head', 'head', (-3, 1.5, -7), (6, 3, 4), 'skin', cols=SK),
        B('gill_l1', 'gill_l', (-5.5, 4, -6.5), (2.5, 0.5, 0.5), 'skin', cols=('#a02848', '#e0506e', '#ff9fb4'), speckle='#701530'),
        B('gill_l2', 'gill_l', (-5.5, 3.5, -6), (2.5, 0.5, 0.5), 'skin', cols=('#a02848', '#e0506e', '#ff9fb4'), speckle='#701530'),
        B('gill_l3', 'gill_l', (-5.5, 3, -5.5), (2.5, 0.5, 0.5), 'skin', cols=('#a02848', '#e0506e', '#ff9fb4'), speckle='#701530'),
        B('gill_r1', 'gill_r', (3, 4, -6.5), (2.5, 0.5, 0.5), 'skin', cols=('#a02848', '#e0506e', '#ff9fb4'), speckle='#701530'),
        B('gill_r2', 'gill_r', (3, 3.5, -6), (2.5, 0.5, 0.5), 'skin', cols=('#a02848', '#e0506e', '#ff9fb4'), speckle='#701530'),
        B('gill_r3', 'gill_r', (3, 3, -5.5), (2.5, 0.5, 0.5), 'skin', cols=('#a02848', '#e0506e', '#ff9fb4'), speckle='#701530'),
        B('tail', 'tail', (-0.5, 1, 5), (1, 3, 6), 'skin', cols=SK),
        B('leg_fl', 'legs', (-3, 0, -2), (1, 1.5, 1.5), 'skin', cols=SK),
        B('leg_fr', 'legs', (2, 0, -2), (1, 1.5, 1.5), 'skin', cols=SK),
        B('leg_bl', 'legs', (-3, 0, 2), (1, 1.5, 1.5), 'skin', cols=SK),
        B('leg_br', 'legs', (2, 0, 2), (1, 1.5, 1.5), 'skin', cols=SK),
    ],
    features=[
        eye('head', 'front', 1.8, 2.0, 1.0, 1.0, None, 'none', sclera='#0a0608', lid=0.2),
        eye('head', 'front', 10.2, 2.0, 1.0, 1.0, None, 'none', sclera='#0a0608', lid=0.2),
        patch('head', 'front', 3.4, 4.4, 1.3, 0.8, '#ff6f93', 0.5, 0.8), patch('head', 'front', 8.6, 4.4, 1.3, 0.8, '#ff6f93', 0.5, 0.8),
        line('head', 'front', 4.3, 4.6, 5.3, 5.1, '#7a2a40', 0.55, 0.75), line('head', 'front', 5.3, 5.1, 6.7, 5.1, '#7a2a40', 0.55, 0.75),
        line('head', 'front', 6.7, 5.1, 7.7, 4.6, '#7a2a40', 0.55, 0.75),
    ])

# ---- 7 SLIME
PETS['slime'] = dict(
    groups={'core': (0, 4, 0), 'shell': (0, 1, 0)},
    boxes=[
        B('core', 'core', (-2, 2, -2), (4, 4, 4), 'slime', cols=('#14500f', '#2f8a22', '#6cc83e'), a=0.97),
        B('shell', 'shell', (-3, 1, -3), (6, 6, 6), 'slime', cols=('#2c8a2a', '#62cf4a', '#c8ff9c'), a=0.55),
    ],
    features=[
        eye('core', 'front', 2.2, 3.2, 1.0, 1.4, None, 'none', sclera='#071406', lid=0.1),
        eye('core', 'front', 5.8, 3.2, 1.0, 1.4, None, 'none', sclera='#071406', lid=0.1),
        patch('core', 'front', 4, 5.6, 0.9, 0.7, '#071406', 0.9, 0.5),
    ])

# ---- 8 ALLAY
PETS['allay'] = dict(
    groups={'body': (0, 4, 0), 'head': (0, 5.5, 0), 'arm_l': (-1.5, 5.5, 0), 'arm_r': (1.5, 5.5, 0), 'wing_l': (-1.5, 5, 1), 'wing_r': (1.5, 5, 1), 'legs': (0, 2, 0)},
    boxes=[
        B('body', 'body', (-1.5, 2, -1), (3, 4, 2), 'glow', cols=('#1670b8', '#44bff0', '#b8f2ff')),
        B('head', 'head', (-2, 5.5, -2), (4, 4, 4), 'glow', cols=('#1a78c0', '#52c8f4', '#c4f6ff')),
        B('arm_l', 'arm_l', (-3, 3, -0.5), (1.5, 3, 1), 'glow', cols=('#1670b8', '#44bff0', '#b8f2ff')),
        B('arm_r', 'arm_r', (1.5, 3, -0.5), (1.5, 3, 1), 'glow', cols=('#1670b8', '#44bff0', '#b8f2ff')),
        B('wing_l', 'wing_l', (-6.5, 3.5, 1), (5, 5, 0.5), 'glow', cols=('#58b8ec', '#a8e8ff', '#ffffff'), a=0.55),
        B('wing_r', 'wing_r', (1.5, 3.5, 1), (5, 5, 0.5), 'glow', cols=('#58b8ec', '#a8e8ff', '#ffffff'), a=0.55),
        B('leg_l', 'legs', (-1.5, 0.5, -0.5), (1, 2, 1), 'glow', cols=('#1670b8', '#44bff0', '#b8f2ff')),
        B('leg_r', 'legs', (0.5, 0.5, -0.5), (1, 2, 1), 'glow', cols=('#1670b8', '#44bff0', '#b8f2ff')),
    ],
    features=[
        eye('head', 'front', 2.2, 4.4, 1.3, 1.6, '#16206a', 'none', sclera='#0a1030', lid=0.3),
        eye('head', 'front', 5.8, 4.4, 1.3, 1.6, '#16206a', 'none', sclera='#0a1030', lid=0.3),
        line('head', 'front', 3.2, 6.4, 4.8, 6.4, '#0c2f66', 0.5, 0.7),
        patch('head', 'front', 1.0, 6.0, 1.0, 0.6, '#ff9fd0', 0.35, 0.8), patch('head', 'front', 7.0, 6.0, 1.0, 0.6, '#ff9fd0', 0.35, 0.8),
    ])

# ---- 9 MINI CREEPER
CRP = ('#256018', '#46a037', '#92d86c')
PETS['mini_creeper'] = dict(
    groups={'head': (0, 6, 0), 'body': (0, 4, 0), 'legs': (0, 2, 0)},
    boxes=[
        B('head', 'head', (-2, 6, -2), (4, 4, 4), 'creeper', cols=CRP),
        B('body', 'body', (-2, 2, -1), (4, 4, 2), 'creeper', cols=CRP),
        B('leg_fl', 'legs', (-2, 0, -2), (2, 2, 2), 'creeper', cols=CRP),
        B('leg_fr', 'legs', (0, 0, -2), (2, 2, 2), 'creeper', cols=CRP),
        B('leg_bl', 'legs', (-2, 0, 0), (2, 2, 2), 'creeper', cols=CRP),
        B('leg_br', 'legs', (0, 0, 0), (2, 2, 2), 'creeper', cols=CRP),
    ],
    features=[
        rect('head', 'front', 1, 2, 3, 4, '#060906', 0.96), rect('head', 'front', 5, 2, 7, 4, '#060906', 0.96),
        rect('head', 'front', 3, 4, 5, 6, '#060906', 0.96), rect('head', 'front', 2, 5, 3, 7, '#060906', 0.96),
        rect('head', 'front', 5, 5, 6, 7, '#060906', 0.96),
    ])

# ---- 10 OWL
PETS['owl'] = dict(
    groups={'body': (0, 3, 0), 'head': (0, 6, 0), 'wing_l': (-2, 5.5, 0), 'wing_r': (2, 5.5, 0), 'tail': (0, 2, 2), 'feet': (0, 1, 0)},
    boxes=[
        B('body', 'body', (-2, 1, -2), (4, 5, 4), 'feather', cols=FEATH),
        B('head', 'head', (-2.5, 6, -2.5), (5, 4, 4), 'feather', cols=FEATH),
        B('beak', 'head', (-0.5, 6.5, -3.5), (1, 1.5, 1), 'flat', color='#d9922a'),
        B('tuft_l', 'head', (-2.5, 10, -1.5), (1, 1.5, 1), 'feather', cols=('#1e140a', '#4c3320', '#8a6844')),
        B('tuft_r', 'head', (1.5, 10, -1.5), (1, 1.5, 1), 'feather', cols=('#1e140a', '#4c3320', '#8a6844')),
        B('wing_l', 'wing_l', (-3, 1.5, -1.5), (1, 4.5, 3.5), 'feather', cols=('#20150a', '#52392a', '#9a7a52')),
        B('wing_r', 'wing_r', (2, 1.5, -1.5), (1, 4.5, 3.5), 'feather', cols=('#20150a', '#52392a', '#9a7a52')),
        B('tail', 'tail', (-1.5, 0.5, 2), (3, 1, 3.5), 'feather', cols=('#20150a', '#52392a', '#9a7a52')),
        B('foot_l', 'feet', (-1.5, 0, -1), (1, 1, 1.5), 'flat', color='#c8872a'),
        B('foot_r', 'feet', (0.5, 0, -1), (1, 1, 1.5), 'flat', color='#c8872a'),
    ],
    features=[
        patch('head', 'front', 3.0, 4.4, 2.8, 3.0, '#e2cfaa', 0.9, 0.55), patch('head', 'front', 7.0, 4.4, 2.8, 3.0, '#e2cfaa', 0.9, 0.55),
        eye('head', 'front', 3.0, 4.4, 1.9, 1.9, '#f0a81c', 'round', lid=0.6), eye('head', 'front', 7.0, 4.4, 1.9, 1.9, '#f0a81c', 'round', lid=0.6),
        patch('body', 'front', 4, 5.8, 2.7, 3.6, '#d8c19a', 0.75, 0.6),
        patch('beak', 'front', 1, 1.5, 0.9, 0.9, '#a86a18', 0.6),
    ])

# ---- 11 BAT
MEM = ('#1a1220', '#3a2840', '#6a4e72')
PETS['bat'] = dict(
    groups={'body': (0, 3.5, 0), 'head': (0, 5, -1.5), 'wing_l': (-1.5, 4.5, 0), 'wing_r': (1.5, 4.5, 0), 'feet': (0, 2, 0)},
    boxes=[
        B('body', 'body', (-1.5, 2, -1.5), (3, 3, 3), 'fur', cols=FUR_BAT),
        B('head', 'head', (-1.5, 4, -4), (3, 3, 3), 'fur', cols=FUR_BAT),
        B('ear_l', 'head', (-1.5, 7, -3.5), (1, 2, 0.5), 'fur', cols=FUR_BAT),
        B('ear_r', 'head', (0.5, 7, -3.5), (1, 2, 0.5), 'fur', cols=FUR_BAT),
        B('wing_l', 'wing_l', (-9, 3.5, -1.5), (7.5, 0.5, 5), 'membrane', cols=MEM, a=0.95),
        B('wing_l_bone', 'wing_l', (-9, 3.5, -1.5), (7.5, 0.5, 0.5), 'fur', cols=FUR_BAT),
        B('wing_r', 'wing_r', (1.5, 3.5, -1.5), (7.5, 0.5, 5), 'membrane', cols=MEM, a=0.95),
        B('wing_r_bone', 'wing_r', (1.5, 3.5, -1.5), (7.5, 0.5, 0.5), 'fur', cols=FUR_BAT),
        B('foot_l', 'feet', (-1, 0.5, 0), (0.5, 1.5, 0.5), 'fur', cols=FUR_BAT),
        B('foot_r', 'feet', (0.5, 0.5, 0), (0.5, 1.5, 0.5), 'fur', cols=FUR_BAT),
    ],
    features=[
        eye('head', 'front', 1.6, 2.9, 0.95, 0.95, '#b02020', 'none', sclera='#0a0608', lid=0.3),
        eye('head', 'front', 4.4, 2.9, 0.95, 0.95, '#b02020', 'none', sclera='#0a0608', lid=0.3),
        patch('head', 'front', 3, 4.3, 0.8, 0.5, '#bd7a86', 0.8), rect('head', 'front', 2.0, 4.8, 2.6, 5.5, '#f4f0e8', 0.9),
        rect('head', 'front', 3.4, 4.8, 4.0, 5.5, '#f4f0e8', 0.9),
        patch('ear_l', 'front', 1, 2.0, 0.6, 1.2, '#7a4658', 0.6), patch('ear_r', 'front', 1, 2.0, 0.6, 1.2, '#7a4658', 0.6),
    ])

# ---- 12 BEE
PETS['bee'] = dict(
    groups={'body': (0, 3.5, 0), 'head': (0, 3.5, -3), 'wing_l': (-1, 5.5, -1), 'wing_r': (1, 5.5, -1), 'legs': (0, 1.5, 0), 'stinger': (0, 3, 3)},
    boxes=[
        B('body', 'body', (-2, 1.5, -3), (4, 4, 6), 'bee'),
        B('head', 'head', (-1.5, 2, -5.5), (3, 3, 2.5), 'bee', yellow='#e8a800', bands=1),
        B('antenna_l', 'head', (-1, 5, -5.5), (0.5, 2, 0.5), 'flat', color='#1a1410'),
        B('antenna_r', 'head', (0.5, 5, -5.5), (0.5, 2, 0.5), 'flat', color='#1a1410'),
        B('stinger', 'stinger', (-0.5, 3, 3), (1, 1, 1.5), 'flat', color='#2a1c10'),
        B('wing_l', 'wing_l', (-5, 5.5, -2), (4, 0.5, 2.5), 'glow', cols=('#8fb4c8', '#d4e8f2', '#ffffff'), a=0.5),
        B('wing_r', 'wing_r', (1, 5.5, -2), (4, 0.5, 2.5), 'glow', cols=('#8fb4c8', '#d4e8f2', '#ffffff'), a=0.5),
        B('leg_a', 'legs', (-1.5, 0, -2), (0.5, 1.5, 0.5), 'flat', color='#1a1410'),
        B('leg_b', 'legs', (1, 0, -2), (0.5, 1.5, 0.5), 'flat', color='#1a1410'),
        B('leg_c', 'legs', (-1.5, 0, 0), (0.5, 1.5, 0.5), 'flat', color='#1a1410'),
        B('leg_d', 'legs', (1, 0, 0), (0.5, 1.5, 0.5), 'flat', color='#1a1410'),
    ],
    features=[
        eye('head', 'front', 1.5, 2.8, 1.4, 1.9, None, 'none', sclera='#08090c', lid=0.25),
        eye('head', 'front', 4.5, 2.8, 1.4, 1.9, None, 'none', sclera='#08090c', lid=0.25),
        line('head', 'front', 2.4, 5.0, 3.6, 5.0, '#3a2810', 0.45, 0.6),
    ])

# ---- 13 MINI GOLEM
PETS['mini_golem'] = dict(
    groups={'body': (0, 3, 0), 'head': (0, 8, 0), 'arm_l': (-2.5, 8, 0), 'arm_r': (2.5, 8, 0), 'legs': (0, 3, 0)},
    boxes=[
        B('body', 'body', (-2.5, 3, -1.5), (5, 5, 3), 'stone', cols=STONE, moss='#566f36', rust='#8a4a22'),
        B('head', 'head', (-1.5, 8, -1.5), (3, 3, 3), 'stone', cols=STONE, moss='#566f36'),
        B('nose', 'head', (-0.5, 8.3, -2.5), (1, 1.8, 1), 'stone', cols=STONE, moss=None, crack=False),
        B('arm_l', 'arm_l', (-4.5, 2, -1), (2, 6, 2), 'stone', cols=STONE, moss='#566f36', rust='#8a4a22'),
        B('arm_r', 'arm_r', (2.5, 2, -1), (2, 6, 2), 'stone', cols=STONE, moss='#566f36', rust='#8a4a22'),
        B('leg_l', 'legs', (-2, 0, -1), (2, 3, 2), 'stone', cols=STONE, moss='#566f36', rust='#8a4a22'),
        B('leg_r', 'legs', (0, 0, -1), (2, 3, 2), 'stone', cols=STONE, moss='#566f36', rust='#8a4a22'),
    ],
    features=[
        rect('head', 'front', 0.5, 1.5, 2.8, 2.2, '#1c2022', 0.6), rect('head', 'front', 3.2, 1.5, 5.5, 2.2, '#1c2022', 0.6),
        eye('head', 'front', 1.6, 2.9, 1.1, 0.9, '#e0901c', 'none', sclera='#16110c', lid=0.6, glow=True),
        eye('head', 'front', 4.4, 2.9, 1.1, 0.9, '#e0901c', 'none', sclera='#16110c', lid=0.6, glow=True),
        patch('nose', 'front', 1, 2.0, 0.9, 1.6, '#566f36', 0.35, 0.8),
    ])

PET_ORDER = ['cat', 'dog', 'ghost', 'mini_dragon', 'fox', 'axolotl', 'slime', 'allay', 'mini_creeper', 'owl', 'bat', 'bee', 'mini_golem']


# ---------------------------------------------------------------- UV net helpers
def face_rects(u, v, w, h, d):
    return {'top': (u + d, v, w, d), 'bottom': (u + d + w, v, w, d), 'sideA': (u, v + d, d, h),
            'front': (u + d, v + d, w, h), 'sideB': (u + d + w, v + d, d, h), 'back': (u + 2 * d + w, v + d, w, h)}


def face_coords(face, fw, fh):
    c = (np.arange(fw) + 0.5) / fw
    r = (np.arange(fh) + 0.5) / fh
    C, R = np.meshgrid(c, r)
    one = np.ones_like(C)
    if face == 'front':
        return C, 1 - R, 0 * one
    if face == 'back':
        return C, 1 - R, one
    if face == 'sideA':
        return 0 * one, 1 - R, 1 - C
    if face == 'sideB':
        return one, 1 - R, C
    if face == 'top':
        return C, one, 1 - R
    return C, 0 * one, R  # bottom


FACE_LIGHT = {'top': 1.05, 'bottom': 0.84, 'front': 1.0, 'back': 0.9, 'sideA': 0.96, 'sideB': 0.93}


def pack(boxes):
    items = []
    for i, b in enumerate(boxes):
        w, h, d = [int(round(x * SCALE)) for x in b['size']]
        b['isize'] = (w, h, d)
        items.append((i, 2 * d + 2 * w, d + h))
    items.sort(key=lambda t: (-t[2], -t[1]))
    x = y = shelf_h = 0
    for i, W, H in items:
        if x + W + GUTTER > TEX:
            x = 0
            y += shelf_h + GUTTER
            shelf_h = 0
        boxes[i]['uv'] = (x, y)
        x += W + GUTTER
        shelf_h = max(shelf_h, H)
    assert y + shelf_h <= TEX, 'UV atlas overflow (%d > %d)' % (y + shelf_h, TEX)
    return y + shelf_h


# ---------------------------------------------------------------- feature painters
def paint_feature(rgb, alpha, rect_, f):
    x0, y0, fw, fh = rect_
    sr = rgb[y0:y0 + fh, x0:x0 + fw]
    sa = alpha[y0:y0 + fh, x0:x0 + fw]
    yy, xx = np.mgrid[0:fh, 0:fw] + 0.5
    t = f['type']
    if t == 'eye':
        rx, ry = f['rx'], f['ry']
        dx, dy = (xx - f['cx']) / rx, (yy - f['cy']) / ry
        e = np.sqrt(dx * dx + dy * dy)
        px = 1.0 / min(rx, ry)
        cov = smoothstep(1 + px * 0.6, 1 - px * 0.6, e)
        scl = f['sclera']
        ri = 0.80 if scl else 0.98
        col = np.broadcast_to(hexc(scl) if scl else hexc('#07080a'), e.shape + (3,)).copy()
        if f['iris']:
            ic0 = hexc(f['iris'])
            im = smoothstep(ri + px * 0.5, ri - px * 0.5, e)
            ic = ramp(np.clip(1 - e / ri, 0, 1), [(0, ic0 * 0.30), (0.35, ic0), (1, np.clip(ic0 * 1.2 + 0.12, 0, 1))])
            col = col * (1 - im[..., None]) + ic * im[..., None]
            p = f['pupil']
            if p == 'round':
                pm = smoothstep(0.42 + px * 0.4, 0.42 - px * 0.4, e)
            elif p == 'slit':
                pm = smoothstep(0.16 + px * 0.3, 0.16 - px * 0.3, np.abs(dx)) * smoothstep(0.95, 0.8, np.abs(dy))
            elif p == 'hslit':
                pm = smoothstep(0.2 + px * 0.3, 0.2 - px * 0.3, np.abs(dy)) * smoothstep(0.9, 0.75, np.abs(dx))
            else:
                pm = np.zeros_like(e)
            col = col * (1 - pm[..., None]) + hexc('#030303') * pm[..., None]
            if f['glow']:
                col = col + ic0 * (0.35 * np.exp(-(e / 0.9) ** 2))[..., None]
        col = col * (1 - f['lid'] * smoothstep(-0.1, -0.95, dy) * 0.7)[..., None]
        col = col * (1 - 0.45 * smoothstep(0.78, 1.0, e))[..., None]
        sg = max(0.28, 0.6 / min(rx, ry))
        h1 = np.exp(-(((dx + 0.38) ** 2 + (dy + 0.42) ** 2) / sg ** 2)) * 0.95
        h2 = np.exp(-(((dx - 0.34) ** 2 + (dy - 0.36) ** 2) / (sg * 0.6) ** 2)) * 0.42
        col = np.clip(col + (h1 + h2)[..., None], 0, 1)
        sr[:] = sr * (1 - cov[..., None]) + col * cov[..., None]
        sa[:] = np.maximum(sa, cov)
    elif t == 'patch':
        d = np.sqrt(((xx - f['cx']) / f['rx']) ** 2 + ((yy - f['cy']) / f['ry']) ** 2)
        m = smoothstep(1.0, 1.0 - f['feather'], d) * f['strength']
        c = np.broadcast_to(hexc(f['color']), d.shape + (3,)).copy()
        if f['gloss']:
            hl = np.exp(-(((xx - f['cx'] + f['rx'] * 0.35) / (f['rx'] * 0.35)) ** 2 + ((yy - f['cy'] - f['ry'] * 0.1 + 0 - f['ry'] * 0.45) / (f['ry'] * 0.35)) ** 2))
            c = np.clip(c + (hl * f['gloss'])[..., None], 0, 1)
        sr[:] = sr * (1 - m[..., None]) + c * m[..., None]
    elif t == 'rect':
        mx = np.clip(xx - f['x0'] + 0.5, 0, 1) * np.clip(f['x1'] - xx + 0.5, 0, 1)
        my = np.clip(yy - f['y0'] + 0.5, 0, 1) * np.clip(f['y1'] - yy + 0.5, 0, 1)
        m = np.clip(mx * my, 0, 1) * f['strength']
        sr[:] = sr * (1 - m[..., None]) + hexc(f['color']) * m[..., None]
    elif t == 'line':
        p0 = np.array([f['x0'], f['y0']])
        p1 = np.array([f['x1'], f['y1']])
        pq = p1 - p0
        tt = np.clip(((xx - p0[0]) * pq[0] + (yy - p0[1]) * pq[1]) / (pq @ pq + 1e-9), 0, 1)
        dist = np.sqrt((xx - (p0[0] + tt * pq[0])) ** 2 + (yy - (p0[1] + tt * pq[1])) ** 2)
        m = smoothstep(f['width'] / 2 + 0.55, f['width'] / 2 - 0.1, dist) * f['strength']
        sr[:] = sr * (1 - m[..., None]) + hexc(f['color']) * m[..., None]


def paint_pet(pid, seed):
    spec = PETS[pid]
    boxes = spec['boxes']
    used_h = pack(boxes)
    rgb = np.zeros((TEX, TEX, 3))
    alpha = np.zeros((TEX, TEX))
    painted = np.zeros((TEX, TEX), bool)
    rects = {}
    for bi, b in enumerate(boxes):
        w, h, d = b['isize']
        u, v = b['uv']
        rects[b['name']] = face_rects(u, v, w, h, d)
        for fname, (fx, fy, fw, fh) in rects[b['name']].items():
            X, Y, Z = face_coords(fname, fw, fh)
            fidx = ['top', 'bottom', 'sideA', 'front', 'sideB', 'back'].index(fname)
            ctx = dict(h=fh, w=fw, seed=seed * 1000 + bi * 17 + fidx * 13, X=X, Y=Y, Z=Z, face=fname)
            r, a, sp = MATERIALS[b['mat']](ctx, **b['params'])
            yy, xx = np.mgrid[0:fh, 0:fw] + 0.5
            e = np.minimum(np.minimum(xx, fw - xx), np.minimum(yy, fh - yy))
            ao = 1 - 0.22 * (1 - smoothstep(0.0, 2.4, e))
            r = r * (ao * FACE_LIGHT[fname])[..., None] + sp[..., None] * 0.22
            rgb[fy:fy + fh, fx:fx + fw] = np.clip(r, 0, 1)
            alpha[fy:fy + fh, fx:fx + fw] = a
            painted[fy:fy + fh, fx:fx + fw] = True
    for f in spec['features']:
        paint_feature(rgb, alpha, rects[f['box']][f['face']], f)
    rgb, alpha, painted = dilate_rgba(rgb, alpha, painted, iters=4)
    return rgb, alpha, used_h


def generate(root):
    pdir = os.path.join(root, 'pets')
    os.makedirs(pdir, exist_ok=True)
    out = {'texture_size': TEX, 'scale': SCALE, 'pets': {}}
    for i, pid in enumerate(PET_ORDER):
        rgb, alpha, used = paint_pet(pid, i + 1)
        save_rgba(os.path.join(pdir, pid + '.png'), rgb, alpha)
        spec = PETS[pid]
        out['pets'][pid] = {
            'groups': {g: [c * SCALE for c in p] for g, p in spec['groups'].items()},
            'boxes': [{'name': b['name'], 'group': b['group'], 'uv': list(b['uv']),
                       'pos': [c * SCALE for c in b['pos']], 'size': list(b['isize'])} for b in spec['boxes']],
        }
        print('  pet %-13s boxes=%2d atlas_rows_used=%3d/%d' % (pid, len(spec['boxes']), used, TEX))
    with open(os.path.join(pdir, 'pets.json'), 'w') as fh:
        json.dump({'order': PET_ORDER, **out}, fh, indent=1)
