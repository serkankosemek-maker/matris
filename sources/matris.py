"""Matris ailesini üretir: python matris.py ../fonts  →  fonts/ttf ve fonts/woff2 (2 font)

Her harf bir kod: harf, gerçek bir DataMatrix gibi çerçevelenir. Sol ve alt kenarda bulucu "L", üst ve sağ kenarda
saat izi (bir koyu, bir açık modül). Harf iskeleti Modul ile ortaktır (glifler.py, genis.py); 1 modül = 90 birim.
  Matris      çerçeve ve harf
  Matris Kod  harfin çevresindeki boş alan veri noktalarıyla dolar; her harfin 4 kodlu biçimi vardır, calt yazarken
              bunları sırayla değiştirir, yan yana iki aynı harf aynı kodu taşımaz
Veri noktaları sabit tohumla üretilir; her derleme bayt bayt aynı fontu verir. Sözcükler okunur ama kodlar
okutulamaz: bu bir yazı biçimidir, barkod değil. İç adlar ASCII'dir (Google Fonts kuralı)."""
import os, sys, random
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import ttProgram
from build import pixels, trace
from genis import full_set, MARKS
import build_pro as bp

FAMILY = 'Matris'   # proje adı (telif satırı)
VERSION = '1.000'
REPO = 'https://github.com/serkankosemek-maker/matris'
U = 90              # 1 modül = 90 birim
UPM = 2048
Y_BOT, Y_TOP = -6, 15       # çerçeve satırları (dahil); iç alan -4..13
LINE_ASC, LINE_DESC = 1920, -640   # satır aralığı 1,25 em (Google Fonts en az 1,2 ister); çerçeve −540…1440
DESC = 'Matris: every letter framed like a DataMatrix code, with an L finder and a clock track. Matris Kod fills the frame with data dots.'
STYLES = [('Matris', False), ('Matris Kod', True)]
NALT = 4

def frame(top, rows, noise=None):
    """(top, rows) -> çerçeveli bitmap (top=Y_TOP+1, satırlar yukarıdan aşağı)"""
    w = len(rows[0]); W = w + 4
    if W % 2: W += 1
    H = Y_TOP - Y_BOT + 1
    grid = [['.'] * W for _ in range(H)]
    def put(x, y, c='#'):
        r = Y_TOP - y
        if 0 <= r < H and 0 <= x < W: grid[r][x] = c
    for x in range(W): put(x, Y_BOT)                     # alt L
    for y in range(Y_BOT, Y_TOP + 1): put(0, y)          # sol L
    for x in range(W):                                   # üst saat izi
        if x % 2 == 0: put(x, Y_TOP)
    for y in range(Y_BOT, Y_TOP + 1):                    # sağ saat izi (alttan koyu başlar)
        if (y - Y_BOT) % 2 == 0: put(W - 1, y)
    ox = 2 + (W - 4 - w) // 2
    letter = set()
    for j, r in enumerate(rows):
        y = top - j - 1
        for i, c in enumerate(r):
            if c == '#': put(ox + i, y); letter.add((ox + i, y))
    if noise is not None:
        rng = random.Random(noise)
        near = {(x + dx, y + dy) for (x, y) in letter for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
        for y in range(Y_BOT + 2, Y_TOP - 1):
            for x in range(2, W - 2):
                if (x, y) not in near and rng.random() < 0.30: put(x, y)
    frame.last = (ox, w, top)
    return (Y_TOP + 1, [''.join(r) for r in grid])

def glyph(top, rows):
    px, w = pixels(top, rows); pen = TTGlyphPen(None)
    for loop in trace(px):
        pts = [(x * U, y * U) for (x, y) in loop]
        pen.moveTo(pts[0]); [pen.lineTo(p) for p in pts[1:]]; pen.closePath()
    return pen.glyph(), w



def build(family, coded, path):
    G, _ = full_set()
    order = ['.notdef', 'space']; cmap = {32: 'space', 0xA0: 'space'}; glyphs = {}; adv = {}
    p = TTGlyphPen(None)
    p.moveTo((90, Y_BOT * U)); p.lineTo((90, (Y_TOP + 1) * U)); p.lineTo((900, (Y_TOP + 1) * U)); p.lineTo((900, Y_BOT * U)); p.closePath()
    p.moveTo((180, (Y_BOT + 1) * U)); p.lineTo((810, (Y_BOT + 1) * U)); p.lineTo((810, Y_TOP * U)); p.lineTo((180, Y_TOP * U)); p.closePath()
    glyphs['.notdef'] = p.glyph(); adv['.notdef'] = 1000
    glyphs['space'] = TTGlyphPen(None).glyph(); adv['space'] = 6 * U
    alts = []; anchors = {}; names = {}
    for ch, (top, rows) in G.items():
        if ch in MARKS: continue
        name = bp.gname(ch); names[ch] = name; cmap[ord(ch)] = name
        if ch == '-': cmap[0x2010] = name; cmap[0x2011] = name
        variants = [name] + ([f'{name}.a{i}' for i in range(1, NALT)] if coded else [])
        if coded: alts.append(name)
        for i, n in enumerate(variants):
            ft, fr = frame(top, rows, noise=f'{ch}-{i}' if coded else None)
            g, w = glyph(ft, fr); glyphs[n] = g; order.append(n); adv[n] = (w + 1) * U
            ox, lw, ltop = frame.last
            if ch.isalpha(): anchors[n] = (int((ox + lw / 2) * U), (ltop + 1) * U)
    marks = []
    for ch, (top, rows) in MARKS.items():
        aw = len(rows[0]); n = bp.gname(ch); names[ch] = n
        px, w = pixels(top, rows); pen = TTGlyphPen(None)
        for loop in trace(px):
            pts = [(x * U, y * U) for (x, y) in loop]; pen.moveTo(pts[0]); [pen.lineTo(q) for q in pts[1:]]; pen.closePath()
        glyphs[n] = pen.glyph(); order.append(n); adv[n] = 0; cmap[ord(ch)] = n; marks.append((n, ord(ch), top, len(rows), aw))

    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap); fb.setupGlyf(glyphs)
    glyf = fb.font['glyf']; hm = {}
    for n in order:
        g = glyf[n]; g.recalcBounds(glyf); hm[n] = (adv[n], g.xMin if g.numberOfContours else 0)
    fb.setupHorizontalMetrics(hm)
    gl = [glyf[n] for n in order if glyf[n].numberOfContours]
    ymax, ymin = max(g.yMax for g in gl), min(g.yMin for g in gl)
    assert ymax <= LINE_ASC and ymin >= LINE_DESC, (ymax, ymin)
    fb.setupHorizontalHeader(ascent=LINE_ASC, descent=LINE_DESC, lineGap=0)
    ps = family.replace(' ', '') + '-Regular'
    fb.setupNameTable({'copyright': f'Copyright 2026 The {FAMILY} Project Authors ({REPO})',
                       'familyName': family, 'styleName': 'Regular', 'uniqueFontIdentifier': f'{VERSION};BKYP;{ps}',
                       'fullName': f'{family} Regular', 'version': f'Version {VERSION}', 'psName': ps,
                       'manufacturer': 'barkodyap.com', 'designer': 'Serkan KÖSEMEK', 'description': DESC,
                       'vendorURL': REPO, 'designerURL': 'https://barkodyap.com',
                       'licenseDescription': 'This Font Software is licensed under the SIL Open Font License, Version 1.1. '
                                             'This license is available with a FAQ at: https://openfontlicense.org',
                       'licenseInfoURL': 'https://openfontlicense.org'}, mac=False)
    fb.setupOS2(version=4, usWeightClass=400, usWidthClass=5, fsType=0, achVendID='BKYP', fsSelection=0x40 | 0x80,
                sTypoAscender=LINE_ASC, sTypoDescender=LINE_DESC, sTypoLineGap=0,
                usWinAscent=max(LINE_ASC, ymax), usWinDescent=max(-LINE_DESC, -ymin),
                sxHeight=7 * U, sCapHeight=10 * U, usDefaultChar=0, usBreakChar=32,
                panose={'bFamilyType': 2, 'bSerifStyle': 11, 'bWeight': 5, 'bProportion': 3, 'bContrast': 2, 'bStrokeVariation': 2,
                        'bArmStyle': 3, 'bLetterForm': 2, 'bMidline': 2, 'bXHeight': 4})
    fb.setupPost(isFixedPitch=0, underlinePosition=-7 * U, underlineThickness=U)
    fb.setupHead(unitsPerEm=UPM, fontRevision=float(VERSION))
    prep = newTable('prep'); prep.program = ttProgram.Program()
    prep.program.fromAssembly(['PUSHW[ ]', '511', 'SCANCTRL[ ]', 'PUSHB[ ]', '4', 'SCANTYPE[ ]']); fb.font['prep'] = prep
    gasp = newTable('gasp'); gasp.version = 1; gasp.gaspRange = {0xFFFF: 0x000F}; fb.font['gasp'] = gasp

    mark_names = [m[0] for m in marks]
    TOP = [m for m in marks if m[1] not in (0x326, 0x327, 0x328)]
    fea = "languagesystem DFLT dflt;\nlanguagesystem latn dflt;\n"
    fea += (f"table GDEF {{ GlyphClassDef [{' '.join(n for n in order if n not in mark_names and n != '.notdef')}], , "
            f"[{' '.join(mark_names)}], ; }} GDEF;\n")
    for (n, cp, top, nr, aw) in marks:
        cx = int(aw / 2 * U)
        if (n, cp, top, nr, aw) in TOP: fea += f"markClass {n} <anchor {cx} {(top - nr) * U}> @TOP;\n"
        else: fea += f"markClass {n} <anchor {cx} {top * U}> @BOT;\n"
    fea += "feature mark {\n" + ''.join(f"  pos base {n} <anchor {ax} {ay}> mark @TOP <anchor {ax} 0> mark @BOT;\n"
                                        for n, (ax, ay) in anchors.items()) + "} mark;\n"
    fea += "feature mkmk {\n" + ''.join(f"  pos mark {n} <anchor {int(aw / 2 * U)} {(top + 1) * U}> mark @TOP;\n"
                                        for (n, cp, top, nr, aw) in TOP) + "} mkmk;\n"
    fea += (f"lookup DOTLESS {{ sub {names['i']} by {names['ı']}; sub {names['j']} by {names['ȷ']}; }} DOTLESS;\n"
            f"feature ccmp {{ sub [{names['i']} {names['j']}]' lookup DOTLESS [{' '.join(m[0] for m in TOP)}]; }} ccmp;\n")
    if coded:
        A = [' '.join(f'{n}.a{i}' for n in alts) for i in range(1, NALT)]
        fea += f"@D = [{' '.join(alts)}];\n" + ''.join(f"@A{i} = [{A[i - 1]}];\n" for i in range(1, NALT))
        fea += "feature calt {\n  sub @D @D' by @A1;\n  sub @A1 @D' by @A2;\n  sub @A2 @D' by @A3;\n} calt;\n"
    addOpenTypeFeaturesFromString(fb.font, fea)
    os2 = fb.font['OS/2']; os2.recalcUnicodeRanges(fb.font); os2.recalcCodePageRanges(fb.font)
    os2.usFirstCharIndex = min(cmap); os2.usLastCharIndex = min(max(cmap), 0xFFFF)
    fb.font['head'].created = fb.font['head'].modified = 0x0000_0000_E3C2_5A80
    fb.save(path)
    f = TTFont(path, recalcTimestamp=False); f.flavor = 'woff2'; f.save(path.replace('/ttf/', '/woff2/').replace('.ttf', '.woff2'))
    return len(order)


if __name__ == '__main__':
    # feaLib tabloları kümelerin sırasına göre yerleştirir; sabit hash tohumu her derlemede bayt bayt aynı dosyayı verir
    if os.environ.get('PYTHONHASHSEED') != '0':
        os.environ['PYTHONHASHSEED'] = '0'; os.execv(sys.executable, [sys.executable] + sys.argv)
    out = sys.argv[1] if len(sys.argv) > 1 else '../fonts'
    os.makedirs(out + '/ttf', exist_ok=True); os.makedirs(out + '/woff2', exist_ok=True)
    for family, coded in STYLES:
        ps = family.replace(' ', '') + '-Regular'
        print(ps, build(family, coded, f'{out}/ttf/{ps}.ttf'), 'glif')
