#!/usr/bin/env python3
"""Draws the second picture atlas (areas, treasure, furniture, gear) and writes it into public/index.html
as ATLAS2 and ATLAS2_IMG. Run from the repository root: python3 tools/make-art.py [preview.png]
Some pictures are recolored from the first atlas, so both stay in one style."""
import base64, io, json, math, random, re, sys
from PIL import Image, ImageDraw

F = 'public/index.html'
src = open(F, encoding='utf-8').read()
A = json.loads(re.search(r'const ATLAS=(\{.*?\})[,;]', src).group(1))
base = Image.open(io.BytesIO(base64.b64decode(re.search(r'ATLAS_IMG="data:image/png;base64,([^"]+)"', src).group(1)))).convert('RGBA')
OUT = (27, 18, 38, 255)
S = {}

def rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4)) + (255,)
def old(n): x, y, w, h = A[n][:4]; return base.crop((x, y, x+w, y+h))
def new(w=16, h=16): return Image.new('RGBA', (w, h), (0, 0, 0, 0))
def lum(p): return p[0]*.3 + p[1]*.59 + p[2]*.11

def recolor(im, ramp, keep=lambda p: False):
    """maps the brightness of each pixel onto a list of colors, dark to light"""
    im = im.copy(); px = im.load(); ramp = [rgb(c) for c in ramp]
    ls = [lum(px[x, y]) for x in range(im.width) for y in range(im.height) if px[x, y][3] and not keep(px[x, y])]
    lo, hi = min(ls), max(ls)
    for x in range(im.width):
        for y in range(im.height):
            p = px[x, y]
            if p[3] and not keep(p):
                px[x, y] = ramp[min(len(ramp)-1, int((lum(p)-lo)/(hi-lo+1)*len(ramp)))][:3] + (p[3],)
    return im
dark = lambda p: lum(p) < 42

def outline(im, c=OUT):
    o = im.copy(); s = im.load(); d = o.load()
    for x in range(im.width):
        for y in range(im.height):
            if not s[x, y][3] and any(0 <= x+a < im.width and 0 <= y+b < im.height and s[x+a, y+b][3] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): d[x, y] = c
    return o

def art(rows, pal, w=None):
    """a picture written as text, one letter for each pixel"""
    im = new(w or max(map(len, rows)), len(rows))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in pal: im.putpixel((x, y), rgb(pal[ch]))
    return im

def noise(cols, seed, spots=22, size=3):
    """a block texture: flat color with short strokes of the other colors"""
    R = random.Random(seed); im = Image.new('RGBA', (16, 16), rgb(cols[0])); px = im.load()
    for _ in range(spots):
        x, y, c = R.randrange(16), R.randrange(16), rgb(R.choice(cols[1:]))
        for i in range(R.randint(1, size)): px[(x+i) % 16, y] = c
    return im

def bricks(cols, seed, extra=None):
    """two rows of large bricks: base, light edge, dark edge, gap"""
    b, l, d, g = map(rgb, cols); im = Image.new('RGBA', (16, 16), b); D = ImageDraw.Draw(im); R = random.Random(seed)
    for y, xs in ((0, (0, 8)), (8, (-4, 4, 12))):
        for x in xs:
            D.rectangle((x, y, x+7, y+7), fill=b); D.line((x, y, x+6, y), fill=l); D.line((x, y, x, y+6), fill=l)
            D.line((x+1, y+6, x+6, y+6), fill=d); D.line((x+7, y, x+7, y+7), fill=g); D.line((x, y+7, x+7, y+7), fill=g)
    for _ in range(14 if extra else 5):
        x, y = R.randrange(16), R.randrange(16); im.putpixel((x, y), rgb(R.choice(extra)) if extra else d)
    return im

def gems(ground, cols, seed, pts=((3, 3), (10, 2), (6, 7), (12, 9), (3, 11), (9, 13))):
    im = ground.copy(); l, m, d = map(rgb, cols)
    for x, y in pts:
        for a, b, c in ((0, -1, l), (-1, 0, l), (0, 0, m), (1, 0, m), (0, 1, d), (1, 1, d), (-1, 1, m)):
            if 0 <= x+a < 16 and 0 <= y+b < 16: im.putpixel((x+a, y+b), c)
    return im

# ---------------------------------------------------------------- ground
SNOW = ['#e9f2fb', '#ffffff', '#d3e2f2', '#c2d5ea']; ICE = ['#9fd6f2', '#c9eefc', '#7dbfe6', '#e9fbff']
SANDC = ['#e6c987', '#f2dca2', '#d4b26e', '#c8a35f']; SST = ['#c99a58', '#dcb273', '#b38447', '#a07339']
for i in range(3):
    S[f'snow{i}'] = noise(SNOW, 10+i, 16); S[f'sand{i}'] = noise(SANDC, 20+i, 26, 2)
    im = noise(SST, 30+i, 16); D = ImageDraw.Draw(im)
    for y in (4, 10, 15): D.line((0, y, 15, y), fill=rgb('#a87b40'));
    for y in (0, 5, 11): D.line((0, y, 15, y), fill=rgb('#dcb273'))
    S[f'sandstone{i}'] = im
    S[f'obsidian{i}'] = recolor(old(f'basalt{i}'), ['#0d0a18', '#181229', '#251b3f', '#3a2a63', '#6a4fa8'])
im = old('grass'); px = im.load(); R = random.Random(4)
for x in range(16):
    for y in range(R.randint(5, 7)): px[x, y] = rgb(R.choice(['#ffffff', '#eef5fc', '#eef5fc', '#dbe8f5']) if y < 4 else '#c6d8ec')
S['snowtop'] = im
im = noise(ICE, 41, 8); D = ImageDraw.Draw(im)
for x, y, n in ((2, 9, 5), (9, 6, 4), (11, 14, 3)): D.line((x, y, x+n, y-n), fill=rgb('#e9fbff'))
S['ice'] = im
stone, deep, bas = old('stone1'), old('deep1'), old('basalt1')
S['frost'] = gems(recolor(stone, ['#7f9fc0', '#93b4d4', '#a8c8e4', '#bcd9f0']), ('#ffffff', '#6fe3ff', '#2f8fe0'), 1)
S['amber'] = gems(S['sandstone1'], ('#fff0a8', '#ff9d2e', '#b8540f'), 2)
S['ember'] = gems(bas, ('#fff3a0', '#ff7a1a', '#c92a10'), 3)
S['oldbrick'] = bricks(('#6c7180', '#8b91a2', '#555a69', '#3d4150'), 5, ['#4f7d45', '#64964f', '#4f7d45', '#3d6138'])
S['sandbrick'] = bricks(('#d6ab66', '#edcb8d', '#b98b4a', '#8e6632'), 6)
S['icebrick'] = bricks(('#8fc8ea', '#d6f3ff', '#6caad6', '#4681b4'), 7)
S['firebrick'] = bricks(('#54262b', '#7b3a3a', '#3b181f', '#230d14'), 8, ['#ff7a1a', '#3b181f', '#7b3a3a', '#3b181f'])
S['goldblock'] = bricks(('#ffc933', '#fff0a0', '#e09a1c', '#a8690f'), 9)
im = new(); D = ImageDraw.Draw(im); D.rectangle((0, 0, 15, 15), fill=(190, 232, 250, 52), outline=(214, 242, 252, 255))
for a in ((3, 7, 7, 3), (3, 10, 10, 3), (9, 13, 13, 9)): D.line(a, fill=(255, 255, 255, 190))
S['glass'] = im
# ---------------------------------------------------------------- plants
R = random.Random(12)
for i in range(3):
    im = recolor(old(f'lf{i*16}'), ['#14403a', '#1d5647', '#286b52', '#348062']); px = im.load(); S[f'pineg{i}'] = im.copy()
    for x in range(16):
        h = R.randint(3, 7)
        for y in range(h): px[x, y] = rgb('#ffffff' if y < h-2 else '#d3e2f2')
    S[f'pine{i}'] = im
im = new(); D = ImageDraw.Draw(im); D.rectangle((3, 0, 12, 15), fill=rgb('#3f9a4a'))
for x, c in ((3, '#1f5c33'), (4, '#5fbf5c'), (7, '#2f7f3e'), (10, '#2f7f3e'), (12, '#1f5c33')): D.line((x, 0, x, 15), fill=rgb(c))
for x, y in ((2, 2), (13, 5), (2, 9), (13, 12), (8, 4), (6, 11)): im.putpixel((x, y), rgb('#f2f7d0'))
S['cactus'] = im
im = new(); D = ImageDraw.Draw(im)
D.rectangle((7, 9, 8, 15), fill=rgb('#e8dcc0')); D.ellipse((3, 4, 12, 11), fill=rgb('#46b8c9')); D.rectangle((3, 9, 12, 12), fill=(0, 0, 0, 0)); D.rectangle((7, 9, 8, 15), fill=rgb('#e8dcc0'))
for x, y in ((6, 6), (9, 5), (10, 7), (5, 8)): im.putpixel((x, y), rgb('#c9fbff'))
S['mushroom'] = outline(im)
im = new(); D = ImageDraw.Draw(im); w = (226, 232, 242, 200)
for a in ((0, 0, 15, 15), (15, 0, 0, 15), (8, 0, 8, 15), (0, 8, 15, 8)): D.line(a, fill=w)
for r in (3, 6): D.polygon([(8, 8-r), (8+r-1, 8-r+1), (8+r, 8), (8+r-1, 8+r-1), (8, 8+r), (8-r+1, 8+r-1), (8-r, 8), (8-r+1, 8-r+1)], outline=w)
S['web'] = im
# ---------------------------------------------------------------- mine and furniture
WD = {'d': '#4f3018', 'm': '#8a5a34', 'l': '#b57d48', 'k': '#2b1a12', 'y': '#ffd23e', 'o': '#c98a1c', 'g': '#9aa3b8', 'G': '#5d667c'}
im = new(); D = ImageDraw.Draw(im); D.rectangle((5, 0, 10, 15), fill=rgb('#7a4f2d')); D.line((6, 0, 6, 15), fill=rgb('#a06d40')); D.line((5, 0, 5, 15), fill=rgb('#3f2614')); D.line((10, 0, 10, 15), fill=rgb('#3f2614'))
for y in (3, 11): D.line((8, y, 8, y+2), fill=rgb('#54341c'))
S['beam'] = im
S['rail'] = art(['']*11+['GggggggggggggggG', '.k..k..k..k..k..', 'dlmddlmddlmddlmd', 'dmddddmdddmddmdd', 'kkk.kkk.kkk.kkk.'], WD, 16)
def chest(gold, op):
    b, l, d = ('#8a5a34', '#b57d48', '#5d3a1f'); t, t2 = ('#ffd23e', '#c98a1c') if gold else ('#9aa3b8', '#5d667c')
    im = new(); D = ImageDraw.Draw(im); R = lambda *a, c: D.rectangle(a, fill=rgb(c))
    if op: R(1, 2, 14, 5, c=d); R(1, 2, 14, 2, c=l); R(2, 6, 13, 8, c='#1b1018')
    else: R(1, 4, 14, 8, c=b); R(1, 4, 14, 5, c=l); R(1, 8, 14, 8, c=d)
    R(1, 9, 14, 14, c=b); R(1, 9, 14, 9, c=l if op else d); R(1, 14, 14, 14, c=d)
    for x in (1, 14): R(x, 2 if op else 4, x, 14, c=t2)
    for x in (2, 13): R(x, 9 if op else 4, x, 14, c=t)
    R(7, 9 if op else 7, 8, 11, c=t); R(7, 11, 8, 11, c=t2)
    return outline(im)
S['chest'] = chest(0, 0); S['chestopen'] = chest(0, 1); S['treasure'] = chest(1, 0); S['treasureopen'] = chest(1, 1)
# the door is two blocks high and fills its whole place: a frame of posts, and a panel that swings back on the left post
def door_panel():
    im = new(12, 30); D = ImageDraw.Draw(im); D.rectangle((0, 0, 11, 29), fill=rgb('#a8682f'))
    for x in (0, 4, 8): D.line((x, 0, x, 29), fill=rgb('#c98748')); D.line((x+3, 0, x+3, 29), fill=rgb('#7a4620'))
    R = random.Random(8)
    for _ in range(16): x, y = R.choice((1, 2, 5, 6, 9, 10)), R.randrange(1, 27); D.line((x, y, x, y+R.randint(1, 3)), fill=rgb('#95592a'))
    for y in (3, 24): D.rectangle((0, y, 11, y+2), fill=rgb('#8a5226')); D.line((0, y, 11, y), fill=rgb('#b87838')); D.line((0, y+3, 11, y+3), fill=rgb('#5b3315'))
    # a window with four panes
    D.rectangle((2, 8, 9, 14), fill=rgb('#4a2a12')); D.rectangle((3, 9, 8, 13), fill=rgb('#8fd0f0')); D.line((3, 9, 5, 9), fill=rgb('#e4f7ff')); D.line((3, 10, 4, 10), fill=rgb('#e4f7ff')); D.line((3, 11, 8, 11), fill=rgb('#4a2a12'))
    for y in (4, 25): D.rectangle((0, y, 3, y), fill=rgb('#4b5163')); im.putpixel((1, y), rgb('#aab3c2'))
    D.rectangle((9, 17, 10, 19), fill=rgb('#5b3a0c')); D.rectangle((9, 17, 10, 18), fill=rgb('#ffd23e')); im.putpixel((9, 17), rgb('#fff3a0'))
    return im
def door(step):
    """step 0 is closed and step 4 is open. In between the panel gets narrower, darker and a little shorter at its free side"""
    w, shade, slope = ((12, 1, 0), (10, .93, 1), (7, .84, 2), (5, .76, 3), (3, .7, 3))[step]; im = new(16, 32); D = ImageDraw.Draw(im); p = door_panel()
    for x in range(w):
        cut = round(slope*(x+1)/w); col = p.crop((int(x*12/w), 0, int(x*12/w)+1, 30)).resize((1, 30-2*cut), 0).point(lambda v: v)
        for y in range(col.height): c = col.getpixel((0, y)); im.putpixel((2+x, 2+cut+y), tuple(int(v*shade) for v in c[:3])+(255,))
    if step:
        cut = slope; D.line((2+w, 2+cut, 2+w, 31-cut), fill=rgb('#d39a5c')); D.line((3+w, 3+cut, 3+w, 30-cut), fill=OUT); im.putpixel((3+w if step < 4 else 2+w, 20), rgb('#ffd23e'))
    for x, a, b in ((0, '#7a4a24', '#a3682f'), (14, '#a3682f', '#5f3818')): D.line((x, 0, x, 31), fill=rgb(a)); D.line((x+1, 0, x+1, 31), fill=rgb(b))
    D.rectangle((0, 0, 15, 1), fill=rgb('#a3682f')); D.line((0, 0, 15, 0), fill=rgb('#c98748'))
    return im
for i in range(5):
    im = door(i); n = {0: 'door', 4: 'open'}.get(i, f'swing{i}'); S[n+('2' if i in (0, 4) else 'b')] = im.crop((0, 0, 16, 16)); S[n] = im.crop((0, 16, 16, 32))
im = new(); im.alpha_composite(door_panel().resize((8, 15), 0), (4, 0)); D = ImageDraw.Draw(im); D.rectangle((6, 4, 9, 6), fill=rgb('#8fd0f0')); D.rectangle((6, 4, 7, 4), fill=rgb('#e4f7ff')); D.rectangle((10, 8, 10, 9), fill=rgb('#ffd23e')); S['i_door'] = outline(im)
im = new(32, 16); D = ImageDraw.Draw(im)
D.rectangle((1, 4, 2, 15), fill=rgb('#6b4326')); D.rectangle((29, 7, 30, 15), fill=rgb('#6b4326')); D.rectangle((3, 12, 28, 13), fill=rgb('#8a5a34'))
D.rectangle((3, 8, 28, 11), fill=rgb('#c93a48')); D.line((3, 8, 28, 8), fill=rgb('#ee6470')); D.rectangle((3, 7, 10, 10), fill=rgb('#eef3fb')); D.line((3, 10, 10, 10), fill=rgb('#b9c6dc')); D.line((11, 8, 11, 11), fill=rgb('#eef3fb'))
im = outline(im); S['bedl'] = im.crop((0, 0, 16, 16)); S['bedr'] = im.crop((16, 0, 32, 16))
S['bed'] = im.resize((16, 8), Image.NEAREST)
for i in range(2):
    im = new(); D = ImageDraw.Draw(im); D.line((2, 15, 13, 12), fill=rgb('#6b4326'), width=2); D.line((2, 12, 13, 15), fill=rgb('#8a5a34'), width=2)
    for pts, c in ((((4, 11), (3+i, 7), (6, 8), (7+i, 2), (9, 6), (11+i, 5), (12, 11)), '#ff7a1a'), (((6, 11), (6, 8), (8-i, 5), (10, 9), (10, 11)), '#ffd23e')): D.polygon(pts, fill=rgb(c))
    D.rectangle((7, 9, 8, 11), fill=rgb('#fff6c8')); S[f'campfire{i}'] = im
im = new(); D = ImageDraw.Draw(im); D.rectangle((1, 4, 14, 14), fill=rgb('#d9303e')); D.line((1, 4, 14, 4), fill=rgb('#f2606a')); D.line((1, 14, 14, 14), fill=rgb('#8f1a2a'))
for x in (4, 8, 12): D.line((x, 4, x, 14), fill=rgb('#a82232'))
D.rectangle((1, 7, 14, 11), fill=rgb('#f4f0e4'))
for x, rows in ((2, ('###', '.#.', '.#.')), (6, ('#..#', '##.#', '#.##')), (11, ('###', '.#.', '.#.'))):
    for y, r in enumerate(rows):
        for k, ch in enumerate(r):
            if ch == '#' and x+k < 15: im.putpixel((x+k, 8+y), rgb('#2b1a22'))
D.line((8, 1, 8, 3), fill=rgb('#d8cba8')); im.putpixel((9, 0), rgb('#ffd23e')); S['tnt'] = outline(im)
im = new(); D = ImageDraw.Draw(im); D.rectangle((1, 9, 14, 15), fill=rgb('#3a9a4c')); D.rectangle((1, 7, 14, 10), fill=rgb('#6fe07a')); D.line((2, 7, 9, 7), fill=rgb('#d3ffd4'))
for x in (3, 7, 11): D.line((x, 12, x+1, 14), fill=rgb('#256b38'))
S['pad'] = outline(im)
im = old('planks'); D = ImageDraw.Draw(im); D.rectangle((1, 1, 14, 14), fill=rgb('#3a2414')); R = random.Random(3)
for y in (1, 8):
    x = 1
    while x < 14:
        w, h = R.randint(1, 2), R.randint(4, 6); D.rectangle((x, y+6-h, min(14, x+w-1), y+5), fill=rgb(R.choice(['#d9303e', '#3f8fe0', '#3f9a4a', '#ffd23e', '#b06ff0', '#e8e6da']))); x += w
    D.line((1, y+6, 14, y+6), fill=rgb('#b57d48'))
S['shelf'] = im
im = new(); D = ImageDraw.Draw(im); D.rectangle((1, 2, 14, 13), fill=rgb('#c98a1c'), outline=rgb('#6b4326')); D.rectangle((3, 4, 12, 11), fill=rgb('#7cc4f2')); D.polygon([(3, 11), (6, 6), (9, 11)], fill=rgb('#6c7fa8')); D.polygon([(7, 11), (10, 8), (12, 10), (12, 11)], fill=rgb('#3f9a4a')); D.rectangle((10, 5, 11, 6), fill=rgb('#ffe98a')); S['painting'] = im
im = new(); D = ImageDraw.Draw(im)
for x in (1, 7, 13): D.rectangle((x, 4, x+1, 15), fill=rgb('#8a5a34')); D.line((x, 4, x, 15), fill=rgb('#b57d48'))
for y in (6, 11): D.rectangle((0, y, 15, y+1), fill=rgb('#a06d40')); D.line((0, y+2, 15, y+2), fill=rgb('#4f3018'))
S['fence'] = im
im = new(); D = ImageDraw.Draw(im); D.rectangle((3, 2, 12, 14), fill=rgb('#4681b4')); D.rectangle((4, 3, 11, 12), fill=rgb('#a9f0ff')); D.rectangle((6, 5, 9, 10), fill=rgb('#ffffff')); D.rectangle((3, 13, 12, 14), fill=rgb('#5d667c')); D.rectangle((6, 0, 9, 1), fill=rgb('#9aa3b8')); S['lamp'] = outline(im)
im = new(); D = ImageDraw.Draw(im); D.rectangle((4, 10, 11, 14), fill=rgb('#b5562f')); D.rectangle((3, 9, 12, 10), fill=rgb('#d9774a')); D.line((7, 5, 7, 8), fill=rgb('#3f9a4a')); D.line((10, 6, 9, 8), fill=rgb('#3f9a4a'))
for x, y, c in ((7, 3, '#ff6a8a'), (11, 5, '#ffd23e'), (4, 6, '#b06ff0')):
    for a, b in ((0, -1), (1, 0), (-1, 0), (0, 1)): im.putpixel((x+a, y+b), rgb(c))
    im.putpixel((x, y), rgb('#fff6c8'))
S['pot'] = im
im = new(); D = ImageDraw.Draw(im); D.rectangle((0, 13, 15, 15), fill=rgb('#c93a48')); D.line((0, 13, 15, 13), fill=rgb('#ffd23e')); D.line((0, 15, 15, 15), fill=rgb('#8f1a2a')); S['carpet'] = im
# ---------------------------------------------------------------- things to carry
S['i_frost'] = recolor(old('i_diamond'), ['#1c3f8a', '#2f8fe0', '#6fe3ff', '#c9fbff', '#ffffff'], dark)
im = new(); D = ImageDraw.Draw(im); D.polygon([(5, 3), (10, 2), (13, 7), (11, 13), (5, 13), (2, 8)], fill=rgb('#ff9d2e')); D.polygon([(5, 4), (9, 3), (10, 6), (5, 8)], fill=rgb('#ffe08a')); D.polygon([(6, 12), (11, 12), (12, 8)], fill=rgb('#c4601a')); D.rectangle((7, 8, 8, 10), fill=rgb('#6b2f10')); S['i_amber'] = outline(im)
im = new(); D = ImageDraw.Draw(im); D.polygon([(4, 5), (8, 1), (12, 5), (13, 10), (9, 14), (4, 13), (2, 9)], fill=rgb('#7a1f1a')); D.polygon([(5, 6), (8, 3), (11, 6), (11, 10), (8, 12), (5, 11)], fill=rgb('#ff7a1a')); D.polygon([(7, 6), (9, 6), (9, 10), (7, 10)], fill=rgb('#fff3a0')); S['i_ember'] = outline(im)
im = new(); D = ImageDraw.Draw(im)
for k in range(4): D.arc((2+k, 3+k, 13-k, 12-k), 0, 340, fill=rgb('#e8ecf4' if k % 2 else '#b4bfd2'))
D.line((12, 10, 14, 14), fill=rgb('#e8ecf4')); S['string'] = im
im = new(); D = ImageDraw.Draw(im); D.rectangle((2, 4, 13, 12), fill=rgb('#d9cdb4')); D.rectangle((2, 4, 13, 5), fill=rgb('#f3ead8'))
for y in (7, 10): D.line((2, y, 13, y), fill=rgb('#b8a988'))
S['cloth'] = outline(im)
im = new(); D = ImageDraw.Draw(im); D.polygon([(1, 13), (5, 7), (8, 5), (11, 8), (14, 13)], fill=rgb('#4a4d5c')); R = random.Random(2)
for _ in range(16): x = R.randint(4, 11); im.putpixel((x, R.randint(9, 12)), rgb(R.choice(['#8b91a2', '#2b2d38'])))
S['gunpowder'] = outline(im)
bottle = lambda r: recolor(old('potion'), r, lambda p: lum(p) < 42 or abs(p[0]-p[2]) < 60 and p[0] < 245 or p[0] < 180)
def tint(im, f):
    im = im.copy(); px = im.load()
    for x in range(im.width):
        for y in range(im.height):
            p = px[x, y]
            if p[3]: px[x, y] = f(p)
    return im
red = lambda p: p[0] > 120 and p[0] - p[2] > 40 and p[0]-p[1] > 60
for n, k in (('swift', (.3, .75, 1)), ('glow', (1, .85, .25)), ('fireproof', (1, .5, .1)), ('tough', (.72, .74, .8))):
    S['p_'+n] = tint(old('potion'), lambda p: tuple(int(255*q*(.35+.65*p[0]/255)) for q in k)+(255,) if red(p) else p)
def bowl(c, top):
    im = new(); D = ImageDraw.Draw(im); D.pieslice((1, 2, 14, 14), 0, 180, fill=rgb('#8a5a34')); D.rectangle((1, 7, 14, 8), fill=rgb('#b57d48')); D.rectangle((3, 6, 12, 7), fill=rgb(c))
    for x, y in ((4, 5), (7, 4), (10, 5)): D.rectangle((x, y, x+1, y+1), fill=rgb(top))
    return outline(im)
S['soup'] = bowl('#d9b98a', '#46b8c9'); S['stew'] = bowl('#c9502e', '#6fbf4a')
im = new(); D = ImageDraw.Draw(im); D.pieslice((0, 2, 15, 17), 180, 360, fill=rgb('#e0a04a')); D.rectangle((1, 9, 14, 12), fill=rgb('#b87430')); D.line((3, 7, 12, 7), fill=rgb('#f6cf85'))
for x in (4, 7, 10): D.line((x, 4, x+1, 6), fill=rgb('#a8331f'))
S['pie'] = outline(im)
S['juice'] = tint(S['p_swift'], lambda p: p if p[2] < p[0]+20 or p[2] < 90 else (int(p[2]*.45), int(p[2]*.9), int(p[2]*.35), 255))
# ---------------------------------------------------------------- gear
MET = {2: ['#6b7288', '#97a0b6', '#c6cede', '#f4f7ff'], 3: ['#a8690f', '#e09a1c', '#ffc933', '#fff0a0'], 4: ['#177a94', '#26aec9', '#56dcf0', '#d3fbff'], 5: ['#7a1230', '#b81e44', '#ee4a68', '#ffc0cc']}
HELM = ['................', '................', '................', '....bcccdd......', '...bcccccddd....', '..bbcccccccdd...', '..bcccccccccd...', '..bccccccccccd..', '..bccaaaaaaaaa..', '..bcca..........', '..bcca..........', '..bbba..........', '...aa...........', '................', '................', '................']
BOOT = ['................', '................', '................', '..bccd...bccd...', '..bccd...bccd...', '..bccd...bccd...', '..bccd...bccd...', '..bcccd..bcccd..', '..bccccd.bccccd.', '..bccccd.bccccd.', '..aaaaaa.aaaaaa.', '................', '................', '................', '................', '................']
pal = lambda r: dict(zip('abcd', r))
for n in MET:
    S[f'helm{n}'] = outline(art(HELM, pal(MET[n]))); S[f'boots{n}'] = outline(art(BOOT, pal(MET[n])))
    # worn: small pieces that are laid over the walking figure, which is 14 wide and 22 high
    im = art(['...bcccc......', '..bcccccd.....', '..bccccccd....', '..bccccccd....', '..bcaaaaaa....', '..bca.........', '..bba.........'], pal(MET[n]), 14); S[f'w_helm{n}'] = im
S['armor5'] = recolor(old('armor2'), ['#7a1230', '#b81e44', '#ee4a68', '#ffc0cc'], dark)
for i in range(4):
    a, b = old(f'pl2_{i}'), old(f'pl0_{i}'); im = a.copy(); p, q = im.load(), b.load(); R4 = [rgb(c) for c in MET[5]]
    for x in range(14):
        for y in range(22):
            if p[x, y] != q[x, y] and p[x, y][3] and lum(p[x, y]) > 42: p[x, y] = R4[min(3, int(lum(p[x, y])/76))]
    S[f'pl5_{i}'] = im
S['minerhelm'] = outline(art(HELM, pal(['#a8690f', '#d98a1c', '#f2b52e', '#ffe28a']))); D = ImageDraw.Draw(S['minerhelm']); D.rectangle((10, 4, 13, 7), fill=rgb('#fffbd8'), outline=rgb('#5d667c'))
S['w_helm9'] = art(['...bcccc......', '..bcccccd.....', '..bcccccee....', '..bcccccee....', '..bcaaaaaa....'], {'a': '#a8690f', 'b': '#d98a1c', 'c': '#f2b52e', 'd': '#ffe28a', 'e': '#fffbd8'}, 14)
S['cloudboots'] = outline(art(BOOT[:3]+['..bccd...bccd...']*4+['w.bcccdw.bcccdw.', 'wwbccccdwbccccdw', '.wbccccdwbccccd.', '..wwwwww.wwwwww.']+BOOT[11:], {'b': '#5f9fe0', 'c': '#8fc8f5', 'd': '#d6efff', 'w': '#ffffff'}))
im = new(); D = ImageDraw.Draw(im); D.line((2, 13, 9, 6), fill=rgb('#c9a86a'), width=2); D.polygon([(8, 5), (11, 8), (14, 2)], fill=rgb('#c6cede')); D.line((8, 2, 11, 2), fill=rgb('#97a0b6')); D.line((14, 5, 14, 8), fill=rgb('#97a0b6')); D.arc((1, 9, 7, 15), 0, 360, fill=rgb('#8a5a34')); S['hook'] = outline(im)
S['hookhead'] = art(['g....', 'Ggg..', 'GGggg', 'Ggg..', 'g....'], WD)
im = new(); D = ImageDraw.Draw(im); D.rectangle((7, 11, 8, 15), fill=rgb('#c98a1c')); D.ellipse((3, 0, 12, 11), fill=rgb('#ffd23e')); D.ellipse((4, 1, 11, 10), fill=rgb('#7fd0f2')); D.line((6, 7, 9, 3), fill=rgb('#ffffff')); D.line((8, 8, 10, 5), fill=rgb('#d6f3ff')); S['mirror'] = outline(im)
im = new(); D = ImageDraw.Draw(im); D.arc((2, 1, 13, 14), 180, 360, fill=rgb('#d9303e'), width=4)
for x in (2, 10): D.rectangle((x, 7, x+3, 10), fill=rgb('#d9303e')); D.rectangle((x, 11, x+3, 13), fill=rgb('#e8ecf4'))
S['magnet'] = outline(im)
im = art(['................', '...gg....gg.....', '..glgg..gglg....', '..ggggggggggg...', '...gggddgggg....', '....gddddgg.....', '...gggddgggg....', '..ggggggggggg...', '..gggg.dgggg....', '...gg..dd.gg....', '.......dd.......', '........dd......', '........dd......', '.........d......'], {'g': '#4fbf4f', 'l': '#b8f5ae', 'd': '#2f7f3e'}, 16)
S['clover'] = outline(im)
im = new(); D = ImageDraw.Draw(im); D.polygon([(3, 13), (4, 7), (9, 2), (13, 1), (12, 6), (8, 10)], fill=rgb('#eef3fb')); D.line((2, 14, 11, 4), fill=rgb('#9fb4d4')); S['feather'] = outline(im)
im = new(); D = ImageDraw.Draw(im); D.ellipse((3, 4, 12, 14), fill=rgb('#e09a1c')); D.ellipse((5, 1, 10, 5), fill=rgb('#a8690f')); D.line((8, 5, 8, 13), fill=rgb('#7a4a0c')); D.rectangle((5, 7, 6, 9), fill=rgb('#56dcf0')); D.rectangle((10, 7, 10, 9), fill=rgb('#56dcf0'))
for y in (6, 9, 12): im.putpixel((2, y), rgb('#7a4a0c')); im.putpixel((13, y), rgb('#7a4a0c'))
S['scarab'] = outline(im)
im = new(); D = ImageDraw.Draw(im); D.arc((3, 0, 12, 9), 160, 20, fill=rgb('#ffd23e')); D.ellipse((4, 6, 11, 14), fill=rgb('#c98a1c')); D.polygon([(6, 12), (6, 9), (8, 7), (10, 10), (9, 12)], fill=rgb('#ff5a1a')); im.putpixel((8, 10), rgb('#fff3a0')); S['amulet'] = outline(im)
im = new(); D = ImageDraw.Draw(im); D.ellipse((1, 1, 14, 14), fill=rgb('#c98a1c')); D.ellipse((3, 3, 12, 12), fill=rgb('#f4f0e4')); D.polygon([(8, 3), (6, 8), (9, 8)], fill=rgb('#d9303e')); D.polygon([(7, 12), (6, 8), (9, 8)], fill=rgb('#3a4358')); S['compass'] = outline(im)
for n, c in (('icewand', ('#4681b4', '#ffffff', '#6fe3ff')), ('firestaff', ('#54262b', '#fff3a0', '#ff7a1a'))):
    im = new(); D = ImageDraw.Draw(im); D.line((2, 14, 10, 6), fill=rgb(c[0]), width=2); D.polygon([(8, 4), (12, 1), (15, 4), (12, 8)], fill=rgb(c[2])); D.rectangle((11, 3, 12, 5), fill=rgb(c[1])); S[n] = outline(im)
# ---------------------------------------------------------------- monsters: recolored to keep the same look
skin = lambda p: lum(p) < 48
for i, f in enumerate('ab'):
    S['sl3'+f] = recolor(old('sl0'+f), ['#3f7fc4', '#6fb4ea', '#9fd9f7', '#dff6ff'], lambda p: lum(p) < 50 or lum(p) > 225)
for i in range(4):
    z = old(f'zo{i}'); im = recolor(z, ['#8f7a4e', '#b8a070', '#d9c594', '#f0e2bb'], lambda p: lum(p) < 42 or p[0] > 180 and p[1] < 100); px = im.load()
    for y in range(2, 21, 3):
        for x in range(14):
            if px[x, y][3] and lum(px[x, y]) > 90: px[x, y] = rgb('#8f7a4e')
    S[f'mu{i}'] = im
    im = recolor(z, ['#9db4cf', '#c6d8ec', '#e4eef8', '#ffffff'], lambda p: lum(p) < 42 or p[0] > 180 and p[1] < 100); D = ImageDraw.Draw(im)
    S[f'ye{i}'] = im
SC = ['..........kk....', '.........koy....', '..........koo...', '............oo..', '.oo..........oo.', 'o..o...oooo..oo.', 'oo...oooooooooo.', '.oooooolololoo..', '..kooooooooooo..', '.....d.d.d.d....', '....d..d..d.d...']
SP = {'o': '#c4601a', 'l': '#f2a04a', 'd': '#7a3610', 'k': '#1b1226', 'y': '#fff3a0'}
S['sc1'] = outline(art(SC, SP, 16)); S['sc2'] = outline(art(SC[:9]+['....d.d.d.d.....', '....d..d.d..d...'], SP, 16))
for i in range(2):
    im = new(18, 16); D = ImageDraw.Draw(im); u = 2 if i else 7
    D.polygon([(6, 8), (0, u), (3, 10)], fill=rgb('#7a1f1a')); D.polygon([(11, 8), (17, u), (14, 10)], fill=rgb('#7a1f1a'))
    D.ellipse((5, 4, 12, 13), fill=rgb('#d9401a')); D.polygon([(5, 5), (4, 1), (7, 4)], fill=rgb('#ffd23e')); D.polygon([(12, 5), (13, 1), (10, 4)], fill=rgb('#ffd23e')); D.rectangle((6, 7, 7, 8), fill=rgb('#fff3a0')); D.rectangle((10, 7, 11, 8), fill=rgb('#fff3a0')); D.rectangle((7, 10, 10, 11), fill=rgb('#3a0d10'))
    S[f'im{i+1}'] = outline(im)
im = new(8, 8); D = ImageDraw.Draw(im); D.ellipse((0, 0, 7, 7), fill=rgb('#ff5a1a')); D.ellipse((2, 2, 5, 5), fill=rgb('#fff3a0')); S['fireball'] = im
im = new(8, 8); D = ImageDraw.Draw(im); D.polygon([(0, 4), (4, 1), (7, 4), (4, 7)], fill=rgb('#6fe3ff')); D.rectangle((3, 3, 5, 4), fill=rgb('#ffffff')); S['icebolt'] = im
# ---------------------------------------------------------------- animals, fish and fishing. All of them look to the right
def px(im, c, *pts):
    for x, y in pts:
        if 0 <= x < im.width and 0 <= y < im.height: im.putpixel((x, y), rgb(c))
def rect(D, c, *r): D.rectangle(r, fill=rgb(c))
def legs(im, xs, top, n, far, near, hoof, frame, w=2):
    """four legs: the far pair is darker, and frames 1 and 2 swing them to opposite sides"""
    D = ImageDraw.Draw(im); q = {0: (0, 0), 1: (1, -1), 2: (-1, 1)}[frame]
    for i, x in enumerate(xs):
        x += q[i % 2] if i < 2 else -q[i % 2]; c = far if i % 2 else near; lift = 1 if frame and (i+frame) % 2 else 0
        rect(D, c, x, top, x+w-1, top+n-1-lift); rect(D, hoof, x, top+n-1-lift, x+w-1, top+n-1-lift)
def cow(frame, graze=False):
    im = new(29, 20); D = ImageDraw.Draw(im); legs(im, (4, 7, 15, 18), 13, 6, '#b9a999', '#efe6da', '#4a3a34', frame)
    D.rounded_rectangle((3, 5, 20, 14), 2, fill=rgb('#efe6da')); rect(D, '#cfc0b0', 4, 13, 19, 14); rect(D, '#fffaf0', 5, 5, 18, 5)
    for p in ([(3, 6), (8, 5), (9, 9), (6, 11), (3, 10)], [(12, 5), (17, 5), (18, 8), (15, 10), (12, 8)], [(9, 12), (13, 12), (12, 14), (9, 14)]): D.polygon(p, fill=rgb('#7a4a2c'))
    px(im, '#945c38', (4, 6), (5, 6), (6, 6), (13, 6), (14, 6), (15, 6)); rect(D, '#e79a95', 8, 15, 11, 15)
    D.line((2, 6, 1, 12), fill=rgb('#cfc0b0')); px(im, '#5a3520', (1, 13), (1, 12))
    y = 7 if graze else 0; x = 1 if graze else 0
    D.polygon([(17, 6), (21, 3+y), (22, 9+y//2), (18, 11)], fill=rgb('#7a4a2c'))
    D.rounded_rectangle((19+x, 3+y, 25+x, 9+y), 1, fill=rgb('#7a4a2c')); rect(D, '#efe6da', 22+x, 3+y, 23+x, 6+y); rect(D, '#f0b3a6', 23+x, 7+y, 26+x, 9+y); px(im, '#a8605a', (25+x, 8+y)); px(im, '#1b1226', (22+x, 5+y)); px(im, '#945c38', (20+x, 3+y), (21+x, 3+y))
    px(im, '#5a3520', (18+x, 4+y), (17+x, 4+y), (18+x, 5+y)); px(im, '#f2e3bd', (20+x, 2+y), (20+x, 1+y), (23+x, 2+y), (24+x, 1+y))
    return outline(im)
def deer(frame, graze=False, cols=('#b5733c', '#cf8f54', '#8a5229')):
    b, l, d = cols; im = new(28, 27); D = ImageDraw.Draw(im); legs(im, (4, 8, 14, 18), 17, 9, d, b, '#33221a', frame)
    D.rounded_rectangle((4, 10, 19, 17), 2, fill=rgb(b)); rect(D, l, 6, 10, 17, 11); rect(D, '#ead2ac', 7, 17, 15, 17); px(im, '#f6e6c8', (7, 12), (10, 13), (13, 12), (8, 14), (15, 13)); rect(D, '#fff6e2', 3, 10, 4, 12); px(im, d, (3, 9), (4, 9))
    if graze:
        D.polygon([(16, 11), (19, 10), (23, 18), (21, 19)], fill=rgb(b)); rect(D, b, 20, 18, 24, 21); rect(D, l, 20, 18, 22, 18); rect(D, '#ead2ac', 24, 20, 25, 21); px(im, '#1b1226', (22, 19), (26, 21)); px(im, d, (19, 17), (18, 17)); D.line((21, 17, 25, 14), fill=rgb('#e6d3a8')); px(im, '#e6d3a8', (23, 14), (24, 13), (26, 15))
    else:
        D.polygon([(15, 12), (18, 6), (21, 7), (19, 14)], fill=rgb(b)); rect(D, '#ead2ac', 19, 10, 19, 12); rect(D, b, 18, 5, 23, 8); rect(D, l, 18, 5, 21, 5); rect(D, '#ead2ac', 22, 7, 24, 8); px(im, '#1b1226', (21, 6), (25, 7)); px(im, d, (17, 5), (16, 4))
        for a in ((19, 4, 18, 1), (18, 2, 16, 1), (21, 4, 23, 1), (22, 2, 25, 2)): D.line(a, fill=rgb('#e6d3a8'))
    return outline(im)
def rabbit(hop, c=('#a88763', '#c7a67e', '#7d6045')):
    b, l, d = c; im = new(15, 14); D = ImageDraw.Draw(im); y = 0 if hop else 1
    D.ellipse((2, 5+y, 9, 11+y), fill=rgb(b)); rect(D, l, 4, 5+y, 7, 6+y); D.ellipse((8, 3+y, 12, 8+y), fill=rgb(b)); px(im, l, (9, 3+y), (10, 3+y)); px(im, '#1b1226', (11, 5+y)); px(im, '#e79a95', (12, 6+y)); px(im, '#ffffff', (1, 8+y), (2, 7+y), (1, 7+y), (2, 8+y))
    if hop: D.line((9, 3, 6, 1), fill=rgb(b)); D.line((10, 2, 7, 1), fill=rgb('#e0a79a')); rect(D, d, 1, 11, 3, 11); rect(D, d, 9, 10, 11, 10)
    else: rect(D, b, 9, 1, 9, 4); rect(D, '#e0a79a', 10, 2, 10, 4); rect(D, d, 4, 12, 8, 12); rect(D, d, 9, 11, 10, 12)
    return outline(im)
def cat(frame, sit=False, c=('#e08a3c', '#f4b067', '#b5622a')):
    b, l, d = c; im = new(19, 15); D = ImageDraw.Draw(im)
    if sit:
        D.ellipse((4, 6, 11, 13), fill=rgb(b)); rect(D, b, 8, 7, 11, 13); rect(D, l, 10, 8, 11, 12); rect(D, '#fff6e2', 9, 13, 12, 13); D.line((2, 13, 6, 13), fill=rgb(b)); px(im, d, (1, 12), (6, 7), (5, 9), (6, 9), (5, 11)); x, y = 0, 1
    else:
        legs(im, (4, 6, 10, 12), 10, 4, d, b, '#fff6e2', frame, 1); D.rounded_rectangle((3, 6, 13, 10), 1, fill=rgb(b)); rect(D, l, 5, 6, 10, 6); rect(D, '#fff6e2', 6, 10, 10, 10); px(im, d, (5, 7), (7, 7), (9, 7), (5, 8), (7, 8), (9, 8)); D.line((2, 7, 1, 2), fill=rgb(b)); px(im, d, (1, 2), (1, 4)); px(im, b, (2, 1)); x, y = 3, 1
    D.rounded_rectangle((8+x, 2+y, 13+x, 7+y), 1, fill=rgb(b)); px(im, b, (8+x, 1+y), (13+x, 1+y)); px(im, '#f0b3a6', (9+x, 2+y), (12+x, 2+y)); px(im, d, (10+x, 2+y), (11+x, 2+y)); rect(D, '#fff6e2', 10+x, 6+y, 13+x, 7+y); px(im, '#2c6b3a', (10+x, 4+y), (13+x, 4+y)); px(im, '#e0726a', (12+x, 5+y))
    return outline(im)
def dog(frame, sit=False, c=('#c58b4f', '#dfae74', '#94602f')):
    b, l, d = c; im = new(23, 18); D = ImageDraw.Draw(im)
    if sit:
        D.polygon([(4, 15), (5, 10), (10, 5), (14, 6), (14, 15)], fill=rgb(b)); rect(D, '#fff2dc', 12, 9, 14, 13); rect(D, '#fff2dc', 12, 15, 15, 15); rect(D, d, 4, 15, 8, 15); D.line((3, 15, 1, 12), fill=rgb(b)); x, y = -2, 1
    else:
        legs(im, (4, 6, 12, 14), 12, 5, d, b, '#fff2dc', frame); D.rounded_rectangle((3, 7, 16, 12), 1, fill=rgb(b)); rect(D, l, 5, 7, 13, 7); rect(D, '#fff2dc', 7, 12, 12, 12); D.polygon([(5, 7), (10, 7), (10, 10), (6, 10)], fill=rgb(d)); D.line((3, 7, 1, 3), fill=rgb(b)); px(im, '#fff2dc', (1, 3), (1, 2)); x, y = 0, 1
    D.rounded_rectangle((13+x, 2+y, 18+x, 8+y), 1, fill=rgb(b)); rect(D, l, 14+x, 2+y, 16+x, 2+y); rect(D, '#fff2dc', 17+x, 5+y, 20+x, 7+y); px(im, '#1b1226', (20+x, 5+y), (17+x, 4+y)); rect(D, d, 12+x, 2+y, 13+x, 6+y); px(im, '#e0605a', (19+x, 8+y))
    return outline(im)
GREYC = ('#8b8f9c', '#b4b8c4', '#5f6372'); BLACKC = ('#3c3a4a', '#56546a', '#23212f')
for i in range(3):
    S[f'cow{i}'] = cow(i); S[f'deer{i}'] = deer(i); S[f'deers{i}'] = deer(i, cols=('#a79c94', '#cfc7c0', '#756a64'))
    S[f'cata{i}'] = cat(i); S[f'catb{i}'] = cat(i, c=GREYC); S[f'catc{i}'] = cat(i, c=BLACKC); S[f'doga{i}'] = dog(i); S[f'dogb{i}'] = dog(i, c=('#7a5038', '#9c6c4e', '#4c3022')); S[f'dogc{i}'] = dog(i, c=('#e9e2d6', '#fffaf0', '#8c8078'))
S['cow3'] = cow(0, True); S['deer3'] = deer(0, True); S['deers3'] = deer(0, True, ('#a79c94', '#cfc7c0', '#756a64'))
for k, c in (('a', ('#e08a3c', '#f4b067', '#b5622a')), ('b', GREYC), ('c', BLACKC)): S[f'cat{k}3'] = cat(0, True, c)
for k, c in (('a', ('#c58b4f', '#dfae74', '#94602f')), ('b', ('#7a5038', '#9c6c4e', '#4c3022')), ('c', ('#e9e2d6', '#fffaf0', '#8c8078'))): S[f'dog{k}3'] = dog(0, True, c)
for k, c in (('a', ('#a88763', '#c7a67e', '#7d6045')), ('b', ('#e4ecf4', '#ffffff', '#b9c6d6')), ('c', ('#d9b577', '#ecd09a', '#ab8446'))):
    for i in range(2): S[f'rab{k}{i}'] = rabbit(i, c)
def fish(c, big=0, flip=0):
    b, l, d = c; im = new(13+big, 8); D = ImageDraw.Draw(im); D.ellipse((3, 1, 11+big, 6), fill=rgb(b)); rect(D, l, 5, 5, 9+big, 5); rect(D, d, 5, 1, 8+big, 1); t = 1 if flip else 0
    D.polygon([(4, 4), (1, 1+t), (1, 6-t)], fill=rgb(d)); px(im, '#1b1226', (9+big, 3)); px(im, d, (7, 3), (6, 4))
    return outline(im)
FISH = (('#e07f4a', '#ffd9a0', '#b4502c'), ('#6fa8c9', '#dff0f6', '#3f7496'), ('#8aa65a', '#e6edb4', '#587338'))
for k, c in zip('abc', FISH):
    for i in range(2): S[f'fish{k}{i}'] = fish(c, 1 if k == 'b' else 0, i)
def bigfish(c):
    b, l, d = c; im = new(); D = ImageDraw.Draw(im); D.ellipse((4, 4, 14, 11), fill=rgb(b)); rect(D, l, 6, 9, 12, 10); rect(D, d, 7, 4, 11, 5); D.polygon([(5, 8), (1, 4), (1, 11)], fill=rgb(d)); px(im, '#1b1226', (12, 7)); px(im, d, (9, 7), (8, 8), (9, 9)); px(im, '#ffffff', (12, 6)); return outline(im)
S['fish'] = bigfish(FISH[1]); S['cookedfish'] = bigfish(('#c9853f', '#eebb72', '#8a5226'))
def steak(c, fat, mark):
    im = new(); D = ImageDraw.Draw(im); D.polygon([(2, 7), (5, 3), (11, 3), (14, 7), (12, 12), (6, 13), (3, 11)], fill=rgb(fat)); D.polygon([(4, 7), (6, 5), (11, 5), (12, 8), (11, 11), (6, 11)], fill=rgb(c)); rect(D, fat, 7, 7, 8, 8)
    for x in mark: D.line((x, 6, x-2, 10), fill=rgb('#54290f'))
    return outline(im)
S['meat'] = steak('#d2453f', '#f3c3b4', ()); S['steak'] = steak('#8f4f27', '#c68a50', (7, 10, 12))
S['feast'] = bowl('#a8572c', '#e8b04a'); im = new(); D = ImageDraw.Draw(im); D.polygon([(2, 3), (6, 4), (9, 2), (13, 4), (12, 8), (14, 12), (9, 11), (6, 14), (3, 12), (4, 8)], fill=rgb('#a5673a')); D.line((6, 6, 10, 6), fill=rgb('#c98a55')); D.line((5, 10, 9, 9), fill=rgb('#7d4a26')); S['leather'] = outline(im)
S['boots1'] = recolor(old('ironbar') if 'boots2' not in S else S['boots2'], ['#5a3520', '#7d4a26', '#a5673a', '#c98a55'], dark)
im = new(); D = ImageDraw.Draw(im); D.line((2, 14, 12, 3), fill=rgb('#8a5a34')); D.line((3, 14, 13, 3), fill=rgb('#b57d48')); rect(D, '#5b3a22', 2, 12, 4, 14); px(im, '#aab3c2', (5, 11), (6, 11), (6, 12)); im = outline(im); D = ImageDraw.Draw(im); D.line((14, 3, 14, 11), fill=rgb('#dfe8f0')); px(im, '#c8322f', (14, 12)); px(im, '#ffffff', (14, 13)); S['rod'] = im
def bucket(water):
    im = new(); D = ImageDraw.Draw(im); D.arc((3, 0, 12, 10), 180, 360, fill=rgb('#6b7690')); D.polygon([(2, 5), (13, 5), (11, 14), (4, 14)], fill=rgb('#8d97a8')); D.line((4, 7, 5, 13), fill=rgb('#c2cad8')); D.line((11, 7, 10, 13), fill=rgb('#5f6a7d')); rect(D, '#4aa3e0' if water else '#3a4358', 3, 5, 12, 6)
    if water: px(im, '#c9eefc', (4, 5), (5, 5), (9, 5))
    return outline(im)
S['bucket'] = bucket(0); S['waterbucket'] = bucket(1)
S['bobber'] = art(['.kk..', 'krrk.', 'krrk.', 'kwwk.', '.kk..'], {'k': '#26150c', 'r': '#d9303e', 'w': '#fff6e2'})
S['heart'] = art(['.k.k.', 'krkrk', 'krrrk', '.krk.', '..k..'], {'k': '#4a1014', 'r': '#ff5468'})
S['bubble'] = art(['.bb.', 'bw.b', 'b..b', '.bb.'], {'b': '#bfe6fb', 'w': '#ffffff'})
for k, o, y in (('a', '#ff9d3c', '#ffd98a'), ('b', '#5aa8f0', '#c4e4ff')):
    for i in range(2): S[f'fly{k}{i}'] = art([['oo.oo', 'oykyo', 'ookoo', '.o.o.'], ['.o.o.', '.oko.', '.yky.', '..k..']][i], {'o': o, 'y': y, 'k': '#2a1a2a'})
# ---------------------------------------------------------------- axes, flowers and water caves
AXE = ['.....kk.........', '....kHLkkkk.....', '...kHLLLwwk.....', '..kHLLLLwwk.....', '..kHLLLLwwk.....', '.kHLLLLDwwk.....', '.kHLLLDDwwk.....', '.kLLLDDkwwk.....', '..kkDDkkwwk.....', '....kk.kwwk.....', '.......kwwk.....', '.......kwwk.....', '.......kwwk.....', '.......kwwk.....', '.......kwwk.....', '........kk......']
for i, c in enumerate((('#d8a468', '#b5793f', '#87552b'), ('#b9bccb', '#9a9eae', '#6b6f80'), ('#ffffff', '#e4ebf5', '#98a3b8'), ('#ffeb8a', '#ffcb2e', '#c98a10'), ('#d0fbff', '#68eefc', '#2fa9c9'), ('#ff9aa8', '#ff5068', '#b01c38'))):
    S[f'axe{i+1}'] = art(AXE, {'k': '#181220', 'w': '#8a5b37', 'H': c[0], 'L': c[1], 'D': c[2]}, 16).transpose(Image.FLIP_LEFT_RIGHT)
def bloom(head, pal, stem=9, leaf='#3f9a3a'):
    """a flower on a 16 pixel high picture: a stem with two leaves and the petals written as text"""
    im = new(); D = ImageDraw.Draw(im); w = max(map(len, head)); y = 15-stem-len(head)+1; D.line((8, y+len(head), 8, 15), fill=rgb(leaf)); px(im, '#67c552', (7, 13), (6, 12), (9, 12), (10, 11)); im.alpha_composite(art(head, pal), (8-w//2, y)); return im
S['rose'] = bloom(['.rrr.', 'rdrrr', 'rrdrr', '.rdr.', '..g..'], {'r': '#f0384c', 'd': '#a81830', 'g': '#3f9a3a'}, 8)
S['daisy'] = bloom(['.w.w.', 'wwyww', '.yoy.', 'wwyww', '.w.w.'], {'w': '#ffffff', 'y': '#ffd23e', 'o': '#e8982a'}, 6)
S['tulip'] = bloom(['o.o.o', 'ooyoo', 'ooooo', '.ooo.'], {'o': '#ff9a2e', 'y': '#ffd98a'}, 8)
S['bluebell'] = bloom(['..bb.', '.bbbb', 'bb.bl', 'bl.b.', 'b....'], {'b': '#5b6ff0', 'l': '#a9b6ff'}, 8)
S['sunflower'] = bloom(['..y.y..', '.yyyyy.', 'yybbbyy', '.ybcby.', 'yybbbyy', '.yyyyy.', '..y.y..'], {'y': '#ffd02e', 'b': '#7a4a22', 'c': '#a5673a'}, 8)
S['snowdrop'] = bloom(['.ll..', 'lwwl.', 'www..', 'w.w..'], {'w': '#ffffff', 'l': '#b7a6ff'}, 7, '#5f9a6a')
S['desertrose'] = bloom(['p.p.p', 'ppmpp', '.pmp.', 'ppppp'], {'p': '#ff6fb5', 'm': '#ffe08a'}, 4, '#8a9a4a')
FC = ['.r.w.o.b.', 'rrgwgogbb', 'grgggggbg', '.ggggggg.']; FP = {'r': '#f0384c', 'w': '#ffffff', 'o': '#ff9a2e', 'b': '#7b8cff', 'g': '#4faf45'}
S['w_helm8'] = art(['...r.w.o......', '..rgwgogb.....', '..ggggggb.....'], FP, 14)
im = new(); D = ImageDraw.Draw(im); D.ellipse((1, 4, 14, 12), fill=rgb('#3f9a3a')); D.ellipse((3, 6, 12, 10), fill=(0, 0, 0, 0))
for x, y, c in ((3, 4, '#f0384c'), (7, 3, '#ffffff'), (11, 4, '#ff9a2e'), (13, 8, '#7b8cff'), (10, 11, '#ff6fb5'), (6, 11, '#ffd02e'), (2, 9, '#ffffff')): D.rectangle((x-1, y-1, x+1, y+1), fill=rgb(c)); px(im, '#ffe08a', (x, y))
S['flowercrown'] = outline(im)
im = new(); D = ImageDraw.Draw(im); D.line((8, 2, 4, 8), fill=rgb('#4f9a3a')); D.line((8, 2, 11, 8), fill=rgb('#4f9a3a')); D.ellipse((1, 7, 7, 13), fill=rgb('#d9233f')); D.ellipse((8, 8, 14, 14), fill=rgb('#d9233f')); px(im, '#ff9aa8', (3, 9), (10, 10)); D.polygon([(8, 2), (13, 1), (11, 4)], fill=rgb('#67c552')); S['cherry'] = outline(im)
S['aqua'] = gems(recolor(old('deep0'), ['#1d3350', '#264563', '#305878', '#3b6a8b']), ('#e9fffb', '#5ff0dc', '#1ea8b4'), 1)
S['i_aqua'] = recolor(old('i_diamond'), ['#0f5a6a', '#1ea8b4', '#5ff0dc', '#b6fff2', '#ffffff'], dark)
S['aquabrick'] = bricks(('#3aa6b8', '#7fe0e0', '#24788c', '#174f62'), 9)
S['flippers'] = outline(art(['', '', '..yyy....yyy...', '..yoy....yoy...', '..yyy....yyy...', '..yyyy...yyyy..', '..yoyyy..yoyyy.', '..yyoyy..yyoyy.', '..yyyoy..yyyoy.', '..ooooo..ooooo.', '', ''], {'y': '#ffc62e', 'o': '#d98a1c'}, 16))
im = new(); D = ImageDraw.Draw(im); D.ellipse((1, 1, 14, 13), fill=rgb('#d99a2b')); D.arc((2, 2, 13, 12), 180, 300, fill=rgb('#ffe08a')); D.rectangle((3, 12, 12, 14), fill=rgb('#a8690f')); D.ellipse((5, 4, 13, 11), fill=rgb('#5d4a1c')); D.ellipse((6, 5, 12, 10), fill=rgb('#8fdcf5')); px(im, '#ffffff', (7, 6), (8, 6), (7, 7)); px(im, '#ffe08a', (3, 13), (7, 13), (11, 13)); S['divehelm'] = outline(im)
S['w_helm7'] = art(['...bcccc......', '..bccccccd....', '..bcckkkkd....', '..bcckwakk....', '..bcckaakk....', '..bcckkkkd....', '..bbbccccd....', '..aaaaaaaa....'], {'a': '#a8690f', 'b': '#c98a1c', 'c': '#e8ad38', 'd': '#ffe08a', 'k': '#5d4a1c', 'w': '#ffffff'}, 14)
for x, y in ((6, 4), (7, 4), (7, 3)): S['w_helm7'].putpixel((x, y), (143, 220, 245, 255))
# plants that grow under water: they are only a decoration
for i in range(2):
    im = new()
    for x, h, c in ((4, 9, '#2f9a5f'), (8, 13, '#3fb870'), (11, 7, '#2f9a5f')):
        for k in range(h): d = round(math.sin(k*.7+i*2+x)*1.1); px(im, c, (x+d, 15-k), (x+d+1, 15-k)); k % 3 or px(im, '#7fe0a0', (x+d, 15-k))
    S[f'weed{i}'] = im
CORAL = ['..c...c....c....', '.cc.c.cc..cc.c..', '..ccc..c..c.cc..', '...cc..cc.ccc...', '....ccccccc.....', '......ccc.......', '......cc........', '.....cccc.......']
for k, c, l in (('a', '#ff6f8f', '#ffc0cc'), ('b', '#ff9f4a', '#ffdca0'), ('c', '#b07cff', '#e0c8ff')):
    im = new(); q = art(CORAL, {'c': c}, 16); im.alpha_composite(q, (0, 8))
    for x in range(16):
        for y in range(16):
            if im.getpixel((x, y))[3] and (y == 0 or not im.getpixel((x, y-1))[3]): im.putpixel((x, y), rgb(l))
    S['coral'+k] = im
for i in range(2): S[f'fishd{i}'] = fish(('#4fe0e8', '#e9fffb', '#1e8fb4'), 0, i)
# ---------------------------------------------------------------- HUD: wood, leather, paper and brass, drawn at a third of their size on the screen
WO = dict(k=rgb('#26150c'), d=rgb('#5a3519'), m=rgb('#855226'), l=rgb('#a86d35'), h=rgb('#c98d4c'), n=rgb('#3d2310'))
def wood(w, h, seed, nails=True, tone=0, rough=True):
    """a board with an uneven outline, grain and a nail in each corner"""
    R = random.Random(seed); im = new(w, h); px = im.load()
    c = WO if not tone else dict(WO, d=rgb(tone[0]), m=rgb(tone[1]), l=rgb(tone[2]), h=rgb(tone[3]))
    top = [0]*w; bot = [h-1]*w
    if rough:
        for a, s in ((top, 1), (bot, -1)):
            x = 3
            while x < w-4:
                n = R.randint(2, 6)
                if R.random() < .45:
                    for i in range(x, min(w-3, x+n)): a[i] += s
                x += n+1
    for x in range(w):
        for y in range(top[x], bot[x]+1):
            e = y in (top[x], bot[x]) or x in (0, w-1)
            px[x, y] = c['k'] if e else c['h'] if y == top[x]+1 else c['d'] if y >= bot[x]-1 else c['m']
    for x, y in ((0, 0), (w-1, 0), (0, h-1), (w-1, h-1)): px[x, y] = (0, 0, 0, 0)
    for y in range(3, h-3, 3):
        x = R.randint(1, 4)
        while x < w-3:
            n = R.randint(3, 10); col = R.choice([c['d'], c['l'], c['l']])
            for i in range(x, min(w-2, x+n)): px[i, y+(1 if i-x > n*.6 else 0)] = col
            x += n+R.randint(2, 6)
    if nails:
        for x in (3, w-4):
            for y in ((3, h-4) if h > 16 else (h//2,)): px[x, y] = rgb('#d9dde6'); px[x, y+1] = c['k']
    return im
def paper(w, h, seed):
    R = random.Random(seed); im = new(w, h); px = im.load(); base = rgb('#ecd8a6')
    def jag(n):
        o = []
        while len(o) < n: o += [R.choice([0, 0, 1, 1, 2])]*R.randint(2, 6)
        return o[:n]
    t, b, l, r = jag(w), jag(w), jag(h), jag(h)
    for x in range(w):
        for y in range(h):
            if x < l[y] or x > w-1-r[y] or y < t[x] or y > h-1-b[x]: continue
            px[x, y] = base
    o = im.copy(); q = o.load()
    for x in range(w):
        for y in range(h):
            if not px[x, y][3]: continue
            near = [(x+a, y+z) for a, z in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            if any(not (0 <= a < w and 0 <= z < h) or not px[a, z][3] for a, z in near): q[x, y] = rgb('#8a6434')
            elif any(not (0 <= a < w and 0 <= z < h) or not px[a, z][3] for a, z in [(x+2, y), (x-2, y), (x, y+2), (x, y-2)]): q[x, y] = rgb('#d6ba7e')
    return o
S['u_wood'] = wood(54, 26, 21); S['u_small'] = wood(40, 14, 5, False); S['u_btn'] = wood(54, 17, 9); S['u_btng'] = wood(54, 17, 12, True, ('#2f5a2a', '#4a8038', '#5f9a48', '#8cc069'))
S['u_paper'] = paper(54, 36, 3); S['u_note'] = paper(40, 16, 8)
# a strap of leather with stitches, for the belt, and the cover of the book
def leather(w, h, seed, cols=('#2a150b', '#5b2f17', '#774022', '#945531'), edge=3):
    R = random.Random(seed); k, d, m, l = map(rgb, cols); im = Image.new('RGBA', (w, h), m); D = ImageDraw.Draw(im)
    for _ in range(w*h//14): x, y = R.randrange(w), R.randrange(h); im.putpixel((x, y), R.choice([d, l, m]))
    D.rectangle((0, 0, w-1, h-1), outline=k); D.line((1, 1, w-2, 1), fill=l); D.line((1, h-2, w-2, h-2), fill=d)
    for x in range(edge+1, w-edge-1, 4):
        for y in (edge, h-1-edge): D.line((x, y, x+1, y), fill=rgb('#e3bd7c'))
    for y in range(edge+1, h-edge-1, 4):
        for x in (edge, w-1-edge): D.line((x, y, x, y+1), fill=rgb('#e3bd7c'))
    for x, y in ((0, 0), (w-1, 0), (0, h-1), (w-1, h-1)): im.putpixel((x, y), (0, 0, 0, 0))
    return im
S['u_belt'] = leather(48, 26, 4); S['u_cover'] = leather(48, 48, 6, ('#2a150b', '#4a2413', '#61321a', '#7c4526'), 2)
# a pocket in the belt
im = new(20, 20); D = ImageDraw.Draw(im); D.rectangle((1, 1, 18, 18), fill=rgb('#3a1e10')); D.rectangle((2, 3, 17, 17), fill=rgb('#4b2917'))
D.line((1, 0, 18, 0), fill=rgb('#2a150b')); D.line((0, 1, 0, 18), fill=rgb('#2a150b')); D.line((19, 1, 19, 18), fill=rgb('#8a4e2b')); D.line((1, 19, 18, 19), fill=rgb('#a8683a'))
for x, y in ((4, 7), (12, 5), (8, 13), (15, 14), (5, 15)): D.line((x, y, x+1, y), fill=rgb('#543019'))
S['u_slot'] = im
# brass corners around the chosen pocket
im = new(24, 24)
for fx in (0, 1):
    for fy in (0, 1):
        for x, y, c in [(i, 0, '#3d2708') for i in range(1, 8)]+[(0, i, '#3d2708') for i in range(1, 8)]+[(i, 1, '#ffe08a') for i in range(1, 8)]+[(1, i, '#ffe08a') for i in range(1, 8)]+[(i, 2, '#d99a2b') for i in range(2, 7)]+[(2, i, '#d99a2b') for i in range(2, 7)]+[(i, 3, '#3d2708') for i in range(3, 7)]+[(3, i, '#3d2708') for i in range(3, 7)]+[(8, 1, '#3d2708'), (8, 2, '#3d2708'), (1, 8, '#3d2708'), (2, 8, '#3d2708')]:
            im.putpixel((23-x if fx else x, 23-y if fy else y), rgb(c))
S['u_sel'] = im
# an inked square on paper
R = random.Random(31); im = Image.new('RGBA', (20, 20), rgb('#dcc38a')); D = ImageDraw.Draw(im)
for i in range(20):
    for x, y in ((i, 0), (i, 19), (0, i), (19, i)):
        im.putpixel((x, y), rgb(R.choice(['#7a5429', '#7a5429', '#96703f'])))
D.line((1, 1, 18, 1), fill=rgb('#c6a96c')); D.line((1, 1, 1, 18), fill=rgb('#c6a96c'))
for x, y in ((0, 0), (19, 0), (0, 19), (19, 19)): im.putpixel((x, y), (0, 0, 0, 0))
S['u_ink'] = im
im = recolor(S['u_ink'], ['#a5401f', '#c9703a', '#e0b878', '#f4dfa8']); S['u_inkhot'] = im
# a wooden key cap
im = new(13, 14); D = ImageDraw.Draw(im); D.rectangle((0, 1, 12, 12), fill=rgb('#26150c')); D.rectangle((1, 0, 11, 13), fill=rgb('#26150c')); D.rectangle((1, 1, 11, 11), fill=rgb('#f2e3bd')); D.line((1, 11, 11, 11), fill=rgb('#b99a62')); D.line((1, 12, 11, 12), fill=rgb('#8a6434')); S['u_key'] = im
HEART = ['..kkk...kkk..', '.kaabk.kbbbk.', 'kaaabbkbbbbck', 'kaabbbbbbbbck', 'kabbbbbbbbcck', 'kbbbbbbbbbcck', '.kbbbbbbbcck.', '..kbbbbbcck..', '...kbbbcck...', '....kbcck....', '.....kck.....', '......k......']
HE = {'k': '#2b0d10', 'a': '#ff9d8c', 'b': '#dd3a35', 'c': '#9c1f2b'}; EM = {'k': '#2b0d10', 'a': '#4a2c1c', 'b': '#3d2315', 'c': '#331c10'}
S['u_h2'] = art(HEART, HE); S['u_h0'] = art(HEART, EM); im = S['u_h0'].copy(); im.paste(S['u_h2'].crop((0, 0, 6, 12)), (0, 0)); D = ImageDraw.Draw(im)
for y in range(3, 10): im.putpixel((6-(y % 2), y), rgb('#2b0d10'))
S['u_h1'] = im
im = new(19, 21); D = ImageDraw.Draw(im)
pts = [(0, 1), (9, 0), (18, 1), (18, 11), (14, 17), (9, 20), (4, 17), (0, 11)]
D.polygon(pts, fill=rgb('#1f2530')); D.polygon([(1, 2), (9, 1), (17, 2), (17, 11), (13, 16), (9, 19), (5, 16), (1, 11)], fill=rgb('#8d97a8')); D.polygon([(3, 4), (9, 3), (15, 4), (15, 10), (12, 15), (9, 17), (6, 15), (3, 10)], fill=rgb('#55617a')); D.line((1, 2, 9, 1), fill=rgb('#dfe5ee')); D.line((1, 2, 1, 11), fill=rgb('#c2cad8'))
for x, y in ((2, 3), (16, 3), (9, 18)): im.putpixel((x, y), rgb('#ffe08a'))
S['u_shield'] = im
im = new(6, 12); D = ImageDraw.Draw(im)
for y in (0, 6): D.rectangle((1, y, 4, y+4), outline=rgb('#39404e')); D.line((1, y, 1, y+4), fill=rgb('#8d97a8')); D.line((2, y+5, 3, y+5), fill=rgb('#5f6a7d')); D.line((2, y, 3, y), fill=rgb('#aab3c2'))
S['u_chain'] = im
im = new(9, 11); D = ImageDraw.Draw(im); D.ellipse((1, 0, 7, 6), fill=rgb('#c8322f'), outline=rgb('#4a1014')); D.rectangle((3, 1, 4, 2), fill=rgb('#ff9d8c')); D.line((4, 7, 4, 10), fill=rgb('#39404e')); S['u_pin'] = im
PACK = ['.......kkkkkk.......', '......kLllllLk......', '.....kLkkkkkkLk.....', '..kkkkkkkkkkkkkkkk..', '.kmllllllllllllllmk.', 'kmllmmmmmmmmmmmmllmk', 'kmlmmmmmmmmmmmmmmlmk', 'kmmmmmmmmmmmmmmmmmmk', 'kdmmmmmmmmmmmmmmmmdk', 'kddmmmmmmyymmmmmmddk', '.kddddddkyykdddddkk.', '.kmkkkkkkyokkkkkkmk.', 'kkmmmmmmmkkmmmmmmmkk', 'kmkmmmmmmmmmmmmmmkmk', 'kmkmssssssssssssmkmk', 'kdkmsmmmmmmmmmmsmkdk', 'kdkmmmmmmmmmmmmmmkdk', 'kkkdmmmmmmmmmmmmdkkk', '..kddddddddddddddk..', '...kkkkkkkkkkkkkk...']
S['u_pack'] = art(PACK, {'k': '#26150c', 'L': '#a8683a', 'l': '#b9783f', 'm': '#8f5329', 'd': '#67371b', 'y': '#ffe08a', 'o': '#d99a2b', 's': '#e3bd7c'}, 20)
im = new(23, 23); D = ImageDraw.Draw(im); D.ellipse((0, 0, 22, 22), fill=rgb('#3d2708')); D.ellipse((1, 1, 21, 21), fill=rgb('#d99a2b')); D.arc((1, 1, 21, 21), 170, 290, fill=rgb('#ffe08a')); D.ellipse((3, 3, 19, 19), fill=rgb('#3d2708')); D.ellipse((4, 4, 18, 18), fill=rgb('#f2e3bd'))
for x, y in ((11, 5), (11, 17), (5, 11), (17, 11)): im.putpixel((x, y), rgb('#8a6434'))
S['u_dial'] = im
# the window in which the sun and the moon pass: the middle is see-through
im = new(56, 32); D = ImageDraw.Draw(im); D.ellipse((0, 0, 55, 55), fill=rgb('#26150c')); D.ellipse((1, 1, 54, 54), fill=rgb('#a86d35')); D.arc((1, 1, 54, 54), 185, 300, fill=rgb('#d9a260')); D.ellipse((3, 3, 52, 52), fill=rgb('#6b4020')); D.ellipse((4, 4, 51, 51), fill=rgb('#26150c')); D.ellipse((5, 5, 50, 50), fill=(0, 0, 0, 0)); im = im.crop((0, 0, 56, 32)); D = ImageDraw.Draw(im); D.rectangle((0, 28, 55, 31), fill=(0, 0, 0, 0))
for a in (20, 55, 90, 125, 160):
    x, y = 27.5+26*math.cos(math.radians(180+a)), 27.5+26*math.sin(math.radians(180+a)); im.putpixel((round(x), round(y)), rgb('#ffe08a'))
S['u_sky'] = im
S['u_arrow'] = art(['....kk', '..kkrk', 'kkrrrk', 'krrrrk', 'kkrrrk', '..kkrk', '....kk'], {'k': '#4a1014', 'r': '#c8322f'})
S['u_boss'] = wood(54, 15, 17, False, ('#1f3f7a', '#2f62b4', '#3f7fd6', '#8fc4ff'), False)
im = S['u_boss']; D = ImageDraw.Draw(im); D.rectangle((4, 4, 49, 10), fill=rgb('#1a0f12'))

# ---------------------------------------------------------------- people and camps
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import folk_art; folk_art.add(S, old, rgb, new, outline)

# ---------------------------------------------------------------- pack
pos, x, y, rowh = {}, 0, 0, 0
for n, im in S.items():
    if x+im.width > 256: x, y, rowh = 0, y+rowh+1, 0
    pos[n] = [x, y, im.width, im.height]; x += im.width+1; rowh = max(rowh, im.height)
sheet = new(256, y+rowh)
for n, im in S.items(): sheet.paste(im, tuple(pos[n][:2]))
b = io.BytesIO(); sheet.save(b, 'PNG', optimize=True)
line = '<script>const ATLAS2=%s,ATLAS2_IMG="data:image/png;base64,%s";</script>\n' % (json.dumps(pos, separators=(',', ':')), base64.b64encode(b.getvalue()).decode())
src = re.sub(r'<script>const ATLAS2=.*?</script>\n', '', src)
src = src.replace('<script>const ATLAS=', line.replace('\\', '\\\\') + '<script>const ATLAS=', 1)
open(F, 'w', encoding='utf-8').write(src)
print(len(S), 'pictures,', len(b.getvalue()), 'bytes')
if len(sys.argv) > 1:
    g = Image.new('RGBA', sheet.size, (90, 90, 110, 255)); g.alpha_composite(sheet); g.resize((sheet.width*5, sheet.height*5), 0).save(sys.argv[1])
