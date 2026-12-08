#!/usr/bin/env python3
"""The Power of Desire serialization: Chapter 3, first section,
'Pottery, Porcelain, and China' / '陶器、瓷器和China' (unit 22, ZH + EN).

Sources: ZH EPUB ebook-zh-kdp.epub, EN EPUB ebook-en-kdp.epub,
file EPUB/unit07.xhtml (105 elements each). Heading at element 6
(ZH h4 / EN h2); body elements 7-25; next heading at 26.
Chapter intro (elements 2-5) NOT included, per the unit 16 precedent
(chapter 3's first section starts at its own heading).

Figures: elements 8 and 10 (Figure 3-1, Figure 3-2), captions at 9
and 11. ZH and EN EPUB images are byte-identical (verified
2026-12-08: img_21_000.jpg 110,053 bytes md5 f5b4a68a6ba5;
img_21_001.jpg 95,023 bytes md5 6aa9391f0410), so one shared asset
per figure (the unit 12 precedent). Caption parentheticals holding
the photo credit ('作者摄于中国国家博物馆' / 'Photograph(s) by the
author at the National Museum of China') are split out into
fig-notes, per the unit 1 'inventing-on-the-move' precedent; the
descriptive '(修复器)' stays in the Figure 3-1 caption.

Counts (verified 2026-12-08): ZH 1,826 chars body paragraphs
(excl. captions), 1,920 incl. captions -- both under the 2,500 split
line, single article, no split.

Metadata (following the unit 21 pattern; title <= 60 chars, guide
<= 160 chars and contains the keyword; keywords user-confirmed
2026-12-08 and checked against the master keyword table: '陶器瓷器'
/ 'pottery and porcelain' appear nowhere else):
  slug:    pottery-porcelain-and-china
  ZH title: 陶器瓷器：陶器、瓷器和China
  EN title: Pottery and Porcelain: Pottery, Porcelain, and China (52 chars)
  ZH kw:   陶器瓷器
  EN kw:   pottery and porcelain

This script writes ONLY the two draft article fragments
articles-src/zh-power-of-desire-pottery-porcelain-and-china.html and
articles-src/en-power-of-desire-pottery-porcelain-and-china.html, plus
the two shared figure assets. It does NOT update serial-units.json,
the keyword master table, or build_pages.py, does NOT build/deploy
the site, and does NOT submit to Search Console.
"""
import re, zipfile, html as htmllib
from pathlib import Path
from lxml import html as lh

ZH_EPUB = '/home/hatch/workspace/goals/book-kdp-paperback-listing/files/ebook-zh-kdp.epub'
EN_EPUB = '/home/hatch/workspace/kdp-package-20261028/kindle/ebook-en-kdp.epub'
WEB = Path('/home/hatch/workspace/website')
SRC = WEB / 'articles-src'
ASSETS = WEB / 'assets' / 'articles'
X = '{http://www.w3.org/1999/xhtml}'

def clean(t):
    return ' '.join(t.split())

def inline_html(el):
    out = []
    def walk(node):
        if node.text:
            out.append(htmllib.escape(node.text))
        for ch in node:
            tag = ch.tag.replace(X, '')
            if tag in ('i', 'em', 'b', 'strong', 'sup', 'sub'):
                out.append('<%s>' % tag); walk(ch); out.append('</%s>' % tag)
            elif tag == 'a' and ch.get('href'):
                href = ch.get('href')
                if href.startswith('#'):
                    walk(ch)
                else:
                    out.append('<a href="%s">' % htmllib.escape(href, quote=True))
                    walk(ch); out.append('</a>')
            elif tag == 'br':
                out.append('<br/>')
            else:
                walk(ch)
            if ch.tail:
                out.append(htmllib.escape(ch.tail))
    walk(el)
    return ''.join(out)

def split_zh_caption(t):
    """Split a ZH caption: photo-credit parenthetical -> fig-note."""
    suf1 = '（修复器，作者摄于中国国家博物馆）。'
    suf2 = '（作者摄于中国国家博物馆）。'
    if t.endswith(suf1):
        return t[:-len(suf1)] + '（修复器）。', '作者摄于中国国家博物馆。'
    if t.endswith(suf2):
        return t[:-len(suf2)] + '。', '作者摄于中国国家博物馆。'
    raise AssertionError('unparsable ZH caption: %r' % t)

def split_en_caption(t):
    """Split an EN caption: trailing photo-credit sentence -> fig-note."""
    for suf in (' Photograph by the author at the National Museum of China.',
                ' Photographs by the author at the National Museum of China.'):
        if t.endswith(suf):
            return t[:-len(suf)], suf.strip()
    raise AssertionError('unparsable EN caption: %r' % t)

FIG_CAP_RE_ZH = re.compile(r'^图3-(\d+)：(.+)$')
FIG_CAP_RE_EN = re.compile(r'^Figure 3-(\d+)\. (.+)$')

def render_section(els, lang):
    """Render elements 7-25 (body + 2 figures) to article HTML."""
    out = []
    stats = {'paras': 0, 'figs': 0, 'chars': 0, 'words': 0}
    i = 0
    while i < len(els):
        el = els[i]
        if el.tag == 'figure':
            img = el.find('.//img')
            src = img.get('src').split('/')[-1]
            assert i + 1 < len(els) and els[i + 1].tag == 'p', 'figure without caption'
            cap_raw = clean(''.join(els[i + 1].itertext()))
            if lang == 'zh':
                cap, note = split_zh_caption(cap_raw)
                m = FIG_CAP_RE_ZH.match(cap)
                assert m, 'unparsable ZH caption: %r' % cap
                fignum, alt = m.group(1), m.group(2)
            else:
                cap, note = split_en_caption(cap_raw)
                m = FIG_CAP_RE_EN.match(cap)
                assert m, 'unparsable EN caption: %r' % cap
                fignum, alt = m.group(1), m.group(2)
            asset = ASSETS / ('power-of-desire-fig-3-%s.jpg' % fignum)
            for epub_path in (ZH_EPUB, EN_EPUB):
                z = zipfile.ZipFile(epub_path)
                data = z.read('EPUB/images/' + src)
                if not asset.exists():
                    asset.write_bytes(data)
                    print('  asset:', asset.name, asset.stat().st_size, 'bytes')
                else:
                    assert asset.read_bytes() == data, 'asset mismatch for %s' % asset.name
            out.append('<p class="fig-caption">%s</p>' % htmllib.escape(cap))
            out.append('<figure class="article-fig"><img loading="lazy" src="../assets/articles/%s" alt="%s"/></figure>'
                       % (asset.name, htmllib.escape(alt, quote=True)))
            out.append('<p class="fig-note">%s</p>' % htmllib.escape(note))
            stats['figs'] += 1
            i += 2
            continue
        if el.tag == 'p':
            out.append('<p>%s</p>' % inline_html(el))
            t = clean(''.join(el.itertext()))
            stats['chars'] += len(t.replace(' ', ''))
            stats['words'] += len(t.split())
            stats['paras'] += 1
            i += 1
            continue
        raise AssertionError('unhandled element: %s' % el.tag)
    return out, stats

# ---------------------------------------------------------------- unit 22
SLUG = 'pottery-porcelain-and-china'
SECTITLE_ZH = '陶器、瓷器和China'
SECTITLE_EN = 'Pottery, Porcelain, and China'
TITLE_ZH = '陶器瓷器：陶器、瓷器和China'
TITLE_EN = 'Pottery and Porcelain: Pottery, Porcelain, and China'
KW_ZH = '陶器瓷器'
KW_EN = 'pottery and porcelain'
DECK_ZH = ('陶器看似平常之物，它的发明却算得上惊天动地——两万年前仙人洞的陶片，'
           '是目前所知年代最早的一批陶器遗存。')
DECK_EN = ('Most culinary inventions are ordinary things, but the invention of pottery '
           'was extraordinary — sherds from Xianrendong Cave, some twenty thousand '
           'years old, are among the earliest pottery known.')
GUIDE_ZH = ('陶器瓷器：从两万年前仙人洞的陶片，到釉与高温烧成带来的瓷器，再到中国瓷器'
            '远销海外——《欲望的力量》第三章。')
GUIDE_EN = ('Pottery and porcelain: from twenty-thousand-year-old sherds at Xianrendong '
            'Cave to glazed porcelain traded around the world — The Power of Desire, '
            'Chapter 3.')
KWSTR_ZH = ('陶器瓷器, 欲望的力量, 董洁林, 陶器, 瓷器, China, 釉, 窑, 科技创新简史')
KWSTR_EN = ('pottery and porcelain, The Power of Desire, Jielin Dong, pottery, '
            'porcelain, China, ceramics, kiln, glaze, history of innovation')
BUY_ZH = ('<div class="prod-actions"><a class="buy-btn" href="https://payhip.com/b/ioAfP" '
          'rel="noopener" target="_blank"><span>购买电子书 · $12.99</span></a></div>')
BUY_EN = ('<div class="prod-actions"><a class="buy-btn" href="https://payhip.com/b/LdW15" '
          'rel="noopener" target="_blank"><span>Buy the eBook · $12.99</span></a>'
          '<a class="buy-btn" href="https://www.amazon.com/dp/1602670315" '
          'rel="noopener" target="_blank"><span>Buy the Paperback · $29.99</span></a></div>')
PUB_ZH = ('<p class="pub-note">本文选自《欲望的力量：人类科技创新简史》（第二版）第 3 章——陶器、瓷器和China。'
          '上一篇：<a href="articles-power-of-desire-getting-more-food-from-the-land.html">“向土地要更多粮食”</a>；'
          '下一篇：粒食和粉食大分流（待续）。连载总索引见'
          '<a href="serial-power-of-desire.html">《欲望的力量》连载总索引</a>。</p>')
PUB_EN = ('<p class="pub-note">This article is from Chapter 3, The Inventive World of Food Lovers, of '
          '<em>The Power of Desire: A Brief History of Scientific &amp; Technological Innovation</em> '
          '(second edition) — Pottery, Porcelain, and China. Previous: '
          '<a href="articles-power-of-desire-getting-more-food-from-the-land.html">Getting More Food from the Land</a>. '
          'Next: The Great Divergence between Grain and Flour (to follow). See the '
          '<a href="serial-power-of-desire.html">full serialization index</a>.</p>')

for epub_path, lang, title, sectitle, deck, pub, buy in (
        (ZH_EPUB, 'zh', TITLE_ZH, SECTITLE_ZH, DECK_ZH, PUB_ZH, BUY_ZH),
        (EN_EPUB, 'en', TITLE_EN, SECTITLE_EN, DECK_EN, PUB_EN, BUY_EN)):
    z = zipfile.ZipFile(epub_path)
    doc = lh.fromstring(z.read('EPUB/unit07.xhtml'))
    els = list(doc.find('.//body'))
    assert len(els) == 105, len(els)
    assert clean(''.join(els[6].itertext())) == sectitle, els[6]
    assert els[6].tag == ('h4' if lang == 'zh' else 'h2'), els[6].tag
    assert clean(''.join(els[26].itertext())) == ('粒食和粉食大分流' if lang == 'zh'
                                                  else 'The Great Divergence between Grain and Flour'), els[26]
    body, stats = render_section(els[7:26], lang)
    # char count over ALL <p> elements (unit 21 method, captions included)
    nchars_all = sum(len(clean(''.join(el.itertext())).replace(' ', ''))
                     for el in els[7:26] if el.tag == 'p')
    if lang == 'zh':
        assert nchars_all < 2500, 'over split line: %d' % nchars_all
    byline = '董洁林' if lang == 'zh' else 'Jielin Dong'
    lines = ['<div>',
             '<h3>%s</h3>' % htmllib.escape(sectitle),
             '<p class="article-deck">%s</p>' % htmllib.escape(deck),
             '<p class="byline">%s</p>' % byline] + body + [pub, buy, '</div>']
    fname = SRC / ('%s-power-of-desire-%s.html' % (lang, SLUG))
    fname.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('unit 22 %s: %s | paras=%d figs=%d chars(body p)=%d chars(all p)=%d words=%d'
          % (lang, fname.name, stats['paras'], stats['figs'],
             stats['chars'], nchars_all, stats['words']))
    print('  title len:', len(title), '| guide len:', len(GUIDE_ZH if lang == 'zh' else GUIDE_EN),
          '| guide contains kw:', (KW_ZH if lang == 'zh' else KW_EN).lower() in
          (GUIDE_ZH if lang == 'zh' else GUIDE_EN).lower())
    print('  TITLE:', title)
    print('  GUIDE:', GUIDE_ZH if lang == 'zh' else GUIDE_EN)
    print('  KWSTR:', KWSTR_ZH if lang == 'zh' else KWSTR_EN)
