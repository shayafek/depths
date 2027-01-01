"""The people of the world and their camps. make-art.py calls add() before it packs the pictures.
A person is the walking player figure (14 x 22) in other colors, on a canvas of 20 x 28, with clothes and a hat on top."""
import math
from PIL import Image, ImageDraw

K = '#181220'
BASE = {'#181220': 'a', '#5b3420': 'b', '#7a4a2c': 'c', '#f2b98c': 'd', '#20202c': 'e', '#d3946a': 'f', '#d8473f': 'g', '#a93232': 'h', '#ffd23e': 'i', '#3b5fb8': 'j', '#2c4789': 'k', '#3b2a2a': 'l'}


def add(S, old, rgb, new, outline):
    def figure(colors, over, legs=None, kid=False):
        """colors: letters of BASE to new colors. over: {row: text} drawn on top, 20 letters wide"""
        out = []
        for i in range(4):
            src, im = old('pl0_%d' % i), new(20, 28)
            for y in range(22):
                for x in range(14):
                    p = src.getpixel((x, y))
                    if not p[3]: continue
                    k = BASE['#%02x%02x%02x' % p[:3]]
                    im.putpixel((x+3, y+6), rgb(colors[k]) if k in colors else p)
            for y, row in list(over.items())+list((legs or {}).items()):
                for x, ch in enumerate(row):
                    if ch == '_': im.putpixel((x, y), (0, 0, 0, 0))
                    elif ch != '.': im.putpixel((x, y), rgb(colors[ch]))
            if kid:  # shorter legs and body: three rows are taken out
                small = new(20, 28); rows = [y for y in range(28) if y not in (17, 19, 22)]
                for n, y in enumerate(rows): small.paste(im.crop((0, y, 20, y+1)), (0, n+3))
                im = small
            out.append(im)
        return out

    def put(name, frames):
        for i, im in enumerate(frames): S['f_%s%d' % (name, i)] = im

    skin = {'a': K, 'e': '#20202c'}
    # Nora: a straw hat with a red ribbon, a long braid, a green dress and a cream apron
    put('nora', figure({**skin, 'b': '#8f3f1c', 'c': '#c2602a', 'd': '#f6c49a', 'f': '#dd9a72', 'g': '#4f9a4a', 'h': '#35703a', 'i': '#f4e6c4', 'j': '#4f9a4a', 'k': '#35703a', 'l': '#6b4020',
                        'Y': '#f3cf6a', 'y': '#d19c3a', 'z': '#fbe7a0', 'R': '#c8322f', 'W': '#f4e6c4', 'w': '#d5bf92', 'P': '#ef8f8f'},
        {3: '.......aaaaaa.......', 4: '......azzYYYYa......', 5: '.....azYYYYYYya.....', 6: '.....aRRRRRRRRa.....', 7: '..aaaYYYYYYYYYYaaaa.', 8: '.azzYYYYYYYYYYYYyyya', 9: '..aaayyyyyyyyyyaaaa.',
         10: '....acb.............', 11: '...accb.............', 12: '...acba......P......', 13: '...accba............', 14: '...abca.............', 15: '...acba.............', 16: '...aRRa.............', 17: '....aca.............',
         18: '........WWWW........', 19: '........WWWW........', 20: '......iiiiiiii......', 21: '......gWWWWWgh......', 22: '.....agWWWWWggha....', 23: '.....agWWWWwggha....', 24: '.....ahwwwwwhhha....', 25: '......aaaaaaaaa.....'}))
    # Otto: a miner's helmet with a lamp, a big grey beard and brown work clothes
    put('otto', figure({**skin, 'b': '#8d8f9c', 'c': '#b9bcc8', 'd': '#eeb083', 'f': '#d08a60', 'g': '#a8683a', 'h': '#7c4626', 'i': '#3b2a2a', 'j': '#5a6178', 'k': '#434961', 'l': '#2b2026',
                        'O': '#e08a1e', 'o': '#a8600f', 'q': '#ffc04a', 'L': '#fffbd8', 'm': '#8d97a8', 'B': '#d9dbe4', 'v': '#b0b3c2', 'n': '#8d8f9c', 'N': '#d9826a'},
        {4: '.......aaaaaa.......', 5: '......aqOOOOOa......', 6: '.....aqOOOOOOaaa....', 7: '.....aOOOOOOOamLa...', 8: '.....aOOOOOOOamLa...', 9: '....aooooooooooaa...',
         12: '..............Na....', 13: '........BBBBBBa.....', 14: '......aBBBBBBBBa....', 15: '.......BBBBBBBBa....', 16: '......avBBBBBBva....', 17: '.......vvBBBBva.....', 18: '........nvBBva......', 19: '.........nvv........'}))
    # Mila: a blue bucket hat, short dark hair, a yellow raincoat and high boots
    put('mila', figure({**skin, 'b': '#2a2030', 'c': '#463650', 'd': '#c98a5e', 'f': '#a66a44', 'g': '#f2bf35', 'h': '#c78a1c', 'i': '#c78a1c', 'j': '#3f6d8f', 'k': '#2d5070', 'l': '#2f7a5a',
                        'U': '#5fa8d8', 'u': '#3a78ac', 'V': '#9bd4f2', 'x': '#fff3c0'},
        {4: '.......aaaaaa.......', 5: '......aVUUUUUa......', 6: '.....aVUUUUUUua.....', 7: '.....axxxxxxxxa.....', 8: '....aUUUUUUUUUUaa...', 9: '...aauuuuuuuuuuuaa..',
         16: '..........x.........', 18: '..........x.........', 20: '......hhhhhhhh......', 21: '.....agggggggha.....', 22: '.....ahhhhhhhha.....'}))
    # Frida: a red wool hat with a white pompom, fair braids, a fur collar and a thick purple coat
    put('frida', figure({**skin, 'b': '#d8a848', 'c': '#f2d27a', 'd': '#fbd2b4', 'f': '#eba890', 'g': '#8a5fc0', 'h': '#644092', 'i': '#f4ead8', 'j': '#4a4a68', 'k': '#37374f', 'l': '#7a5232',
                         'R': '#d23c48', 'r': '#9c2436', 'W': '#ffffff', 'w': '#cdd9e8', 'P': '#f09090'},
        {2: '........aaaa........', 3: '.......aWWwwa.......', 4: '.......aWWwwa.......', 5: '......aRRRRRRa......', 6: '.....aRRRRRRRra.....', 7: '.....aWwWwWwWwa.....', 8: '.....awWwWwWwWa.....',
         12: '............P.......', 13: '.....acb............', 14: '.....abcaddff.......', 15: '.....aWwWWwWWwa.....', 16: '....awWWwWWwWWwa....', 17: '.....acb............', 18: '.....abc............', 19: '.....aRR............',
         20: '.....aiiiiiiiia.....', 21: '.....agggggggha.....', 22: '.....aWwWWwWWwa.....'}))
    # Sami: a wide leather hat, goggles, a red scarf and a sand colored coat
    put('sami', figure({**skin, 'b': '#241a1e', 'c': '#3c2c2c', 'd': '#a86a42', 'f': '#844c2e', 'g': '#dcb878', 'h': '#b28a4c', 'i': '#6b4020', 'j': '#7c6a4c', 'k': '#5e4f38', 'l': '#4a2f1c',
                        'H': '#9a6236', 'q': '#6e4020', 'Q': '#c48a50', 'G': '#7fe0e8', 'M': '#d99a2b', 'R': '#d0403a', 'r': '#982a30'},
        {3: '.......aaaaaa.......', 4: '......aQHHHHHa......', 5: '......aQHHHHHa......', 6: '.....aMMMMMGGMa.....', 7: '.....aMMMMMGGMa.....', 8: '.aaaaqHHHHHHHHaaaaa.', 9: '.aQQHHHHHHHHHHHHHqa.', 10: '..aaaaaaaaaaaaaaaa..',
         14: '......aRRRRRRRa.....', 15: '.....aRRRRRRrra.....', 16: '....arraRRr.........', 17: '...arra..Rr.........', 18: '....aa...r..........', 21: '.....agggghgggha....', 22: '.....agggghgggha....', 23: '.....ahhhhahhhha....'}))
    # Pip: a pointed hat with a star, a long white beard and a blue robe
    put('pip', figure({**skin, 'b': '#c9ccd8', 'c': '#eef0f6', 'd': '#f2c2a0', 'f': '#d79a78', 'g': '#4050b0', 'h': '#2c3786', 'i': '#ffd23e', 'j': '#4050b0', 'k': '#2c3786', 'l': '#2c3786',
                       'U': '#5a6cd6', 'u': '#3a489e', 'Y': '#ffe27a', 'B': '#f4f5fa', 'v': '#c9ccd8', 'N': '#e88f7a'},
        {0: '.....aaa............', 1: '....aUUua...........', 2: '.....aaUUa..........', 3: '......aUUUa.........', 4: '......aUUYUa........', 5: '.....aUUYYYua.......', 6: '.....aUUUYUUua......', 7: '....aYYYYYYYYYYa....', 8: '..aaUUUUUUUUUUuuaa..', 9: '...aaaaaaaaaaaaaa...',
         12: '..............Na....', 13: '........BBBBBBa.....', 14: '......aBBBBBBBBa....', 15: '.......BBBBBBBBa....', 16: '......avBBBBBBva....', 17: '.......vBBBBBva.....', 18: '........BBBBBa......', 19: '........vBBBva......', 20: '......iiivBviii.....', 21: '.....aggggvggha.....', 22: '.....aggggYggha.....', 23: '.....aggYggggha.....', 24: '.....agggggggha.....', 25: '.....ahhYhhhhha.....', 26: '......aaaaaaaa......'}))
    # Tim: Otto's grandson, small, with a helmet that is too big for him
    put('tim', figure({**skin, 'b': '#b0561e', 'c': '#e07a30', 'd': '#f7c8a2', 'f': '#e0a07c', 'g': '#58a8d8', 'h': '#3a78ac', 'i': '#6b4020', 'j': '#8a6a42', 'k': '#6a4e30', 'l': '#3b2a2a',
                       'O': '#e08a1e', 'o': '#a8600f', 'q': '#ffc04a', 'L': '#fffbd8', 'm': '#8d97a8', 'P': '#ef9a86'},
        {4: '......aaaaaaa.......', 5: '.....aqqOOOOOaa.....', 6: '....aqOOOOOOOamLa...', 7: '....aOOOOOOOOamLa...', 8: '....aOOOOOOOOOaa....', 9: '...aoooooooooooooa..', 12: '............P.......'}, kid=True))

    # ---------------------------------------------------------------- camps
    def pic(w, h):
        im = new(w, h); return im, ImageDraw.Draw(im)
    def poly(D, pts, c): D.polygon(pts, fill=rgb(c))

    def tent(name, light, mid, dark, trim, inside='#2a1c24', patch=None):
        """seen from the side: a ridge, a slope with folds, and an open flap on the right"""
        im, D = pic(56, 38)
        for y in range(6, 37):
            f = (y-6)/30; x0, x1 = round(15-13*f), round(40+13*f)
            for x in range(x0, x1+1):
                fold = (x-x0)/(x1-x0)
                c = light if fold < .16 or .34 < fold < .42 else dark if .28 < fold < .34 or .60 < fold < .64 else mid
                im.putpixel((x, y), rgb(c))
            if y in (12, 13, 24, 25):
                for x in range(x0, x1+1): im.putpixel((x, y), rgb(trim if y % 2 == 0 else dark))
        poly(D, [(40, 9), (33, 36), (50, 36)], inside); poly(D, [(40, 9), (33, 36), (29, 36), (38, 9)], light); poly(D, [(41, 9), (50, 36), (53, 36), (42, 8)], dark)
        D.line((38, 9, 29, 36), fill=rgb(dark)); D.rectangle((13, 4, 42, 6), fill=rgb(trim)); D.line((13, 4, 42, 4), fill=rgb(light))
        for x in (14, 41): D.rectangle((x, 1, x+1, 5), fill=rgb('#8a5b37'))
        if patch:
            D.rectangle((14, 28, 19, 33), fill=rgb(patch));
            for x in (13, 15, 17, 19): im.putpixel((x, 27), rgb('#f4e6c4'))
        for x0, y0, x1, y1 in ((2, 35, 0, 37), (53, 35, 55, 37)): D.line((x0, y0, x1, y1), fill=rgb('#d0b077'))
        S[name] = outline(im)
    tent('c_tentnora', '#f7ead0', '#e6cfa2', '#c2a070', '#5f9a48')
    tent('c_tentotto', '#b98a52', '#96683a', '#6e4826', '#4a2f1c', patch='#7c8a56')
    tent('c_tentmila', '#9bd4f2', '#5fa8d8', '#3a78ac', '#f4e6c4')
    # Sami: a cloth roof on poles, open in front, with a rug and cushions
    im, D = pic(56, 38)
    D.rectangle((7, 12, 48, 36), fill=rgb('#5c2f2c')); D.rectangle((7, 12, 48, 15), fill=rgb('#3c1f22'))
    for x in range(9, 48, 5): D.line((x, 16, x, 33), fill=rgb('#6f3a34'))
    for x in (5, 49): D.rectangle((x, 8, x+2, 37), fill=rgb('#8a5b37')); D.line((x, 8, x, 37), fill=rgb('#b9783f'))
    for i in range(8):
        c, d = (('#f4e6c4', '#d5bf92'), ('#e0852e', '#b05f1c'))[i % 2]; x = 3+i*6+(i > 3)
        poly(D, [(x+1, 3), (x+6, 3), (x+6, 11), (x, 11)], c); D.rectangle((x, 11, x+5, 13), fill=rgb(d)); D.line((x+1, 14, x+4, 14), fill=rgb(d))
    D.rectangle((9, 32, 31, 36), fill=rgb('#a3231c')); D.line((9, 32, 31, 32), fill=rgb('#ffd23e')); D.line((9, 35, 31, 35), fill=rgb('#ffd23e'))
    for x, c, l in ((10, '#4050b0', '#6f80e0'), (18, '#2f8a6a', '#58b890')): D.rectangle((x, 27, x+6, 31), fill=rgb(c)); D.line((x+1, 27, x+5, 27), fill=rgb(l))
    S['c_tentsami'] = outline(im)
    # Frida: an igloo of snow blocks with a tunnel
    im, D = pic(56, 34)
    for y in range(2, 34):
        for x in range(1, 42):
            if ((x-21)/20)**2+((y-34)/31)**2 <= 1: im.putpixel((x, y), rgb('#e6f1fa' if (x-21)*.7+(y-20) < 2 else '#bcd2e6'))
    for n, y in enumerate((9, 15, 21, 27)):
        for x in range(0, 42):
            if im.getpixel((x, y))[3]: im.putpixel((x, y), rgb('#93b2d0'))
        for x in range(4+(n % 2)*5, 42, 10):
            for q in range(y+1, y+6):
                if q < 34 and im.getpixel((x, q))[3]: im.putpixel((x, q), rgb('#93b2d0'))
    for y in range(13, 34):
        for x in range(32, 54):
            d = ((x-42)/11)**2+((y-34)/20)**2
            if d <= 1: im.putpixel((x, y), rgb('#1f2c48' if ((x-43)/7)**2+((y-34)/14.5)**2 <= 1 else '#f6fbff' if x < 42 else '#a9c4dc'))
    D.line((10, 8, 15, 5), fill=rgb('#ffffff')); D.line((7, 12, 9, 9), fill=rgb('#ffffff')); D.rectangle((39, 29, 46, 33), fill=rgb('#7a5232')); D.line((39, 29, 46, 29), fill=rgb('#a8764a'))
    S['c_tentfrida'] = outline(im)
    # Pip: tall shelves full of books and bottles, with a round window of stars
    im, D = pic(56, 40)
    D.rectangle((2, 4, 53, 38), fill=rgb('#6b4020')); D.rectangle((1, 2, 54, 5), fill=rgb('#a86d35')); D.line((1, 2, 54, 2), fill=rgb('#d9a260'))
    for y in (7, 18, 29): D.rectangle((5, y, 50, y+8), fill=rgb('#2a1822')); D.rectangle((3, y+9, 52, y+10), fill=rgb('#a86d35')); D.line((3, y+9, 52, y+9), fill=rgb('#c98d4c'))
    cols = ['#c8322f', '#4050b0', '#2f8a6a', '#d99a2b', '#8a5fc0', '#3a78ac', '#e6cfa2']; x, n = 6, 0
    for y in (7, 18, 29):
        x = 6
        while x < 48:
            n += 1; w = (2, 3, 2, 4, 3)[n*7 % 5]; h = (7, 6, 8, 5, 7)[n*3 % 5]
            if y == 7 and 21 < x < 35 or y == 18 and x > 38 or y == 29 and x < 16: x += 1; continue
            c = rgb(cols[n*5 % 7]); D.rectangle((x, y+9-h, x+w-1, y+8), fill=c); D.line((x, y+11-h, x+w-1, y+11-h), fill=rgb('#f4e6c4')); x += w+(n % 4 == 0)
    D.ellipse((22, 6, 34, 17), fill=rgb('#d99a2b')); D.ellipse((23, 7, 33, 16), fill=rgb('#16204a'))
    for p in ((26, 9), (30, 11), (27, 13), (31, 14), (25, 12)): im.putpixel(p, rgb('#fff3b0'))
    for x, c, l in ((41, '#3fd08a', '#b0ffd8'), (46, '#e0508a', '#ffc0dc')): D.rectangle((x, 21, x+3, 26), fill=rgb(c)); D.rectangle((x+1, 19, x+2, 20), fill=rgb('#cdd9e8')); im.putpixel((x, 22), rgb(l))
    D.ellipse((7, 31, 13, 37), fill=rgb('#7fd0f2')); im.putpixel((9, 32), rgb('#ffffff')); im.putpixel((8, 33), rgb('#ffffff'))
    S['c_tentpip'] = outline(im)

    # a lamp on a pole, for every camp
    im, D = pic(14, 36)
    D.rectangle((3, 3, 4, 35), fill=rgb('#8a5b37')); D.line((3, 3, 3, 35), fill=rgb('#b9783f')); D.rectangle((3, 3, 11, 4), fill=rgb('#8a5b37')); D.line((3, 3, 11, 3), fill=rgb('#b9783f')); D.line((5, 7, 7, 5), fill=rgb('#6b4326'))
    D.rectangle((8, 7, 12, 12), fill=rgb('#ffd95c')); D.rectangle((9, 8, 10, 10), fill=rgb('#fffbd8')); D.rectangle((8, 6, 12, 6), fill=rgb('#5d667c')); D.rectangle((8, 13, 12, 13), fill=rgb('#5d667c')); D.line((10, 5, 10, 5), fill=rgb('#5d667c')); D.rectangle((2, 34, 5, 35), fill=rgb('#6b4326'))
    S['c_lamp'] = outline(im)

    # what each of them has beside the tent, standing on the ground
    # Nora's garden grows with every quest: dry earth, sprouts, flowers, a garden in full bloom
    for stage in range(4):
        im, D = pic(46, 22)
        D.rectangle((1, 17, 44, 21), fill=rgb('#6d432b')); D.line((1, 17, 44, 17), fill=rgb('#8a5a3a'))
        for x in range(1, 45, 9): D.rectangle((x, 16, x+1, 21), fill=rgb('#c98d4c'))
        D.line((1, 19, 44, 19), fill=rgb('#a86d35')); D.line((1, 20, 44, 20), fill=rgb('#7c4626'))
        for n, x in enumerate((5, 11, 16, 21, 26, 32, 37, 41)):
            h = (0, 3, 7, 10)[stage]+(0, 1, 2, 3)[stage]*(n*5 % 3 - 1)
            if stage == 0:
                if n % 3 == 0: D.line((x, 14, x+1, 16), fill=rgb('#9a7a3c'))
                continue
            if stage == 2 and n % 2: h = 4
            D.line((x, 16-h, x, 16), fill=rgb('#3f8a38')); im.putpixel((x-1, 16-h//2), rgb('#77cf5d')); im.putpixel((x+1, 15-h//3), rgb('#4faf45'))
            if stage >= 2 and not (stage == 2 and n % 2):
                c = ['#f0384c', '#ffffff', '#ff9a2e', '#7b8cff', '#ffd02e', '#ff6fb5'][n*5 % 6]; y = 15-h
                for a, b in ((0, -1), (-1, 0), (1, 0), (0, 1)): im.putpixel((x+a, y+b), rgb(c))
                im.putpixel((x, y), rgb('#ffe08a' if c != '#ffd02e' else '#8a5a2a'))
        S['c_garden%d' % stage] = outline(im)
    # Otto: an ore cart on a piece of track
    im, D = pic(34, 24)
    for x, y, c in ((7, 6, '#7d8190'), (12, 4, '#f7cda9'), (17, 5, '#9a9eae'), (22, 6, '#ffcb2e'), (10, 8, '#9a9eae'), (15, 8, '#2a2a33'), (20, 8, '#7d8190')): D.ellipse((x-3, y-2, x+3, y+4), fill=rgb(c)); im.putpixel((x-1, y-1), rgb('#ffffff'))
    poly(D, [(2, 9), (30, 9), (27, 18), (5, 18)], '#6b7690'); D.rectangle((1, 8, 31, 10), fill=rgb('#aab3c2')); D.line((1, 10, 31, 10), fill=rgb('#4a5266'))
    for x in (9, 16, 23): D.line((x, 11, x, 17), fill=rgb('#4a5266')); im.putpixel((x+1, 12), rgb('#aab3c2'))
    for x in (6, 20): D.ellipse((x, 16, x+6, 22), fill=rgb('#39404e')); D.rectangle((x+2, 18, x+4, 20), fill=rgb('#8d97a8'))
    D.line((0, 22, 33, 22), fill=rgb('#8d97a8')); S['c_cart'] = outline(im)
    # Mila: fish that hang on a line to dry, and a bucket
    im, D = pic(40, 30)
    for x in (2, 35): D.rectangle((x, 3, x+1, 29), fill=rgb('#8a5b37')); D.line((x, 3, x, 29), fill=rgb('#b9783f'))
    D.line((2, 5, 36, 5), fill=rgb('#e3d2a8'))
    for x, c, l in ((8, '#5f9fc8', '#bfe6fb'), (15, '#e08a50', '#ffd0a0'), (22, '#5f9fc8', '#bfe6fb')):
        D.polygon([(x, 8), (x+2, 11), (x+2, 16), (x, 19), (x-2, 16), (x-2, 11)], fill=rgb(c)); D.line((x-1, 11, x-1, 16), fill=rgb(l)); D.line((x-2, 20, x+2, 20), fill=rgb(c)); D.line((x, 6, x, 8), fill=rgb('#e3d2a8')); im.putpixel((x+1, 10), rgb(K))
    poly(D, [(26, 21), (34, 21), (33, 29), (27, 29)], '#8d97a8'); D.rectangle((26, 21, 34, 22), fill=rgb('#4aa3e0')); D.line((28, 23, 28, 28), fill=rgb('#cdd9e8')); D.arc((26, 14, 34, 27), 180, 360, fill=rgb('#5d667c'))
    S['c_rack'] = outline(im)
    # Frida: a sled with firewood and a blanket
    im, D = pic(38, 20)
    D.arc((28, 7, 36, 18), 270, 90, fill=rgb('#c98d4c')); D.line((2, 18, 32, 18), fill=rgb('#c98d4c')); D.line((2, 17, 32, 17), fill=rgb('#8a5b37'))
    for x in (6, 16, 26): D.rectangle((x, 12, x+1, 17), fill=rgb('#8a5b37'))
    D.rectangle((2, 10, 31, 12), fill=rgb('#a86d35')); D.line((2, 10, 31, 10), fill=rgb('#d9a260'))
    for x, y in ((3, 5), (8, 5), (13, 5), (5, 1), (10, 1)): D.ellipse((x, y, x+4, y+4), fill=rgb('#c58f55'), outline=rgb('#6b4326')); im.putpixel((x+2, y+2), rgb('#8a5b37'))
    D.rectangle((19, 4, 29, 9), fill=rgb('#d23c48')); D.line((19, 4, 29, 4), fill=rgb('#f27a80')); D.line((19, 7, 29, 7), fill=rgb('#ffffff')); S['c_sled'] = outline(im)
    # Sami: a table with an old map, a pot and a pile of books
    im, D = pic(38, 24)
    for x in (5, 30): D.rectangle((x, 13, x+2, 23), fill=rgb('#6b4020'))
    D.rectangle((1, 10, 36, 13), fill=rgb('#a86d35')); D.line((1, 10, 36, 10), fill=rgb('#d9a260')); D.line((1, 13, 36, 13), fill=rgb('#6b4020'))
    D.polygon([(4, 9), (7, 5), (21, 5), (18, 9)], fill=rgb('#f4e6c4')); D.line((8, 8, 12, 6), fill=rgb('#a3231c')); D.line((14, 7, 15, 8), fill=rgb('#a3231c')); D.line((15, 7, 14, 8), fill=rgb('#a3231c'))
    D.ellipse((24, 2, 32, 10), fill=rgb('#c4601a')); D.rectangle((26, 1, 30, 3), fill=rgb('#e0852e')); D.line((25, 6, 31, 6), fill=rgb('#ffd23e')); im.putpixel((26, 5), rgb('#ffb070')); S['c_table'] = outline(im)
    # Pip: a kettle that bubbles. Two pictures
    for i in range(2):
        im, D = pic(28, 28)
        for x in (4, 20): D.line((x, 24, x+3, 27), fill=rgb('#8a5b37'))
        D.rectangle((6, 25, 21, 27), fill=rgb('#6b4326')); D.polygon([(8, 25), (11, 20+i), (13, 23), (16, 19+i*2), (19, 25)], fill=rgb('#ff9a3a')); D.polygon([(11, 25), (13, 22+i), (16, 25)], fill=rgb('#ffe27a'))
        D.ellipse((3, 8, 24, 23), fill=rgb('#39404e')); D.arc((3, 8, 24, 23), 120, 220, fill=rgb('#6b7690')); D.rectangle((3, 7, 24, 11), fill=rgb('#5d667c')); D.line((3, 7, 24, 7), fill=rgb('#aab3c2')); D.rectangle((5, 8, 22, 9), fill=rgb('#58d890'))
        for x, y, r in (((8, 5, 2), (15, 3, 1), (18, 6, 2)), ((10, 3, 1), (13, 6, 2), (19, 4, 1)))[i]: D.ellipse((x-r, y-r, x+r, y+r), fill=rgb('#8ff0b8')); im.putpixel((x-r//2, y-r//2), rgb('#e0fff0'))
        S['c_kettle%d' % i] = outline(im)
    im, D = pic(16, 16)  # drawn on the top block of Frida's snowman
    for p in ((5, 5), (6, 5), (5, 6), (6, 6), (10, 5), (11, 5), (10, 6), (11, 6), (4, 11), (6, 12), (8, 12), (10, 12), (12, 11)): im.putpixel(p, rgb('#26263a'))
    D.polygon([(8, 7), (15, 9), (8, 10)], fill=rgb('#ff8a2a')); S['c_snowface'] = im
    # marks above the head: a new quest, and a quest that is ready to hand in
    im, D = pic(7, 14); D.rectangle((2, 1, 4, 8), fill=rgb('#ffd23e')); D.line((2, 1, 2, 7), fill=rgb('#fff3b0')); D.rectangle((2, 10, 4, 12), fill=rgb('#ffd23e')); S['m_new'] = outline(im)
    im, D = pic(14, 12); D.line((2, 6, 5, 9), fill=rgb('#7dff8a'), width=3); D.line((5, 9, 11, 2), fill=rgb('#7dff8a'), width=3); S['m_ready'] = outline(im)
    # the quest book on the screen
    im, D = pic(20, 20)
    D.rectangle((3, 2, 16, 17), fill=rgb('#8c2a22')); D.rectangle((3, 2, 5, 17), fill=rgb('#5f1713')); D.line((6, 2, 16, 2), fill=rgb('#c8524a')); D.rectangle((5, 15, 16, 16), fill=rgb('#f4e6c4')); D.line((5, 17, 16, 17), fill=rgb('#5f1713'))
    D.rectangle((10, 5, 11, 9), fill=rgb('#ffd23e')); D.rectangle((10, 11, 11, 12), fill=rgb('#ffd23e')); S['u_book'] = outline(im, rgb('#26150c'))
