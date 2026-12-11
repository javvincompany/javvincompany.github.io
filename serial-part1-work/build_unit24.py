#!/usr/bin/env python3
"""The Power of Desire serialization: Chapter 3, third section,
'Turning Decay into Delicacies' / '化腐朽为神奇'
(unit 24, ZH + EN).

Sources: ZH EPUB ebook-zh-kdp.epub, EN EPUB ebook-en-kdp.epub,
file EPUB/unit07.xhtml (105 elements each). Heading at element 43
(ZH h4 / EN h2); body elements 44-62; next heading at 63.

Figure: element 60 (Figure 3-4), caption at 61. ZH and EN EPUB
images are byte-identical (verified by the script's assert, unit 22
precedent), so one shared asset per figure. Caption parentheticals
holding the photo credit ('（作者拍摄）' / 'Photograph by the
author.') are split out into fig-notes, per the unit 1
'inventing-on-the-move' precedent.

Counts (verified 2026-12-10 before writing): ZH 2,288 chars all <p>
incl. caption -- under the 2,500 split line, single article, no split.
EN 1,164 words.

Metadata (following the unit 23 pattern; guide <= 160 chars and
contains the keyword; keywords checked 2026-12-10 against the master
keyword table: '发酵' / 'fermentation' appear nowhere as main
keywords -- the master table row 24 has blank keyword cells, so these
are proposed here for her confirmation; '盐' / 'salt' is the section's
other half and the fallback keyword if she prefers it):
  slug:    turning-decay-into-delicacies
  ZH title: 发酵：化腐朽为神奇
  EN title: Fermentation: Turning Decay into Delicacies (43 chars)
  ZH kw:   发酵
  EN kw:   fermentation

This script writes ONLY the two draft article fragments
articles-src/zh-power-of-desire-turning-decay-into-delicacies.html and
articles-src/en-power-of-desire-turning-decay-into-delicacies.html, plus
the shared figure asset. It does NOT update serial-units.json,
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
    suf = '（作者拍摄）。'
    if t.endswith(suf):
        return t[:-len(suf)] + '。', '作者拍摄。'
    raise AssertionError('unparsable ZH caption: %r' % t)

def split_en_caption(t):
    """Split an EN caption: trailing photo-credit sentence -> fig-note."""
    suf = ' Photograph by the author.'
    if t.endswith(suf):
        return t[:-len(suf)], suf.strip()
    raise AssertionError('unparsable EN caption: %r' % t)

FIG_CAP_RE_ZH = re.compile(r'^图3-(\d+)：(.+)$')
FIG_CAP_RE_EN = re.compile(r'^Figure 3-(\d+)\. (.+)$')

def render_section(els, lang):
    """Render body elements (body + 1 figure) to article HTML."""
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

# ---------------------------------------------------------------- unit 24
SLUG = 'turning-decay-into-delicacies'
SECTITLE_ZH = '化腐朽为神奇'
SECTITLE_EN = 'Turning Decay into Delicacies'
TITLE_ZH = '发酵：化腐朽为神奇'
TITLE_EN = 'Fermentation: Turning Decay into Delicacies'
KW_ZH = '发酵'
KW_EN = 'fermentation'
DECK_ZH = ('盐能调味，也能保存食物，还曾是国家财政的支柱；而在与腐败的长期斗争中，'
           '人们学会了让微生物帮忙：做酱、酿酒、制酪，把容易坏掉的东西变成美味。')
DECK_EN = ('Salt seasons food, preserves it, and once anchored state finance; in the '
           'long struggle against spoilage, people also learned to enlist microbes — '
           'making sauces, wine, and cheese, and turning what spoils into delicacies.')
GUIDE_ZH = ('发酵：从盐铁官营与盐铁之争，到做酱、酿酒、制酪与窖藏，看人们怎样把容易'
            '腐坏的食物变成美味——《欲望的力量》第三章。')
GUIDE_EN = ('Fermentation: from salt monopoly to sauces, wine, cheese, and cellaring — '
            'how spoilage became delicacy. The Power of Desire, Chapter 3.')
KWSTR_ZH = ('发酵, 欲望的力量, 董洁林, 食盐, 盐铁论, 酿酒, 酱油, 奶酪, 科技创新简史')
KWSTR_EN = ('fermentation, The Power of Desire, Jielin Dong, salt, salt monopoly, '
            'winemaking, soy sauce, cheese, history of innovation')
BUY_ZH = ('<div class="prod-actions"><a class="buy-btn" href="https://payhip.com/b/ioAfP" '
          'rel="noopener" target="_blank"><span>购买电子书 · $12.99</span></a></div>')
BUY_EN = ('<div class="prod-actions"><a class="buy-btn" href="https://payhip.com/b/LdW15" '
          'rel="noopener" target="_blank"><span>Buy the eBook · $12.99</span></a>'
          '<a class="buy-btn" href="https://www.amazon.com/dp/1602670315" '
          'rel="noopener" target="_blank"><span>Buy the Paperback · $29.99</span></a></div>')
PUB_ZH = ('<p class="pub-note">本文选自《欲望的力量：人类科技创新简史》（第二版）第 3 章——化腐朽为神奇。'
          '上一篇：<a href="articles-power-of-desire-the-great-divergence-between-grain-and-flour.html">“粒食和粉食大分流”</a>；'
          '下一篇：吃货的万众创新（待续）。连载总索引见'
          '<a href="serial-power-of-desire.html">《欲望的力量》连载总索引</a>。</p>')
PUB_EN = ('<p class="pub-note">This article is from Chapter 3, The Inventive World of Food Lovers, of '
          '<em>The Power of Desire: A Brief History of Scientific &amp; Technological Innovation</em> '
          '(second edition) — Turning Decay into Delicacies. Previous: '
          '<a href="articles-power-of-desire-the-great-divergence-between-grain-and-flour.html">The Great Divergence between Grain and Flour</a>. '
          'Next: Innovation in Every Kitchen (to follow). See the '
          '<a href="serial-power-of-desire.html">full serialization index</a>.</p>')

for epub_path, lang, title, sectitle, deck, pub, buy in (
        (ZH_EPUB, 'zh', TITLE_ZH, SECTITLE_ZH, DECK_ZH, PUB_ZH, BUY_ZH),
        (EN_EPUB, 'en', TITLE_EN, SECTITLE_EN, DECK_EN, PUB_EN, BUY_EN)):
    z = zipfile.ZipFile(epub_path)
    doc = lh.fromstring(z.read('EPUB/unit07.xhtml'))
    els = list(doc.find('.//body'))
    assert len(els) == 105, len(els)
    assert clean(''.join(els[43].itertext())) == sectitle, els[43]
    assert els[43].tag == ('h4' if lang == 'zh' else 'h2'), els[43].tag
    assert clean(''.join(els[63].itertext())) == ('吃货的万众创新' if lang == 'zh'
                                                  else 'Innovation in Every Kitchen'), els[63]
    body, stats = render_section(els[44:63], lang)
    # char count over ALL <p> elements (unit 21 method, captions included)
    nchars_all = sum(len(clean(''.join(el.itertext())).replace(' ', ''))
                     for el in els[44:63] if el.tag == 'p')
    if lang == 'zh':
        assert nchars_all < 2500, 'over split line: %d' % nchars_all
    byline = '董洁林' if lang == 'zh' else 'Jielin Dong'
    lines = ['<div>',
             '<h3>%s</h3>' % htmllib.escape(sectitle),
             '<p class="article-deck">%s</p>' % htmllib.escape(deck),
             '<p class="byline">%s</p>' % byline] + body + [pub, buy, '</div>']
    fname = SRC / ('%s-power-of-desire-%s.html' % (lang, SLUG))
    fname.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('unit 24 %s: %s | paras=%d figs=%d chars(body p)=%d chars(all p)=%d words=%d'
          % (lang, fname.name, stats['paras'], stats['figs'],
             stats['chars'], nchars_all, stats['words']))
    print('  title len:', len(title), '| guide len:', len(GUIDE_ZH if lang == 'zh' else GUIDE_EN),
          '| guide contains kw:', (KW_ZH if lang == 'zh' else KW_EN).lower() in
          (GUIDE_ZH if lang == 'zh' else GUIDE_EN).lower())
    print('  TITLE:', title)
    print('  GUIDE:', GUIDE_ZH if lang == 'zh' else GUIDE_EN)
    print('  KWSTR:', KWSTR_ZH if lang == 'zh' else KWSTR_EN)
