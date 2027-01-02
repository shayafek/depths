#!/usr/bin/env python3
"""Draws the third picture atlas (houses, rooms and furniture) and writes it into public/index.html as ATLAS3 and
ATLAS3_IMG. Run from the repository root: python3 tools/house-art.py [preview.png]"""
import base64, io, json, random, re, sys
from PIL import Image, ImageDraw

F = 'public/index.html'
K = '#1b1226'   # outlines
S = {}

def rgb(h, a=255): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4)) + (a,)
def new(w, h): return Image.new('RGBA', (w, h), (0, 0, 0, 0))
class Pen:
    """short names for drawing on a picture: box fills, line draws, dot sets single pixels"""
    def __init__(s, w, h): s.im = new(w, h); s.d = ImageDraw.Draw(s.im); s.w, s.h = w, h
    def box(s, x, y, w, h, c): s.d.rectangle((x, y, x+w-1, y+h-1), fill=rgb(c)); return s
    def hole(s, x, y, w, h): s.d.rectangle((x, y, x+w-1, y+h-1), fill=(0, 0, 0, 0)); return s
    def dot(s, c, *pts):
        for x, y in pts:
            if 0 <= x < s.w and 0 <= y < s.h: s.im.putpixel((x, y), rgb(c))
        return s
    def put(s, im, x, y): s.im.alpha_composite(im, (x, y)); return s
    def panel(s, x, y, w, h, c, l, d, k=K):
        """a raised plate: outline, light on top and left, dark below and right"""
        s.box(x, y, w, h, k).box(x+1, y+1, w-2, h-2, c).box(x+1, y+1, w-2, 1, l).box(x+1, y+1, 1, h-2, l).box(x+1, y+h-2, w-2, 1, d).box(x+w-2, y+1, 1, h-2, d); return s

def outline(im, c=K):
    o = im.copy(); s = im.load(); d = o.load()
    for x in range(im.width):
        for y in range(im.height):
            if not s[x, y][3] and any(0 <= x+a < im.width and 0 <= y+b < im.height and s[x+a, y+b][3] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): d[x, y] = rgb(c)
    return o

def grain(p, x, y, w, h, l, d, seed, n=None):
    R = random.Random(seed)
    for _ in range(n or w*h//40):
        a, b, m = R.randrange(x, x+w), R.randrange(y, y+h), R.randint(2, 6); p.box(a, b, min(m, x+w-a), 1, R.choice((l, d)))

WOOD = ('#8f5a31', '#b67a45', '#673c1e', '#4a2a15'); DARK = ('#6b4023', '#8a5630', '#4b2a16', '#341c0e')

# ---------------------------------------------------------------- the fronts of the houses
def shingles(p, rows, pal, seed):
    """rows: (y, left, right) for each row of roof tiles, five pixels high"""
    R = random.Random(seed); base, light, dark, deep = pal
    for i, (y, a, b) in enumerate(rows):
        p.box(a, y, b-a, 5, base); x = a-(i % 2)*4
        while x < b:
            c = R.choice((base, base, base, light, dark)); x0, x1 = max(a, x), min(b, x+7)
            if x1 > x0: p.box(x0, y, x1-x0, 4, c); p.box(x0, y, x1-x0, 1, light)
            if a <= x+7 < b: p.box(x+7, y, 1, 4, deep)
            x += 8
        p.box(a, y+4, b-a, 1, deep)

def door(tone, open_=0):
    """a round-topped front door with a stone frame, seen from the front. open_ 0 to 2"""
    b, l, d, k = tone; p = Pen(26, 37)
    # frame
    for y in range(37):
        inset = {0: 7, 1: 5, 2: 3, 3: 2, 4: 1, 5: 1}.get(y, 0); p.box(inset, y, 26-2*inset, 1, K)
    for y in range(1, 37):
        inset = {1: 7, 2: 5, 3: 3, 4: 2, 5: 2}.get(y, 1); p.box(inset, y, 26-2*inset, 1, '#8b8fa0')
    for y in range(2, 37):
        if y % 6 == 0: p.box(1, y, 3, 1, '#5d6174').box(22, y, 3, 1, '#5d6174')
        if y > 5: p.dot('#b3b7c6', (1, y)).dot('#5d6174', (24, y))
    p.box(8, 1, 10, 1, '#b3b7c6')
    # the opening
    for y in range(4, 37):
        inset = {4: 8, 5: 6, 6: 5}.get(y, 4); p.box(inset, y, 26-2*inset, 1, K)
    for y in range(5, 37):
        inset = {5: 8, 6: 6}.get(y, 5); p.box(inset, y, 26-2*inset, 1, '#3a1d12' if open_ else b)
    if open_:   # warm light from inside
        for y in range(8, 37): p.box(6, y, 14, 1, '#ffcf7a' if y < 30 else '#c98a45')
        p.box(6, 30, 14, 1, '#7a4a26')
    w = (16, 9, 4)[open_]
    for y in range(5, 37):
        inset = 0 if open_ and y > 6 else {5: 3, 6: 1}.get(y, 0)
        for x in range(5+inset, min(5+w, 21-inset)):
            q = (x-5)*16//w; p.dot(k if q % 5 == 4 else l if q % 5 == 0 else b, (x, y))
    if w == 16:
        for y in (12, 29): p.box(5, y, 16, 2, '#3b3f4e').box(5, y, 16, 1, '#6e7488').dot('#aab0c2', (7, y), (18, y))
        p.box(10, 15, 6, 7, K).box(11, 16, 4, 5, '#ffdf8a').box(13, 16, 1, 5, '#6b4023').box(11, 18, 4, 1, '#6b4023')
        p.box(17, 22, 2, 3, '#ffd23e').dot('#a8690f', (18, 24))
    else: p.box(5+w, 6, 1, 31, K); p.dot('#ffd23e', (4+w, 22), (4+w, 23))
    return p.im

def window(shut, frame='#f0e2bf', w=22, h=22, box=True):
    """a window with shutters and a flower box. The glass itself is drawn here by day; the game lights it at night"""
    p = Pen(w+14, h+8); x = 7
    for s in (0, w+7): p.panel(s, 1, 7, h-1, *shut[:3]); [p.box(s+1, y, 5, 1, shut[2]) for y in range(4, h-1, 3)]
    p.box(x, 0, w, h, K).box(x+1, 1, w-2, h-2, frame).box(x+1, h-2, w-2, 1, '#b79d6c')
    p.box(x+3, 3, w-6, h-6, '#5f9fc4')
    for i in range(w-6):
        for j in range(h-6):
            if (i+j) % 11 in (2, 3, 4): p.dot('#a9dcf0', (x+3+i, 3+j))
            elif j < 2: p.dot('#3f7698', (x+3+i, 3+j))
    p.box(x+w//2-1, 3, 2, h-6, frame).box(x+3, h//2-1, w-6, 2, frame)
    if box:
        p.panel(x-1, h-1, w+2, 7, *WOOD[:3]); R = random.Random(w*7+len(shut[0]))
        for i in range(x, x+w, 2): p.dot('#3f9a3a', (i, h-2), (i+1, h-3), (i+1, h-2)).dot('#67bf4b', (i, h-3))
        for i in range(x+1, x+w-1, 4): c = R.choice(('#f0384c', '#ffd02e', '#ff8cc0', '#ffffff')); p.box(i, h-5, 2, 2, c)
    return p.im

def stones(p, x, y, w, h, seed, cols=('#84889a', '#a3a7b8', '#646879', '#454858')):
    R = random.Random(seed); b, l, d, k = cols; p.box(x, y, w, h, k); r = 0
    for yy in range(y, y+h, 6):
        a = x-(r % 2)*5-R.randint(0, 2); r += 1
        while a < x+w:
            n = R.randint(7, 12); x0, x1, y1 = max(x, a), min(x+w, a+n-1), min(y+h, yy+5)
            if x1-x0 > 1: p.box(x0, yy, x1-x0, y1-yy, R.choice((b, b, d if R.random() < .3 else b))).box(x0, yy, x1-x0, 1, l).box(x0, y1-1, x1-x0, 1, d)
            a += n

def cottage():
    """the player's house: 9 blocks wide, 8 high"""
    W, H = 160, 130; p = Pen(W, H); g = H   # 8 pixels of roof hang over on each side
    # plaster wall with beams
    p.box(12, 56, 136, 66, K).box(13, 57, 134, 65, '#ecd7a6'); R = random.Random(5)
    for _ in range(190): a, b = R.randrange(13, 146), R.randrange(66, 121); p.box(a, b, R.randint(1, 4), 1, R.choice(('#e0c790', '#f6e6bf', '#d8bd86')))
    p.box(13, 57, 134, 9, '#a98a5a').box(13, 66, 134, 2, '#cdb27e')      # shade under the roof
    for x in (13, 53, 101, 141): p.box(x-1, 57, 8, 65, K).box(x, 57, 6, 65, WOOD[0]).box(x, 57, 1, 65, WOOD[1]).box(x+5, 57, 1, 65, WOOD[2]); grain(p, x+1, 60, 4, 60, WOOD[1], WOOD[2], x, 12)
    for x in (13, 53, 101, 141): p.box(x, 57, 6, 8, DARK[2])
    p.box(13, 91, 134, 6, K).box(13, 92, 134, 4, WOOD[0]).box(13, 92, 134, 1, WOOD[1]).box(13, 95, 134, 1, WOOD[2])
    for x in (16, 56, 104, 144): p.dot('#3b2415', (x, 93), (x-1, 94))
    # stone base
    p.box(10, 117, 140, 13, K); stones(p, 11, 118, 138, 12, 9)
    # roof
    rows = [(14+i*5, 30-round(i*3.1), 130+round(i*3.1)) for i in range(10)]
    for y, a, b in rows: p.box(a-1, y, b-a+2, 6, K)
    p.box(28, 9, 104, 6, K)
    shingles(p, rows, ('#b8452f', '#d9684a', '#96321f', '#6a1f1b'), 4); p.box(29, 10, 102, 4, '#d9684a').box(29, 10, 102, 1, '#f09a72').box(29, 13, 102, 1, '#96321f')
    for x in range(37, 130, 9): p.box(x, 10, 1, 4, '#6a1f1b')
    y, a, b = rows[-1]; p.box(a-1, y+5, b-a+2, 5, K).box(a, y+5, b-a, 4, WOOD[0]).box(a, y+5, b-a, 1, WOOD[1]).box(a, y+8, b-a, 1, WOOD[2])
    # a gable with a round window above the door
    for i in range(25):
        hw = i+3; p.box(80-hw, 21+i, 2*hw, 1, K)
        if i > 2: p.box(80-hw+1, 21+i, 2*hw-2, 1, WOOD[1] if i < 99 else WOOD[0])
        if i > 6: p.box(80-hw+5, 21+i, 2*hw-10, 1, K)
        if i > 7: p.box(80-hw+6, 21+i, 2*hw-12, 1, '#ecd7a6')
    for i in range(25): hw = i+3; p.dot(WOOD[2], (80-hw+4, 21+i), (79+hw-4, 21+i)) if i > 5 else None
    p.box(53, 46, 54, 5, K).box(54, 46, 52, 4, WOOD[0]).box(54, 46, 52, 1, WOOD[1]).box(54, 49, 52, 1, WOOD[2])
    p.d.ellipse((73, 31, 86, 44), fill=rgb(K)); p.d.ellipse((74, 32, 85, 43), fill=rgb('#f0e2bf')); p.d.ellipse((76, 34, 83, 41), fill=rgb('#5f9fc4')); p.box(79, 34, 2, 8, '#f0e2bf').box(76, 37, 8, 2, '#f0e2bf').dot('#a9dcf0', (77, 36), (78, 35))
    # windows, door, lamp, step
    for x in (19, 107): p.put(window(('#3f7f78', '#62aaa0', '#2a5a58')), x-1, 69)
    # a small roof over the door
    p.box(58, 72, 44, 9, K); shingles(p, [(73, 61, 99)], ('#b8452f', '#d9684a', '#96321f', '#6a1f1b'), 8); p.box(59, 78, 42, 2, WOOD[1])
    p.put(door(('#4f7d4a', '#6fa564', '#3b6139', '#2c4a2c')), 67, 86)
    p.box(62, 123, 36, 7, K).box(63, 124, 34, 6, '#a3a7b8').box(63, 124, 34, 1, '#c6cad8').box(63, 128, 34, 2, '#646879').box(75, 124, 1, 4, '#646879').box(87, 124, 1, 4, '#646879')
    for x in (61, 96): p.box(x, 92, 4, 1, K).box(x, 93, 4, 7, K).box(x+1, 94, 2, 5, '#ffd873').dot('#fff6d0', (x+1, 95))
    # a barrel and a bush
    p.put(barrel(), 134, 110); p.put(bush(3), 0, 113)
    q = Pen(W, H+10); q.box(113, 2, 20, 44, K); stones(q, 114, 8, 18, 38, 3); q.panel(111, 2, 24, 7, '#84889a', '#a3a7b8', '#646879'); q.put(p.im, 0, 10)
    return q.im

def barrel():
    p = Pen(17, 20); p.box(1, 1, 15, 18, K).box(0, 4, 17, 12, K).box(2, 2, 13, 16, WOOD[0]).box(1, 5, 15, 10, WOOD[0])
    for x in (4, 8, 12): p.box(x, 2, 1, 16, WOOD[2]); p.box(x+1, 2, 1, 16, WOOD[1])
    for y in (4, 14): p.box(1, y, 15, 2, '#5d667c').box(1, y, 15, 1, '#9aa3b8')
    return p.im

def bush(seed):
    p = Pen(30, 17); R = random.Random(seed)
    for x, y, r in ((8, 11, 7), (16, 8, 8), (23, 12, 6)): p.d.ellipse((x-r, y-r, x+r, y+r), fill=rgb('#2f7a34'))
    for _ in range(60):
        x, y = R.randrange(2, 28), R.randrange(1, 16)
        if p.im.getpixel((x, y))[3]: p.dot(R.choice(('#4faf45', '#67bf4b', '#256028')), (x, y), (x+1, y)) if p.im.getpixel((min(29, x+1), y))[3] else None
    for x, y in ((7, 8), (14, 4), (19, 9), (24, 11), (11, 12)): p.box(x, y, 2, 2, '#ff8cc0').dot('#ffe3f0', (x, y))
    return outline(p.im)

def stonehouse():
    """the neighbour's house: stone below, a steep blue roof, a round window. 7 blocks wide"""
    W, H = 128, 128; p = Pen(W, H)
    p.box(18, 14, 16, 40, K); stones(p, 19, 18, 14, 36, 31); p.panel(16, 11, 20, 7, '#84889a', '#a3a7b8', '#646879')
    p.box(12, 58, 104, 70, K); stones(p, 13, 59, 102, 69, 12, ('#a59b8c', '#c2b9a8', '#857b6e', '#5b5349')); p.box(13, 59, 102, 8, '#5b5349')
    R = random.Random(2)     # ivy
    for x0, n in ((14, 30), (105, 22)):
        for i in range(n*3): a, b = x0+R.randint(-1, 8), 66+int(R.random()**1.6*n*1.6); p.box(a, b, 2, 2, R.choice(('#2f7a34', '#3f9a3a', '#4faf45', '#256028')))
    # a steep roof with a pointed front: the gable fills most of the front
    for i in range(54):
        hw = 6+round(i*1.06); p.box(64-hw-1, 8+i, 2*hw+2, 1, K)
    pal = ('#3d5f9a', '#5a83c4', '#2c4678', '#1d2e56')
    shingles(p, [(9+i*5, 64-(7+round(i*5.3)), 64+(7+round(i*5.3))) for i in range(10)], pal, 6)
    p.box(4, 59, 120, 6, K).box(5, 60, 118, 4, WOOD[0]).box(5, 60, 118, 1, WOOD[1]).box(5, 63, 118, 1, WOOD[2])
    for i in range(30):
        hw = i+2; p.box(64-hw, 27+i, 2*hw, 1, K)
        if 1 < i: p.box(64-hw+1, 27+i, 2*hw-2, 1, WOOD[1])
        if i > 5: p.box(64-hw+4, 27+i, 2*hw-8, 1, K)
        if i > 6: p.box(64-hw+5, 27+i, 2*hw-10, 1, '#e6d3b0')
    p.box(34, 56, 60, 4, K).box(35, 56, 58, 3, WOOD[0]).box(35, 56, 58, 1, WOOD[1])
    for x in (50, 76): p.box(x, 46, 2, 10, WOOD[0])
    p.d.ellipse((56, 39, 71, 54), fill=rgb(K)); p.d.ellipse((57, 40, 70, 53), fill=rgb(WOOD[0])); p.d.ellipse((59, 42, 68, 51), fill=rgb('#5f9fc4')); p.box(63, 42, 2, 10, WOOD[0]).box(59, 46, 10, 2, WOOD[0]).dot('#a9dcf0', (60, 45), (61, 44), (62, 43))
    p.put(window(('#8a3f5c', '#b4617e', '#642b43'), w=20), 75, 78)
    p.put(door(('#9a5a2c', '#c07c42', '#74401d', '#572f15')), 31, 84)
    p.box(26, 121, 36, 7, K).box(27, 122, 34, 6, '#a3a7b8').box(27, 122, 34, 1, '#c6cad8').box(27, 126, 34, 2, '#646879').box(39, 122, 1, 4, '#646879').box(51, 122, 1, 4, '#646879')
    p.box(60, 90, 4, 1, K).box(60, 91, 4, 7, K).box(61, 92, 2, 5, '#ffd873').dot('#fff6d0', (61, 93))
    p.put(bush(8), 84, 111)
    return p.im

TONES = {'own': ('#4f7d4a', '#6fa564', '#3b6139', '#2c4a2c'), 'stone': ('#9a5a2c', '#c07c42', '#74401d', '#572f15'), 'baker': ('#b8503f', '#d9745a', '#8f372c', '#6a2620'), 'book': ('#5a4a94', '#7d6cc0', '#423570', '#2e2452'),
         'snow': ('#3d6f9a', '#5f97c4', '#2c5278', '#1e3a58'), 'sand': ('#2f8f96', '#56b8b8', '#216a72', '#164c54'), 'mush': ('#8a5a34', '#b07c4c', '#664020', '#482b14')}

def plaster(p, x, y, w, h, seed, cols=('#ecd7a6', '#e0c790', '#f6e6bf', '#d8bd86')):
    p.box(x, y, w, h, cols[0]); R = random.Random(seed)
    for _ in range(w*h//45): a, b = R.randrange(x, x+w), R.randrange(y, y+h); p.box(a, b, min(R.randint(1, 4), x+w-a), 1, R.choice(cols[1:]))

def post(p, x, y, w, h, seed):
    p.box(x-1, y, w+2, h, K).box(x, y, w, h, WOOD[0]).box(x, y, 1, h, WOOD[1]).box(x+w-1, y, 1, h, WOOD[2]); grain(p, x+1, y+2, max(1, w-2), h-4, WOOD[1], WOOD[2], seed, h//6)

def rail(p, x, y, w, h=4): p.box(x-1, y-1, w+2, h+2, K).box(x, y, w, h, WOOD[0]).box(x, y, w, 1, WOOD[1]).box(x, y+h-1, w, 1, WOOD[2])

def steps(p, x, y): p.box(x, y, 36, 7, K).box(x+1, y+1, 34, 6, '#a3a7b8').box(x+1, y+1, 34, 1, '#c6cad8').box(x+1, y+5, 34, 2, '#646879').box(x+13, y+1, 1, 4, '#646879').box(x+25, y+1, 1, 4, '#646879')

def lamp(p, x, y): p.box(x, y, 4, 1, K).box(x, y+1, 4, 7, K).box(x+1, y+2, 2, 5, '#ffd873').dot('#fff6d0', (x+1, y+3))

def bread(p, x, y, kind):
    if kind == 0: p.box(x+1, y, 8, 5, K).box(x, y+1, 10, 3, K).box(x+1, y+1, 8, 3, '#d08a3e').box(x+2, y+1, 6, 1, '#f0b868').dot('#8f5420', (x+3, y+2), (x+5, y+2), (x+7, y+2))
    elif kind == 1: p.box(x, y, 7, 6, K).box(x+1, y+1, 5, 4, '#b86f2c').box(x+1, y+1, 5, 1, '#e3a250').dot('#fff0c0', (x+3, y+2))
    else: p.box(x, y+1, 7, 5, K).box(x+1, y+2, 5, 3, '#f4e6c4').box(x+1, y+2, 5, 1, '#ff8cc0').box(x+2, y, 3, 2, '#ff8cc0').dot('#c8322f', (x+3, y))

def bakery():
    """a shop window full of bread under a striped cloth. 8 blocks wide"""
    W, H = 144, 128; p = Pen(W, H)
    p.box(24, 2, 18, 40, K); stones(p, 25, 8, 16, 34, 71, ('#a8604a', '#c98068', '#84452f', '#5b2c20')); p.panel(22, 2, 22, 7, '#a8604a', '#c98068', '#84452f')
    p.box(12, 54, 120, 74, K); plaster(p, 13, 55, 118, 73, 21, ('#f2dfc0', '#e6cda4', '#fbeed6', '#dcc096')); p.box(13, 55, 118, 7, '#b39a72')
    for x in (13, 125): post(p, x, 55, 6, 62, x)
    p.box(10, 115, 124, 13, K); stones(p, 11, 116, 122, 12, 73, ('#a8604a', '#c98068', '#84452f', '#5b2c20'))
    rows = [(12+i*5, 34-round(i*3.5), 110+round(i*3.5)) for i in range(9)]
    for y, a, b in rows: p.box(a-1, y-1, b-a+2, 7, K)
    shingles(p, rows, ('#c9812f', '#e6a650', '#a3611e', '#6e3d14'), 22); p.box(33, 8, 78, 5, K).box(34, 9, 76, 3, '#e6a650').box(34, 9, 76, 1, '#ffd08a')
    rail(p, 6, 57, 132)
    # a round sign with a loaf
    p.d.ellipse((59, 20, 84, 45), fill=rgb(K)); p.d.ellipse((60, 21, 83, 44), fill=rgb(WOOD[0])); p.d.ellipse((62, 23, 81, 42), fill=rgb('#f7e8c4')); p.box(64, 29, 16, 9, K).box(65, 30, 14, 7, '#c9782e').box(66, 30, 12, 2, '#f0b868'); [p.box(x, 31, 1, 4, '#8f5420') for x in (68, 71, 74)]
    # the shop window with bread on two shelves
    p.box(66, 79, 54, 32, K).box(67, 80, 52, 30, '#f0e2bf').box(69, 82, 48, 26, '#6b4a3a').box(69, 82, 48, 3, '#4a3028')
    for y in (94, 106): p.box(69, y, 48, 2, WOOD[1])
    for i, x in enumerate((70, 82, 91, 101)): bread(p, x, 89 if i % 3 == 0 else 88, (0, 1, 2, 0)[i]); bread(p, x+2, 101 if i % 3 == 1 else 100, (1, 0, 1, 2)[i])
    p.box(92, 82, 2, 26, '#f0e2bf')
    for i, x in enumerate(range(62, 124, 8)):
        c, d = (('#d8473f', '#a93232'), ('#fff4e0', '#dccdb0'))[i % 2]; p.box(x, 68, 8, 12, K); p.box(x, 69, 8, 9, c).box(x, 76, 8, 2, d).box(x+1, 78, 6, 2, d)
    p.box(61, 67, 64, 2, K).box(62, 68, 62, 1, WOOD[1]).box(61, 68, 1, 10, K).box(124, 68, 1, 10, K)
    p.put(door(TONES['baker']), 28, 84); steps(p, 23, 121); lamp(p, 57, 92); p.put(barrel(), 114, 108)
    return p.im

def library():
    """narrow and high, two floors, with a pointed purple roof. 6 blocks wide"""
    W, H = 112, 158; p = Pen(W, H)
    p.box(11, 62, 90, 96, K); plaster(p, 12, 63, 88, 95, 31, ('#d9d3e4', '#c7bfd6', '#e9e4f0', '#b9b0cc')); p.box(12, 63, 88, 7, '#8f86a6')
    for x in (12, 94): post(p, x, 63, 6, 84, x)
    post(p, 53, 63, 5, 36, 5); rail(p, 12, 99, 88)
    for i in range(14): p.dot(WOOD[0], *[(19+i*2+a, 98-i*2-b) for a in range(3) for b in range(2)]) if i < 15 else None; p.dot(WOOD[0], *[(92-i*2-a, 98-i*2-b) for a in range(3) for b in range(2)])
    p.box(9, 145, 94, 13, K); stones(p, 10, 146, 92, 12, 33)
    rows = [(8+i*5, 56-(6+round(i*4.4)), 56+(6+round(i*4.4))) for i in range(11)]
    for y, a, b in rows: p.box(a-2, y-1, b-a+4, 7, K)
    shingles(p, rows, ('#6a559c', '#8c77c4', '#4e3d7a', '#352858'), 34); rail(p, 4, 63, 104)
    p.box(54, 1, 4, 8, K).box(53, 1, 6, 5, K).box(54, 0, 4, 7, K).box(54, 1, 4, 4, '#ffd23e').dot('#fff0a0', (55, 2))
    # a dormer with a round window
    for i in range(18):
        hw = i+3; p.box(56-hw, 27+i, 2*hw, 1, K)
        if i > 1: p.box(56-hw+1, 27+i, 2*hw-2, 1, WOOD[1])
        if i > 5: p.box(56-hw+4, 27+i, 2*hw-8, 1, '#d9d3e4')
    p.box(38, 45, 36, 14, K).box(39, 45, 34, 13, '#d9d3e4').box(39, 45, 2, 13, WOOD[0]).box(71, 45, 2, 13, WOOD[0]).box(39, 56, 34, 2, WOOD[0])
    p.d.ellipse((48, 39, 63, 54), fill=rgb(K)); p.d.ellipse((49, 40, 62, 53), fill=rgb('#f0e2bf')); p.d.ellipse((51, 42, 60, 51), fill=rgb('#5f9fc4')); p.box(55, 42, 2, 10, '#f0e2bf').box(51, 46, 10, 2, '#f0e2bf').dot('#a9dcf0', (52, 45), (53, 44), (54, 43))
    for x in (17, 59): p.put(window(('#6a559c', '#8c77c4', '#4e3d7a'), w=20, h=20), x, 71)
    # a hanging sign with a book
    p.box(62, 106, 30, 3, K).box(63, 107, 28, 1, WOOD[1]); p.box(67, 109, 1, 3, K).box(86, 109, 1, 3, K); p.panel(64, 111, 26, 17, *WOOD[:3]); p.box(68, 114, 18, 10, K).box(69, 115, 8, 8, '#f7e8c4').box(77, 115, 8, 8, '#f7e8c4').box(76, 115, 2, 8, '#c9b48a')
    for y in (117, 119, 121): p.box(70, y, 5, 1, '#8a7a9c').box(79, y, 5, 1, '#8a7a9c')
    p.put(door(TONES['book']), 27, 114); steps(p, 22, 151); lamp(p, 57, 122); p.put(bush(12), 72, 141)
    return p.im

def mushroom():
    """a house in a giant mushroom. 7 blocks wide"""
    W, H = 128, 132; p = Pen(W, H)
    # the stem is a little wider at the bottom
    for y in range(62, 132):
        t = (y-62)/70; a = round(30-10*t*t); p.box(a-1, y, 128-2*a+2, 1, K); p.box(a, y, 128-2*a, 1, '#f0e4cc').box(a, y, 5, 1, '#fff8e8').box(128-a-9, y, 9, 1, '#d6c4a4').box(128-a-4, y, 4, 1, '#bda888')
    R = random.Random(6)
    for _ in range(46): x, y = R.randrange(30, 92), R.randrange(72, 128); p.box(x, y, 1, R.randint(3, 9), R.choice(('#dfcfb2', '#fff8e8')))
    p.box(29, 64, 70, 8, '#a8946f').box(30, 72, 68, 2, '#cdbb98')
    # the cap
    for y in range(4, 66):
        t = (66-y)/62; hw = round(62*(1-t**2.3)**.5) if y < 58 else 62-(y-58)
        p.box(64-hw-1, y-1, 2*hw+2, 3, K)
    for y in range(5, 65):
        t = (66-y)/62; hw = round(61*(1-t**2.3)**.5) if y < 58 else 60-(y-58)
        for x in range(64-hw, 64+hw):
            u = (x-64)/max(1, hw); c = '#c8322f'
            if u < -.55 and y < 50 or y < 9+abs(u)*10: c = '#e25a4a'
            if u > .6 or y > 54: c = '#9c2230'
            p.im.putpixel((x, y), rgb(c))
    for x, y, a, b in ((40, 16, 11, 8), (74, 10, 9, 6), (16, 38, 9, 8), (58, 36, 12, 9), (92, 30, 10, 9), (108, 50, 6, 5), (36, 54, 7, 4), (84, 54, 8, 4)):
        p.d.ellipse((x-a, y-b, x+a, y+b), fill=rgb('#8f1f2c')); p.d.ellipse((x-a+1, y-b+1, x+a-1, y+b-1), fill=rgb('#fff4e4')); p.d.chord((x-a+1, y-b+1, x+a-1, y+b-1), 20, 130, fill=rgb('#e0cdb4'))
    for x in range(8, 121, 6): p.box(x, 62, 1, 3, '#6a1622')
    # a crooked stove pipe
    p.box(97, 4, 10, 16, K).box(98, 5, 8, 15, '#6e7488').box(98, 5, 2, 15, '#9aa3b8').box(95, 1, 14, 5, K).box(96, 2, 12, 3, '#8d97a8').box(96, 2, 12, 1, '#c2cad8')
    p.put(door(TONES['mush']), 31, 88); steps(p, 26, 125)
    p.d.ellipse((70, 82, 91, 103), fill=rgb(K)); p.d.ellipse((71, 83, 90, 102), fill=rgb(WOOD[1])); p.d.ellipse((74, 86, 87, 99), fill=rgb('#5f9fc4')); p.box(80, 86, 2, 14, WOOD[1]).box(74, 92, 14, 2, WOOD[1]).dot('#a9dcf0', (76, 90), (77, 89), (78, 88))
    p.panel(69, 104, 24, 6, *WOOD[:3])
    for x in range(70, 92, 3): p.box(x, 101, 2, 3, '#3f9a3a').dot(R.choice(('#ffd02e', '#7b8cff', '#ffffff')), (x, 100), (x+1, 100))
    for x, h, c in ((98, 12, '#46b8c9'), (106, 8, '#c8322f'), (10, 9, '#46b8c9')): p.box(x+2, 131-h, 4, h+1, K).box(x+3, 131-h, 2, h+1, '#f0e4cc').box(x-1, 128-h, 10, 5, K).box(x, 128-h, 8, 4, c).box(x+1, 127-h, 6, 1, c).dot('#ffffff', (x+2, 129-h), (x+5, 128-h))
    return p.im

def logs(p, x, y, w, h, seed, cols=('#96602f', '#b87f48', '#6e431f', '#3f2411')):
    b, l, d, k = cols
    for i, yy in enumerate(range(y, y+h, 8)):
        n = min(8, y+h-yy); p.box(x, yy, w, n, b).box(x, yy, w, 2, l)
        if n > 6: p.box(x, yy+5, w, 2, d).box(x, yy+7, w, 1, k)
        grain(p, x, yy+2, w, min(3, n), l, d, seed+i, w//14)

def cabin():
    """logs under a thick roof of snow. 8 blocks wide"""
    W, H = 144, 126; p = Pen(W, H)
    p.box(100, 4, 20, 40, K); stones(p, 101, 12, 18, 32, 81); p.box(98, 3, 24, 9, K).box(99, 6, 22, 5, '#84889a').box(99, 4, 22, 4, '#ffffff').box(99, 8, 22, 1, '#c6d8ec')
    p.box(13, 52, 118, 74, K); logs(p, 14, 54, 116, 62, 82); p.box(14, 54, 116, 7, '#4f3018')
    for x in (10, 126):      # the ends of the logs at the corners
        for y in range(54, 112, 8): p.box(x, y, 9, 8, K).box(x+1, y+1, 7, 6, '#d9a56a').box(x+2, y+2, 5, 4, '#b87f48').box(x+3, y+3, 3, 2, '#8a5a30')
    p.box(10, 114, 124, 12, K); stones(p, 11, 115, 122, 11, 83)
    for i in range(44):      # a wide front gable covered with snow
        hw = 8+round(i*1.42); p.box(72-hw-1, 8+i, 2*hw+2, 1, K)
        if i: p.box(72-hw, 8+i, 2*hw, 1, '#eef5fc')
    R = random.Random(84)
    for i in range(6, 44):
        hw = 8+round(i*1.42)-12; p.box(72-hw, 8+i, 2*hw, 1, K)
        if i > 7 and hw > 3: p.box(72-hw+1, 8+i, 2*hw-2, 1, WOOD[1]); p.box(72-hw+4, 8+i, max(0, 2*hw-8), 1, K) if hw > 5 else None; p.box(72-hw+5, 8+i, 2*hw-10, 1, '#96602f' if (i//4) % 2 else '#a86f3a') if hw > 6 else None
    for i in range(40):
        hw = 8+round(i*1.42)
        if R.random() < .5: p.box(72-hw+R.randint(2, 7), 8+i, R.randint(2, 4), 1, '#c6d8ec'); p.box(72+hw-R.randint(6, 11), 8+i, R.randint(2, 4), 1, '#c6d8ec')
    p.box(64, 5, 16, 4, K).box(65, 6, 14, 3, '#ffffff'); p.box(2, 50, 140, 7, K).box(3, 50, 138, 5, '#eef5fc').box(3, 54, 138, 2, '#c6d8ec')
    for x in range(5, 138, 5): n = R.randint(1, 6); p.box(x, 56, 3, n+1, K).box(x+1, 56, 1, n, '#c9eefc') if n > 2 else None
    p.put(window(('#b8383a', '#d65a50', '#8c2530'), w=18, h=16, box=False), 56, 30); p.box(62, 44, 20, 3, '#ffffff').box(62, 46, 20, 1, '#c6d8ec')
    p.put(window(('#b8383a', '#d65a50', '#8c2530'), box=False), 82, 72); p.box(88, 92, 24, 4, K).box(89, 92, 22, 2, '#ffffff').box(89, 94, 22, 1, '#c6d8ec')
    p.put(door(TONES['snow']), 31, 82); steps(p, 26, 119); p.box(27, 119, 34, 2, '#ffffff'); lamp(p, 60, 90)
    # firewood
    for r, n in ((0, 4), (1, 3), (2, 2)):
        for i in range(n): x, y = 98+i*9+r*4, 117-r*8; p.box(x+1, y, 7, 9, K).box(x, y+1, 9, 7, K).box(x+1, y+1, 7, 7, '#d9a56a').box(x+2, y+2, 5, 5, '#b87f48').box(x+4, y+4, 1, 1, '#6e431f')
    p.box(105, 99, 11, 2, '#ffffff')
    return p.im

def adobe():
    """clay walls with a flat roof, in two steps. 8 blocks wide"""
    W, H = 144, 120; p = Pen(W, H); C = ('#dca765', '#cf9852', '#ecc083', '#c48c48')
    def block(x, y, w, h, seed):
        p.box(x-1, y, w+2, h, K).box(x, y-1, w, 1, K); plaster(p, x, y, w, h, seed, C); p.box(x, y, 3, h, '#ecc083').box(x+w-5, y, 5, h, '#bd8442').box(x-2, y-4, w+4, 7, K).box(x-1, y-3, w+2, 5, '#ecc083').box(x-1, y-3, w+2, 1, '#ffdfa8').box(x-1, y+1, w+2, 1, '#b07a3a').box(x, y+3, w, 3, '#b07a3a')
    block(62, 14, 56, 52, 41); block(13, 50, 118, 70, 42)
    for x in range(20, 128, 13): p.box(x-1, 58, 7, 7, K).box(x, 59, 5, 5, WOOD[1]).box(x+1, 60, 3, 3, WOOD[0])
    for x in range(68, 114, 13): p.box(x-1, 21, 7, 7, K).box(x, 22, 5, 5, WOOD[1]).box(x+1, 23, 3, 3, WOOD[0])
    for x, y in ((100, 74), (52, 108), (22, 76), (70, 38)): p.box(x, y, 9, 4, '#b5713c').box(x+4, y, 1, 4, '#8f5428').box(x, y, 9, 1, '#d08f54')  # bare bricks
    def arch(x, y, w, h):
        p.box(x+2, y, w-4, 1, K).box(x+1, y+1, w-2, 1, K).box(x, y+2, w, h-2, K).box(x+3, y+1, w-6, 1, '#2f8f96').box(x+2, y+2, w-4, h-3, '#2f8f96').box(x+4, y+3, w-8, h-7, '#5f9fc4').box(x+w//2-1, y+3, 2, h-7, '#2f8f96').box(x+4, y+h//2, w-8, 2, '#2f8f96').dot('#a9dcf0', (x+5, y+7), (x+6, y+6), (x+7, y+5)).box(x-1, y+h-3, w+2, 4, K).box(x, y+h-2, w, 2, '#ecc083')
    arch(80, 32, 20, 20); arch(86, 82, 22, 24)
    # a striped cloth over the door
    for i, x in enumerate(range(26, 66, 8)):
        c, d = (('#2f9aa0', '#216a72'), ('#fff0cc', '#d9c49a'))[i % 2]; p.box(x, 69, 8, 12, K).box(x, 70, 8, 8, c).box(x, 76, 8, 2, d).box(x+1, 78, 6, 2, d)
    p.box(25, 68, 42, 2, K).box(26, 69, 40, 1, WOOD[1])
    p.put(door(TONES['sand']), 33, 82); steps(p, 28, 113); lamp(p, 62, 90)
    for x, y, w, h, c, l, d in ((112, 100, 15, 20, '#b8603c', '#dd8a5e', '#8f4528'), (124, 108, 12, 12, '#2f8f96', '#56b8b8', '#216a72')):
        p.box(x+1, y+3, w-2, h-3, K).box(x, y+6, w, h-9, K).box(x+3, y, w-6, 4, K).box(x+1, y+6, w-2, h-9, c).box(x+2, y+4, w-4, h-5, c).box(x+4, y+1, w-8, 3, l).box(x+2, y+6, 2, h-9, l).box(x+w-4, y+6, 2, h-9, d).box(x+1, y+h//2, w-2, 2, '#f7e8c4')
    p.box(9, 98, 8, 22, K).box(10, 99, 6, 21, '#3f9a4a').box(11, 99, 1, 21, '#5fbf5c').box(14, 99, 1, 21, '#2f7f3e').box(3, 104, 7, 4, K).box(3, 100, 4, 6, K).box(4, 101, 2, 6, '#3f9a4a').box(4, 105, 6, 2, '#3f9a4a').box(11, 97, 4, 2, '#ff6fb5')
    return p.im

# ---------------------------------------------------------------- the rooms. 16 pixels of frame on each side; windows stay see-through
def panels(p, w, trim):
    p.box(16, 100, w, 36, trim[0]); p.box(16, 99, w, 1, K).box(16, 100, w, 3, trim[1]).box(16, 103, w, 1, trim[3])
    for x in range(16, 16+w, 16): p.box(x, 104, 1, 28, trim[3]).box(x+1, 104, 1, 28, trim[1]).box(x+4, 108, 9, 20, trim[2]).box(x+5, 109, 8, 19, trim[0]).box(x+12, 109, 1, 19, trim[1]).box(x+5, 127, 8, 1, trim[1])
    p.box(16, 131, w, 5, trim[1]).box(16, 131, w, 1, trim[3]).box(16, 135, w, 1, trim[3])

def room(cols, wall, trim, floor, windows, doorx, tone, motif, seed, style=''):
    """cols is the inside width in blocks; the inside is always 8 blocks high"""
    w, h = cols*16, 128; p = Pen(w+32, h+32); R = random.Random(seed); b, l, d, m = wall
    p.box(0, 0, w+32, h+32, K)
    p.box(16, 16, w, h, b)
    for x in range(16, 16+w, 16): p.box(x, 16, 8, h, l)
    for x in range(16, 16+w, 16):       # a small pattern on the wallpaper
        for y in range(30, 100, 20):
            for a, c in motif: p.dot(m if c == 'm' else d, (x+4+a[0]-(0 if (y//20) % 2 else -8), y+a[1]))
    if style == 'logs': logs(p, 16, 16, w, 120, seed, wall)
    elif style == 'plain':
        plaster(p, 16, 16, w, 120, seed, wall); p.box(16, 104, w, 32, trim[0])
        for x in range(16, 16+w, 16): p.box(x, 104, 16, 2, trim[1]).box(x, 110, 16, 1, trim[3]); [p.box(x+i, 112+i, 16-2*i, 1, trim[1]).box(x+i, 126-i, 16-2*i, 1, trim[2]) for i in range(7)]
        p.box(16, 131, w, 5, trim[1]).box(16, 131, w, 1, trim[3]).box(16, 135, w, 1, trim[3])
    # wooden panels on the lower part
    else: panels(p, w, trim)
    # the floor: its top is seen a little from above, then its edge
    f = floor; p.box(16, 136, w, 8, f[1])
    for y in (136, 139, 142): p.box(16, y, w, 1, f[2])
    for i, y in enumerate((137, 140)):
        for x in range(16+i*17, 16+w, 34): p.box(x, y, 1, 2, f[3])
    p.box(16, 136, w, 1, f[3]); p.box(0, 144, w+32, 16, K).box(1, 144, w+30, 14, f[0]).box(1, 144, w+30, 2, '#e0ac6a' if f[0] == WOOD[0] else f[1]).box(1, 146, w+30, 1, f[3]).box(1, 156, w+30, 2, f[2])
    grain(p, 2, 148, w+28, 8, f[1], f[2], seed, (w+28)//5)
    for x in range(30, w+30, 46): p.box(x, 147, 1, 9, f[3]); p.dot('#2b1a12', (x-3, 150), (x+3, 150))
    # ceiling and posts
    def beam(x, y, ww, hh, seed2):
        p.box(x, y, ww, hh, K).box(x+1, y+1, ww-2, hh-2, DARK[0]).box(x+1, y+1, ww-2, 1, DARK[1]).box(x+1, y+hh-2, ww-2, 1, DARK[2])
        if ww > hh: grain(p, x+2, y+2, ww-4, hh-4, DARK[1], DARK[2], seed2, ww//5)
        else:
            p.box(x+1, y+1, 1, hh-2, DARK[1]).box(x+ww-2, y+1, 1, hh-2, DARK[2]); R2 = random.Random(seed2)
            for _ in range(hh//5): p.box(x+R2.randint(3, ww-4), y+R2.randrange(3, hh-9), 1, R2.randint(2, 6), R2.choice((DARK[1], DARK[2])))
    for y, a in ((23, '#00000060'), (24, 0), (25, 0)):
        for x in range(16, 16+w):
            q = p.im.getpixel((x, y)); p.im.putpixel((x, y), tuple(int(v*(.62 if y < 24 else .76 if y < 25 else .88)) for v in q[:3])+(255,))
    beam(0, 0, w+32, 17, seed+1)
    for x in range(40, w, 56): p.panel(x, 16, 9, 7, *DARK[:3])
    beam(0, 16, 17, 129, seed+2); beam(w+15, 16, 17, 129, seed+3)
    # windows with curtains
    for x, cur in windows:
        X = 16+x*16; p.box(X-3, 41, 38, 38, K).box(X-2, 42, 36, 36, WOOD[1]).box(X-2, 76, 36, 2, WOOD[2]).hole(X+1, 45, 30, 30); p.box(X+15, 45, 2, 30, WOOD[0]).box(X+1, 59, 30, 2, WOOD[0]); p.box(X-5, 78, 42, 4, K).box(X-4, 79, 40, 2, WOOD[1])
        p.box(X-8, 36, 48, 3, K).box(X-7, 37, 46, 1, '#ffd23e')
        for s in (0, 1):
            for i in range(11):
                x2 = X-6+i if not s else X+37-i; n = 43-(i*i)//9; c = cur[(i//2) % 3]; p.box(x2, 39, 1, n-3, c).dot(K, (x2, 36+n))
            q = X+5 if not s else X+26; p.box(q, 39, 1, 30, K)
            p.box(X-6 if not s else X+28, 66, 11, 2, '#ffd23e')
    X = 16+doorx*16; p.put(door(tone), X-5, 99); p.box(X-7, 138, 30, 5, K).box(X-6, 139, 28, 3, '#a3493a').box(X-4, 140, 24, 1, '#e0b36a')
    return p.im

DOT = [((0, 0), 'm'), ((1, 0), 'd'), ((0, 1), 'd'), ((-1, 0), 'd'), ((0, -1), 'd'), ((0, 3), 'd'), ((0, 4), 'd')]
LEAF = [((0, 0), 'm'), ((-1, -1), 'd'), ((1, -1), 'd'), ((-2, -2), 'd'), ((2, -2), 'd'), ((0, 1), 'd'), ((0, 2), 'd'), ((0, 3), 'd')]
RED = ('#b8383a', '#d65a50', '#8c2530'); BLUE = ('#3d5f9a', '#5a83c4', '#2c4678')
PLANK = ('#9a6236', '#c08a52', '#a87442', '#5d371c')
S['room_own'] = room(22, ('#8fb08a', '#98ba92', '#7b9d78', '#f0e2bf'), ('#a8703f', '#c98f58', '#865428', '#5b3619'), PLANK, [(6, RED), (15, RED)], 2, ('#4f7d4a', '#6fa564', '#3b6139', '#2c4a2c'), LEAF, 40)
S['room_stone'] = room(14, ('#c9a0a0', '#d3adab', '#b78b8d', '#fff0dc'), ('#7f6a58', '#a28a74', '#655243', '#3d3028'), ('#8a5a3c', '#ad7a52', '#946443', '#4f3020'), [(8, BLUE)], 2, ('#9a5a2c', '#c07c42', '#74401d', '#572f15'), DOT, 60)
S['room_baker'] = room(15, ('#f2d5a8', '#f7e0bb', '#dcb988', '#d8473f'), ('#a8604a', '#c98068', '#84452f', '#4f241a'), PLANK, [(8, ('#fff4e0', '#f0d8b8', '#d8473f'))], 2, TONES['baker'], DOT, 61)
S['room_book'] = room(14, ('#7b6ca8', '#8678b4', '#675a92', '#ffd873'), ('#6b4023', '#8a5630', '#4b2a16', '#2e180b'), ('#7d4a2a', '#9c643c', '#885430', '#452512'), [(9, ('#8c2f4a', '#b4506a', '#681f34'))], 2, TONES['book'], LEAF, 62)
S['room_snow'] = room(14, ('#9a6434', '#b98250', '#774a24', '#472a14'), ('#8f5a31', '#b67a45', '#673c1e', '#4a2a15'), ('#8a5a3c', '#ad7a52', '#946443', '#4f3020'), [(5, RED)], 2, TONES['snow'], [], 63, 'logs')
S['room_sand'] = room(14, ('#e6bd80', '#d9ad6c', '#f2cf98', '#d2a35e'), ('#2f8f96', '#56b8b8', '#216a72', '#164c54'), ('#b5713c', '#d08f54', '#bd7c46', '#7a4622'), [(10, ('#d8703a', '#f09a5a', '#b0502a'))], 2, TONES['sand'], [], 64, 'plain')
S['room_mush'] = room(13, ('#e8dcc2', '#f0e6d0', '#cfbf9e', '#c8322f'), ('#7f8f5a', '#9db074', '#647244', '#3c4728'), ('#8a5a3c', '#ad7a52', '#946443', '#4f3020'), [(8, ('#4f8f4a', '#72b066', '#386a38'))], 2, TONES['mush'], DOT, 65)
S['house_own'] = cottage(); S['house_stone'] = stonehouse(); S['house_baker'] = bakery(); S['house_book'] = library(); S['house_mush'] = mushroom(); S['house_snow'] = cabin(); S['house_sand'] = adobe()
for k, t in TONES.items():
    for i in (1, 2): S[f'hdoor_{k}{i}'] = door(t, i)

# ---------------------------------------------------------------- furniture. The bottom row of each picture stands on the floor
p = Pen(32, 16); p.panel(0, 0, 32, 6, WOOD[1], '#d79a60', WOOD[0]); grain(p, 2, 2, 28, 2, '#d79a60', WOOD[0], 3, 9)
for x in (3, 25): p.box(x, 6, 4, 10, K).box(x+1, 6, 2, 9, WOOD[0]).box(x+1, 6, 1, 9, WOOD[1])
p.box(6, 6, 20, 3, K).box(7, 6, 18, 2, WOOD[2]); S['table'] = p.im
p = Pen(16, 24); p.box(2, 0, 4, 24, K).box(3, 1, 2, 22, WOOD[1]).box(4, 1, 1, 22, WOOD[0]).box(2, 13, 13, 5, K).box(3, 14, 11, 2, '#c8504a').box(3, 14, 11, 1, '#e8796b').box(3, 16, 11, 1, WOOD[0]).box(11, 17, 4, 7, K).box(12, 18, 2, 5, WOOD[1])
S['chair'] = p.im
p = Pen(48, 26); c, l, d = '#3f7f78', '#62aaa0', '#2a5a58'
p.panel(4, 0, 40, 18, c, l, d).box(23, 2, 2, 12, d); p.panel(0, 7, 9, 17, c, l, d).panel(39, 7, 9, 17, c, l, d); p.panel(8, 12, 16, 8, l, '#86c8bd', c).panel(24, 12, 16, 8, l, '#86c8bd', c).panel(8, 18, 32, 6, c, l, d)
for x in (2, 42): p.box(x, 23, 4, 3, K).box(x+1, 23, 2, 2, WOOD[1])
p.panel(11, 5, 10, 9, '#ffc933', '#fff0a0', '#e09a1c'); S['sofa'] = p.im
for f in (0, 1):
    p = Pen(48, 64); p.box(2, 26, 44, 38, K); stones(p, 3, 27, 42, 36, 52)
    p.panel(0, 24, 48, 7, WOOD[1], '#d79a60', WOOD[0]); p.box(12, 38, 24, 26, K).box(14, 36, 20, 3, K).box(13, 39, 22, 23, '#2a1410').box(13, 56, 22, 6, '#4a1f14')
    for x, y, n in ((14, 58, 20), (17, 55, 14)): p.box(x, y, n, 4, K).box(x+1, y+1, n-2, 2, WOOD[0]).dot('#e3bd7c', (x+1, y+1), (x+1, y+2))
    for (cc, hs) in (('#e8501a', ((15, 7), (18, 12), (21, 15), (24, 13), (27, 9), (30, 6))), ('#ff9a2e', ((17, 6), (20, 10), (23, 11), (26, 7))), ('#ffe27a', ((20, 5), (23, 7)))):
        for i, (x, n) in enumerate(hs): n = n+(2 if (i+f) % 2 else -1); p.box(x, 57-n, 3, n, cc)
    p.box(10, 61, 28, 3, K).box(11, 62, 26, 2, '#646879').box(11, 62, 26, 1, '#a3a7b8')
    p.box(5, 16, 5, 8, K).box(6, 17, 3, 7, '#efe6da').box(7, 14, 1, 2, '#ffd23e'); p.box(36, 15, 8, 9, K).box(37, 16, 6, 8, '#3d5f9a').box(38, 17, 4, 3, '#f0e2bf')
    q = Pen(48, 128); q.box(10, 0, 28, 90, K); stones(q, 11, 0, 26, 90, 51); S[f'fire{f}'] = q.put(p.im, 0, 64).im   # the chimney goes up to the ceiling
p = Pen(32, 46); p.panel(0, 0, 32, 5, WOOD[1], '#d79a60', WOOD[0]).panel(1, 4, 30, 40, *WOOD[:3]).panel(3, 7, 13, 27, WOOD[1], '#d79a60', WOOD[0], WOOD[3]).panel(16, 7, 13, 27, WOOD[1], '#d79a60', WOOD[0], WOOD[3]).panel(3, 35, 26, 7, WOOD[1], '#d79a60', WOOD[0], WOOD[3])
p.box(13, 20, 2, 3, '#ffd23e').box(17, 20, 2, 3, '#ffd23e').box(14, 38, 4, 1, '#ffd23e').box(2, 43, 4, 3, K).box(26, 43, 4, 3, K); S['wardrobe'] = p.im
p = Pen(32, 46); p.panel(0, 0, 32, 46, *WOOD[:3]); R = random.Random(77)
for y in (3, 17, 31):
    p.box(3, y, 26, 12, K).box(3, y+11, 26, 1, WOOD[1]); x = 4
    while x < 28:
        n, hh = R.choice((2, 3, 3, 4)), R.randint(6, 9)
        if x+n > 28: break
        if R.random() < .14: x += n; continue
        cc, ll = R.choice((('#b8383a', '#e8796b'), ('#3d5f9a', '#7fa6de'), ('#3f7f48', '#74b877'), ('#c98a1c', '#ffd873'), ('#7a4a8c', '#ab7cc0'), ('#d8cdb4', '#fff8e4'))); p.box(x, y+11-hh, n, hh, cc).box(x, y+11-hh, 1, hh, ll).box(x, y+13-hh, n, 1, ll); x += n
S['bookcase'] = p.im
p = Pen(16, 32); p.box(3, 21, 10, 11, K).box(4, 22, 8, 9, '#b8603c').box(4, 22, 8, 2, '#dd8a5e').box(10, 24, 2, 7, '#8f4528')
for pts in (((8, 21), (7, 14), (3, 8), (1, 9)), ((8, 21), (9, 12), (13, 7), (15, 8)), ((8, 21), (8, 10), (6, 3), (5, 2)), ((8, 21), (9, 9), (11, 2)), ((8, 21), (4, 15), (1, 15)), ((8, 21), (12, 15), (15, 15))): p.d.line(pts, fill=rgb('#2f7a34'), width=3); p.d.line([(a, b-1) for a, b in pts], fill=rgb('#5cb84a'), width=1)
S['plant'] = outline(p.im)
for f in (0, 1, 2):
    p = Pen(16, 48); p.panel(1, 0, 14, 16, WOOD[0], WOOD[1], WOOD[2]).panel(3, 15, 10, 26, WOOD[0], WOOD[1], WOOD[2]).panel(1, 40, 14, 8, WOOD[0], WOOD[1], WOOD[2]); p.d.ellipse((3, 3, 12, 12), fill=rgb(K)); p.d.ellipse((4, 4, 11, 11), fill=rgb('#f7e8c4')); p.box(7, 5, 1, 3, K).box(8, 7, 2, 1, K)
    p.box(5, 18, 6, 20, '#241412'); x = 7+(f-1); p.box(7, 18, 1, 6, '#c98a1c').box(x, 24, 1, 6, '#c98a1c').box(x-1, 30, 3, 3, '#ffd23e').dot('#fff0a0', (x-1, 30)); S[f'clock{f}'] = p.im
for f in (0, 1):
    p = Pen(32, 32); p.box(22, 0, 7, 8, K).box(23, 0, 5, 8, '#4a5060').box(23, 0, 1, 8, '#7b8397'); p.panel(0, 7, 32, 24, '#4a5060', '#7b8397', '#333845').panel(0, 7, 32, 5, '#7b8397', '#aab0c2', '#4a5060'); p.panel(4, 15, 15, 12, '#333845', '#5d6478', '#242833').box(6, 17, 11, 7, '#7a2410' if f else '#9a3214').box(7, 20-f, 3, 4+f, '#ff7a1a').box(12, 19+f, 3, 5-f, '#ff9a2e').box(8, 22, 6, 2, '#ffe27a')
    for y in (16, 20): p.box(23, y, 3, 2, '#c8cede')
    p.box(3, 30, 4, 2, K).box(25, 30, 4, 2, K); p.box(4, 0, 13, 7, K).box(5, 1, 11, 6, '#b8603c').box(5, 1, 11, 1, '#dd8a5e').box(9, -1 if f else 0, 3, 1, '#dd8a5e').box(17, 2, 3, 2, K)
    S[f'stove{f}'] = p.im
p = Pen(32, 32); p.panel(1, 20, 30, 12, *WOOD[:3]).panel(4, 23, 11, 7, WOOD[1], '#d79a60', WOOD[0], WOOD[3]).panel(17, 23, 11, 7, WOOD[1], '#d79a60', WOOD[0], WOOD[3]); p.box(0, 0, 32, 21, K).box(1, 1, 30, 2, '#5d667c').box(1, 3, 30, 16, '#3689c9').box(1, 3, 30, 2, '#8fd0f2').box(1, 16, 30, 3, '#e6c987')
for x, hh in ((4, 8), (6, 5), (26, 9), (24, 6)): p.box(x, 16-hh, 1, hh, '#3f9a3a').dot('#67bf4b', (x+1, 15-hh//2))
p.box(14, 12, 5, 4, '#ff6fb5').box(15, 10, 1, 2, '#ff6fb5').box(18, 11, 1, 1, '#ff6fb5').box(1, 3, 1, 13, '#bfe6fb'); S['tank'] = p.im
p = Pen(16, 44); p.d.polygon([(4, 1), (11, 1), (15, 13), (0, 13)], fill=rgb(K)); p.d.polygon([(5, 2), (10, 2), (13, 12), (2, 12)], fill=rgb('#ffd873')); p.d.line((5, 2, 2, 12), fill=rgb('#fff0c0')); p.box(2, 11, 12, 1, '#d99a2b').box(6, 13, 4, 28, K).box(7, 13, 2, 28, '#c98a1c').box(7, 13, 1, 28, '#ffd873').box(2, 40, 12, 4, K).box(3, 41, 10, 2, '#c98a1c'); S['floorlamp'] = p.im
p = Pen(64, 7); p.box(0, 0, 64, 7, K).box(1, 1, 62, 5, '#a3332f').box(3, 2, 58, 3, '#d65a50').box(5, 3, 54, 1, '#ffd873')
for x in range(8, 58, 8): p.box(x, 2, 3, 3, '#3d5f9a').dot('#ffd873', (x+1, 3))
for y in (1, 3, 5): p.dot('#f0e2bf', (0, y), (63, y))
S['rug'] = p.im
p = Pen(32, 24); p.panel(0, 0, 32, 24, '#ffc933', '#fff0a0', '#c98a1c').box(3, 3, 26, 18, K).box(4, 4, 24, 16, '#8fd0f2').box(4, 12, 24, 8, '#4faf45'); p.d.polygon([(6, 13), (12, 6), (17, 13)], fill=rgb('#8a97b8')); p.d.polygon([(13, 13), (19, 8), (25, 13)], fill=rgb('#6f7ca0')); p.box(11, 7, 3, 1, '#ffffff').box(22, 5, 3, 3, '#ffe98a').box(4, 15, 24, 1, '#3f9a3a').box(14, 16, 6, 4, '#3689c9').box(7, 15, 3, 3, '#b8452f').box(7, 17, 3, 2, '#ecd7a6'); S['landscape'] = p.im
p = Pen(32, 18); p.panel(0, 11, 32, 4, WOOD[1], '#d79a60', WOOD[0])
for x in (4, 25): p.box(x, 14, 3, 4, K).box(x+1, 14, 1, 3, WOOD[0])
p.box(3, 4, 6, 7, K).box(4, 5, 4, 6, '#b8603c').box(3, 1, 6, 4, '#3f9a3a').dot('#67bf4b', (4, 1), (6, 2), (7, 1)).box(12, 3, 5, 8, K).box(13, 4, 3, 7, '#5ab0d6').box(13, 2, 3, 1, '#c98a1c').box(20, 5, 9, 6, K).box(21, 6, 7, 5, '#f0e2bf').box(21, 8, 7, 1, '#b8383a'); S['wallshelf'] = p.im
for f in (0, 1):
    p = Pen(16, 16); p.box(5, 11, 6, 3, K).box(6, 11, 4, 2, '#c98a1c').box(7, 13, 2, 3, K).box(6, 5, 4, 7, K).box(7, 6, 2, 5, '#f7e8c4').box(7, 2+f, 2, 3-f, '#ff9a2e').box(7, 3, 1, 2, '#fff0a0'); S[f'candle{f}'] = p.im
# a flag for the wall with the face of the Jelly King
p = Pen(32, 34); p.box(0, 0, 32, 3, K).box(1, 1, 30, 1, '#ffd23e'); p.d.polygon([(2, 3), (29, 3), (29, 32), (15, 25), (2, 32)], fill=rgb(K)); p.d.polygon([(3, 3), (28, 3), (28, 30), (15, 23), (3, 30)], fill=rgb('#7a3a8c')); p.box(3, 3, 2, 24, '#a05cb4').box(9, 11, 14, 9, K).box(10, 10, 12, 1, K).box(10, 11, 12, 8, '#59a6ff').box(10, 11, 12, 2, '#9fd0ff').box(12, 14, 2, 3, K).box(18, 14, 2, 3, K).box(11, 7, 10, 3, '#ffd23e').dot('#ffd23e', (11, 6), (15, 5), (16, 5), (20, 6)); S['banner'] = p.im

BR = ('#a8604a', '#c98068', '#84452f', '#5b2c20')
for f in (0, 1):
    p = Pen(48, 46); p.box(4, 8, 40, 38, K).box(8, 3, 32, 6, K).box(14, 0, 20, 4, K); stones(p, 5, 9, 38, 36, 91, BR); stones(p, 9, 4, 30, 6, 92, BR); stones(p, 15, 1, 18, 4, 93, BR)
    p.box(13, 16, 22, 15, K).box(15, 14, 18, 3, K).box(14, 17, 20, 13, '#2a1410').box(16, 15, 16, 2, '#2a1410').box(14, 26, 20, 4, '#6a2410')
    for x, n in ((15, 4), (18, 7), (28, 6), (31, 3)): n += (x+f) % 2*2; p.box(x, 30-n, 3, n, '#ff7a1a').box(x+1, 30-n//2, 1, n//2, '#ffe27a')
    bread(p, 20, 24, 0); p.panel(8, 31, 32, 5, '#a3a7b8', '#c6cad8', '#646879'); p.box(14, 38, 20, 7, K).box(15, 39, 18, 6, '#3a1d12'); [p.box(x, 41, 5, 4, WOOD[0]).dot('#e3bd7c', (x+1, 42)) for x in (16, 22, 28)]; S[f'oven{f}'] = p.im
p = Pen(32, 46); p.panel(0, 0, 32, 46, *WOOD[:3])
for r, y in enumerate((3, 17, 31)):
    p.box(3, y, 26, 12, '#3a2216').box(3, y+10, 26, 2, WOOD[1])
    for i, x in enumerate((4, 14, 22) if r != 1 else (4, 12, 19)): bread(p, x, y+(5 if (r+i) % 3 == 0 else 4), (r+i) % 3) if x+((r+i) % 3 == 0)*3 < 24 else None
S['breadrack'] = p.im
p = Pen(32, 30); p.panel(0, 14, 32, 5, WOOD[1], '#d79a60', WOOD[0]).panel(1, 18, 12, 12, *WOOD[:3]).box(5, 22, 4, 1, '#ffd23e').box(27, 18, 4, 12, K).box(28, 18, 2, 11, WOOD[1]); p.box(3, 10, 12, 4, K).box(4, 11, 5, 2, '#f7e8c4').box(9, 11, 5, 2, '#fff8e4').box(24, 11, 5, 3, K).box(25, 11, 3, 2, '#c98a1c').box(26, 9, 1, 2, K); p.d.ellipse((21, 0, 31, 10), fill=rgb(K)); p.d.ellipse((22, 1, 30, 9), fill=rgb('#3689c9')); p.box(24, 2, 3, 3, '#4faf45').box(27, 5, 2, 3, '#4faf45').dot('#a9dcf0', (23, 3)); p.box(17, 5, 1, 8, K).box(16, 3, 2, 3, '#ffffff'); S['desk'] = p.im
p = Pen(32, 30); p.panel(0, 13, 32, 6, WOOD[1], '#d79a60', WOOD[0]); [p.box(x, 19, 5, 11, K).box(x+1, 19, 3, 10, WOOD[0]).box(x+1, 19, 1, 10, WOOD[1]) for x in (2, 25)]; p.box(5, 24, 22, 4, K).box(6, 25, 20, 2, WOOD[2])
p.box(3, 5, 14, 4, K).box(4, 6, 9, 2, '#c2cad8').box(13, 5, 5, 5, K).box(14, 6, 3, 3, '#b8603c').box(6, 9, 3, 4, K).box(7, 9, 1, 4, '#d9a56a'); p.box(21, 8, 9, 5, K).box(22, 9, 7, 4, '#8d97a8').box(22, 9, 7, 1, '#c2cad8').box(20, 6, 3, 3, K).box(21, 7, 2, 2, '#8d97a8'); [p.dot('#e3bd7c', (x, 12)) for x in (11, 13, 16, 18)]; S['toolbench'] = p.im
p = Pen(32, 30)
for x, y, w, h, c, l, d in ((0, 8, 14, 22, '#b8603c', '#dd8a5e', '#8f4528'), (12, 14, 11, 16, '#2f8f96', '#56b8b8', '#216a72'), (22, 11, 10, 19, '#d99a2b', '#ffd873', '#a86a14')):
    p.box(x+1, y+3, w-2, h-3, K).box(x, y+6, w, h-9, K).box(x+2, y, w-4, 4, K).box(x+1, y+6, w-2, h-9, c).box(x+2, y+4, w-4, h-5, c).box(x+3, y+1, w-6, 3, l).box(x+1, y+6, 2, h-9, l).box(x+w-3, y+6, 2, h-9, d).box(x+1, y+h//2+1, w-2, 2, '#f7e8c4')
p.box(5, 1, 1, 8, '#3f9a3a').box(8, 3, 1, 6, '#3f9a3a').box(4, 0, 3, 3, '#ff6fb5').box(7, 2, 3, 3, '#ffffff'); S['vases'] = p.im
for f in (0, 1):
    p = Pen(32, 30); p.box(3, 9, 26, 17, K).box(1, 12, 30, 10, K).box(4, 10, 24, 15, '#3b3f4e').box(2, 13, 28, 8, '#3b3f4e').box(4, 12, 3, 10, '#5d667c').box(1, 7, 30, 5, K).box(2, 8, 28, 2, '#6e7488').box(4, 9, 24, 2, '#5fd06a').box(5, 9, 8, 1, '#b8f7a0')
    for x, y in ((7, 5), (14, 3), (21, 6)) if f else ((9, 3), (17, 5), (23, 2)): p.box(x, y, 3, 3, K).box(x, y, 2, 2, '#5fd06a').dot('#d6ffc0', (x, y))
    for x, n in ((6, 4), (11, 6), (16, 5), (21, 6), (25, 3)): n -= (x+f) % 2; p.box(x, 29-n, 3, n, '#ff7a1a').box(x+1, 29-n//2, 1, n//2, '#ffe27a')
    p.box(3, 28, 26, 2, K).box(4, 28, 24, 1, WOOD[0]); S[f'cauldron{f}'] = p.im
p = Pen(16, 32); p.box(5, 14, 6, 15, K).box(6, 14, 4, 15, '#f0e4cc').box(9, 14, 1, 15, '#cdbb98').box(3, 28, 10, 4, K).box(4, 29, 8, 2, WOOD[1]); p.d.ellipse((0, 2, 15, 19), fill=rgb(K)); p.box(0, 13, 16, 8, '#1b1226').hole(0, 15, 5, 6).hole(11, 15, 5, 6).box(5, 15, 6, 1, K).box(6, 16, 4, 5, '#f0e4cc'); p.d.pieslice((1, 3, 14, 22), 180, 360, fill=rgb('#46b8c9')); p.box(1, 12, 14, 2, '#8ff0f0'); p.box(4, 6, 3, 2, '#dffcff').box(9, 5, 2, 2, '#dffcff').box(11, 9, 2, 2, '#dffcff'); S['mushlamp'] = p.im

# the neighbour: the player's pictures in other colors, with a long skirt and a bun
_src = open(F, encoding='utf-8').read(); _A = json.loads(re.search(r'const ATLAS=(\{.*?\})[,;]', _src).group(1))
_im = Image.open(io.BytesIO(base64.b64decode(re.search(r'ATLAS_IMG="data:image/png;base64,([^"]+)"', _src).group(1)))).convert('RGBA')
SWAP = {'#5b3420': '#9c4a1c', '#7a4a2c': '#d0702e', '#d8473f': '#3f8f86', '#a93232': '#2c6a64', '#ffd23e': '#f0e2bf', '#3b5fb8': '#3f8f86', '#2c4789': '#2c6a64'}
for i in range(4):
    x, y, w, h = _A[f'pl0_{i}'][:4]; im = _im.crop((x, y, x+w, y+h)); m = {rgb(a): rgb(b) for a, b in SWAP.items()}
    for a in range(w):
        for c in range(h): im.putpixel((a, c), m.get(im.getpixel((a, c)), im.getpixel((a, c))))
    p = Pen(w, h); p.put(im, 0, 0); p.box(3, 15, 8, 4, K).box(2, 17, 10, 3, K).box(4, 15, 6, 2, '#3f8f86').box(3, 17, 8, 2, '#3f8f86').box(5, 15, 4, 4, '#f0e2bf').box(5, 18, 4, 1, '#cdb88c').box(0, 2, 3, 4, K).box(1, 3, 2, 2, '#d0702e'); S[f'rosa{i}'] = p.im

def someone(name, colors, over):
    """the walking player in other colors on a canvas of 20 x 28. over: rows of 20 letters drawn on top, in the same colors"""
    base = {'a': '#181220', 'b': '#5b3420', 'c': '#7a4a2c', 'd': '#f2b98c', 'e': '#20202c', 'f': '#d3946a', 'g': '#d8473f', 'h': '#a93232', 'i': '#ffd23e', 'j': '#3b5fb8', 'k': '#2c4789', 'l': '#3b2a2a'}; col = {**base, **colors}; m = {rgb(v): rgb(col[k]) for k, v in base.items()}
    for i in range(4):
        x, y, w, h = _A[f'pl0_{i}'][:4]; im = new(20, 28); im.paste(_im.crop((x, y, x+w, y+h)), (3, 6))
        for a in range(20):
            for c in range(28): im.putpixel((a, c), m.get(im.getpixel((a, c)), im.getpixel((a, c))))
        for r, t in over.items():
            for a, ch in enumerate(t):
                if ch != '.': im.putpixel((a, r), rgb(col[ch]))
        S[f'p_{name}{i}'] = im
# Bruno: a baker's hat, a big moustache and an apron
someone('baker', {'b': '#3b2418', 'c': '#54341f', 'g': '#6fa8d0', 'h': '#4f84ac', 'i': '#e6ded0', 'j': '#5a5f78', 'k': '#44485e', 'W': '#ffffff', 'w': '#d5d9e4', 'M': '#3b2418'},
    {1: '......aaaaaaaa......', 2: '.....aWWWWWWWWa.....', 3: '....aWWWWWWWWWWa....', 4: '....aWWwWWWwWWWa....', 5: '.....aWWwWWwWWa.....', 6: '......aWwWWwWa......', 7: '......aWWWWWWa......', 8: '......awwwwwwa......', 13: '.........MMMMM......', 14: '.........M...M......',
     17: '.......WWWWW........', 18: '.......WWWWW........', 19: '.......WWWWW........', 20: '......WWWWWWW.......', 21: '......WWWWWWW.......', 22: '......WWWWWWW.......', 23: '......wwwwwww.......'})
# Ada: grey hair in a bun, round glasses and a purple dress
someone('book', {'b': '#8d8f9c', 'c': '#c9ccd8', 'd': '#8a5a3c', 'f': '#6b4228', 'g': '#7a4a9c', 'h': '#5a3478', 'i': '#ffd23e', 'j': '#7a4a9c', 'k': '#5a3478', 'G': '#ffd873', 'W': '#f4e6f8'},
    {3: '.......aaaa.........', 4: '......accbba........', 5: '......acbbba........', 6: '.......aaaaaa.......', 10: '.........GGGGGG.....', 11: '........G.eG.eG.....', 12: '........G.eG.eG.....', 13: '.........GG.GG......', 15: '.......WWWW.........',
     21: '.....agggggggha.....', 22: '.....agggggggha.....', 23: '....agggggggghha....', 24: '....agggggggghha....', 25: '....ahhhhhhhhhha....'})
# Nils: a green wool hat, a big fair beard and a red shirt with squares
someone('snow', {'b': '#b9802e', 'c': '#e0a848', 'g': '#c8403a', 'h': '#7c1f28', 'i': '#6b4020', 'j': '#4a5678', 'k': '#37415e', 'T': '#3f8f5a', 't': '#2c6a42', 'W': '#eaf4ee', 'B': '#e6b254', 'v': '#b9802e'},
    {3: '........aaa.........', 4: '.......aWWWa........', 5: '......aTTTTTaa......', 6: '.....aTTTTTTTta.....', 7: '.....aTtTtTtTta.....', 8: '.....aWWWWWWWWa.....', 13: '.......BBBBBBBa.....', 14: '.......BBBffBBa.....', 15: '.......BBBBBBBa.....', 16: '.......vBBBBBva.....', 17: '......hgvBBBvha.....', 18: '......hhhvBvhh......', 19: '......hghghgha......'})
# Zara: a turquoise scarf on the head, big earrings and an orange dress with clay on it
someone('sand', {'b': '#2f9aa0', 'c': '#56c0c0', 'd': '#a8683e', 'f': '#844a28', 'g': '#e07a34', 'h': '#b0541e', 'i': '#ffd873', 'j': '#e07a34', 'k': '#b0541e', 'Y': '#ffd23e', 'C': '#f2d2a0'},
    {5: '.......aaaaaa.......', 6: '......acccccca......', 7: '.....acccccccca.....', 8: '....acbcccccccca....', 9: '....abcbbbbbbb......', 10: '...acbba............', 11: '...abbab............', 12: '..acba.b............', 13: '..aba...Y...........', 14: '...a....Y...........', 17: '.........C..........', 18: '.......C............',
     21: '.....agggggggha.....', 22: '.....agCgggCgha.....', 23: '....agggggggghha....', 24: '....aYgYgYgYgYha....', 25: '.....ahhhhhhhha.....'})
# Fern: a hat like a mushroom and a long green coat
someone('mush', {'b': '#7c4a1e', 'c': '#a8682c', 'd': '#f6c8a0', 'f': '#e09a74', 'g': '#5a8f48', 'h': '#3f6a34', 'i': '#8a5a34', 'j': '#5a8f48', 'k': '#3f6a34', 'R': '#d23c38', 'r': '#98202e', 'W': '#fff4e4', 'P': '#ef8f7a'},
    {2: '.......aaaaaa.......', 3: '.....aaRRRRRRaa.....', 4: '....aRRWWRRRRRRa....', 5: '...aRRRWWRRRWWRRa...', 6: '..aRWRRRRRRRWWRRRa..', 7: '..aRRRRRWWRRRRRWra..', 8: '..arrrrrrrrrrrrrra..', 9: '...aaaWWWWWWWWaaa...', 12: '............PfP.....', 15: '.......iiii.........',
     21: '.....agggggggha.....', 22: '.....agggggggha.....', 23: '.....agggggggha.....', 24: '.....ahggggghha.....', 25: '.....aahhhhhhaa.....'})
# the arrow that shows the way home
AR = ['......kk........', '......kyk.......', '......kyyk......', 'kkkkkkkyyyk.....', 'kyyyyyyyyyyk....', 'krrrrrrrrrrrk...', 'krrrrrrrrrrrrk..', 'krrrrrrrrrrrk...', 'kddddddrrrrk....', 'kkkkkkkrrrk.....', '......krrk......', '......kdk.......', '......kk........']
p = Pen(14, 13); C = {'k': K, 'y': '#ffe27a', 'r': '#ffb52e', 'd': '#c9781c'}
for y, r in enumerate(AR):
    for x, ch in enumerate(r):
        if ch in C: p.dot(C[ch], (x, y))
S['way'] = p.im; S['waydown'] = p.im.transpose(Image.ROTATE_270); S['wayleft'] = p.im.transpose(Image.FLIP_LEFT_RIGHT); S['wayup'] = p.im.transpose(Image.ROTATE_90)

# small pictures of the furniture for the bag: cut to 16 by 16
ICON = {'table': 'table', 'chair': 'chair', 'sofa': 'sofa', 'fire': 'fire0', 'wardrobe': 'wardrobe', 'bookcase': 'bookcase', 'plant': 'plant', 'clock': 'clock1', 'stove': 'stove0', 'tank': 'tank', 'floorlamp': 'floorlamp', 'rug': 'rug', 'landscape': 'landscape', 'wallshelf': 'wallshelf', 'candle': 'candle0', 'banner': 'banner', 'oven': 'oven0', 'breadrack': 'breadrack', 'desk': 'desk', 'toolbench': 'toolbench', 'vases': 'vases', 'cauldron': 'cauldron0', 'mushlamp': 'mushlamp'}
for k, n in ICON.items():
    im = S[n] if k != 'fire' else S[n].crop((0, 78, 48, 128)); f = min(1, 16/max(im.size)); s = (max(1, round(im.width*f)), max(3, round(im.height*f))); o = new(16, 16); small = im.resize(s, Image.BOX if f < 1 else 0)
    small.putdata([(r, g, b, 255 if a > 110 else 0) for r, g, b, a in small.get_flattened_data()] if hasattr(small, 'get_flattened_data') else [(r, g, b, 255 if a > 110 else 0) for r, g, b, a in small.getdata()]); o.paste(small, ((16-s[0])//2, (16-s[1])//2 if s[1] < 12 else 16-s[1])); S['i_'+k] = o

# ---------------------------------------------------------------- pack
pos, x, y, rowh = {}, 0, 0, 0
for n, im in sorted(S.items(), key=lambda q: -q[1].height):
    if x+im.width > 400: x, y, rowh = 0, y+rowh+1, 0
    pos[n] = [x, y, im.width, im.height]; x += im.width+1; rowh = max(rowh, im.height)
sheet = new(400, y+rowh)
for n, im in S.items(): sheet.paste(im, tuple(pos[n][:2]))
b = io.BytesIO(); sheet.save(b, 'PNG', optimize=True)
src = open(F, encoding='utf-8').read()
line = '<script>const ATLAS3=%s,ATLAS3_IMG="data:image/png;base64,%s";</script>\n' % (json.dumps(pos, separators=(',', ':')), base64.b64encode(b.getvalue()).decode())
src = re.sub(r'<script>const ATLAS3=.*?</script>\n', '', src)
src = src.replace('<script>const ATLAS=', line + '<script>const ATLAS=', 1)
open(F, 'w', encoding='utf-8').write(src)
print(len(S), 'pictures,', len(b.getvalue()), 'bytes')
if len(sys.argv) > 1:
    g = Image.new('RGBA', sheet.size, (110, 150, 190, 255)); g.alpha_composite(sheet); g.resize((sheet.width*3, sheet.height*3), 0).save(sys.argv[1])
