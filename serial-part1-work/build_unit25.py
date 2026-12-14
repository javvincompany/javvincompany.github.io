#!/usr/bin/env python3
"""The Power of Desire serialization: Chapter 3, fourth (last) section,
'Innovation in Every Kitchen' / '吃货的万众创新' (unit 25, ZH + EN).

Sources: ZH EPUB ebook-zh-kdp.epub, EN EPUB ebook-en-kdp.epub,
file EPUB/unit07.xhtml (105 elements each). Heading at element 63
(ZH h4 / EN h2); body elements 64-77; references heading at 78
('主要参考文献' / 'Selected References') -- excluded, following the
chapter-final precedent of units 14 and 21 (body ends before the
references heading; references are not serialized with the section).

Figure: element 67 (Figure 3-5), caption at 68. ZH img_21_004.jpg
(62,341 bytes) and EN img_21_004.jpg (62,309 bytes), both 650x487,
are NOT byte-identical, so two assets are written:
power-of-desire-fig-3-5.jpg and power-of-desire-fig-3-5-en.jpg
(unit 16 precedent). Caption credit parenthetical
('（原稿图片转引自百度百科）' / 'Image reproduced in the original
manuscript from Baidu Baike.') is split out into a fig-note, per the
unit 24 precedent.

Counts (verified 2026-12-12 before writing): ZH 1,531 chars all <p>
incl. caption -- under the 2,500 split line, single article, no split.
EN 768 words.

Metadata (keywords approved by the user 2026-12-12; title pattern as
unit 24's final published titles; guide <= 160 chars, contains keyword):
  slug:    innovation-in-every-kitchen
  ZH title: 厨房创新：吃货的万众创新
  EN title: Kitchen Innovation: Innovation in Every Kitchen
  ZH kw:   厨房创新
  EN kw:   kitchen innovation

This script writes ONLY the two article fragments
articles-src/zh-power-of-desire-innovation-in-every-kitchen.html and
articles-src/en-power-of-desire-innovation-in-every-kitchen.html, plus
the shared figure asset. Registry / keyword table / build_pages.py /
sitemap updates and deploy are done separately.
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
    suf = '（原稿图片转引自百度百科）。'
    if t.endswith(suf):
        return t[:-len(suf)] + '。', '原稿图片转引自百度百科。'
    raise AssertionError('unparsable ZH caption: %r' % t)

def split_en_caption(t):
    """Split an EN caption: trailing photo-credit sentence -> fig-note."""
    suf = ' Image reproduced in the original manuscript from Baidu Baike.'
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
            asset = ASSETS / ('power-of-desire-fig-3-%s%s.jpg'
                              % (fignum, '-en' if lang == 'en' else ''))
            z = zipfile.ZipFile(ZH_EPUB if lang == 'zh' else EN_EPUB)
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

# ---------------------------------------------------------------- unit 25
SLUG = 'innovation-in-every-kitchen'
SECTITLE_ZH = '吃货的万众创新'
SECTITLE_EN = 'Innovation in Every Kitchen'
TITLE_ZH = '厨房创新：吃货的万众创新'
TITLE_EN = 'Kitchen Innovation: Innovation in Every Kitchen'
KW_ZH = '厨房创新'
KW_EN = 'kitchen innovation'
DECK_ZH = ('厨房是真正的“万众创新”之地：四千年前青海喇家遗址的面条状遗存、各地主食的'
           '花样，再到坏血病与维生素C的漫长探索——吃货们几千年积累的手艺与营养知识。')
DECK_EN = ('The kitchen is where everyone innovates: four-thousand-year-old '
           'noodle-like remains at Lajia in Qinghai, the varied staples of China, '
           'and the long road from scurvy to vitamin C.')
GUIDE_ZH = ('厨房创新：从青海喇家遗址四千年前的面条状遗存，到包子、饺子与各地主食，'
            '再到坏血病与维生素C的探索——《欲望的力量》第三章。')
GUIDE_EN = ('Kitchen innovation: from 4,000-year-old noodle-like remains at Lajia '
            'to China\'s staples and the road from scurvy to vitamin C — '
            'The Power of Desire, Chapter 3.')
KWSTR_ZH = ('厨房创新, 欲望的力量, 董洁林, 喇家遗址, 面条, 主食, 坏血病, 维生素C, 科技创新简史')
KWSTR_EN = ('kitchen innovation, The Power of Desire, Jielin Dong, Lajia, noodles, '
            'staple foods, scurvy, vitamin C, history of innovation')
BUY_ZH = ('<div class="prod-actions"><a class="buy-btn" href="https://payhip.com/b/ioAfP" '
          'rel="noopener" target="_blank"><span>购买电子书 · $12.99</span></a></div>')
BUY_EN = ('<div class="prod-actions"><a class="buy-btn" href="https://payhip.com/b/LdW15" '
          'rel="noopener" target="_blank"><span>Buy the eBook · $12.99</span></a>'
          '<a class="buy-btn" href="https://www.amazon.com/dp/1602670315" '
          'rel="noopener" target="_blank"><span>Buy the Paperback · $29.99</span></a></div>')
PUB_ZH = ('<p class="pub-note">本文选自《欲望的力量：人类科技创新简史》（第二版）第 3 章——吃货的万众创新。'
          '上一篇：<a href="articles-power-of-desire-turning-decay-into-delicacies.html">“化腐朽为神奇”</a>；'
          '下一篇：丝绸技术东学西渐（待续）。连载总索引见'
          '<a href="serial-power-of-desire.html">《欲望的力量》连载总索引</a>。</p>')
PUB_EN = ('<p class="pub-note">This article is from Chapter 3, The Inventive World of Food Lovers, of '
          '<em>The Power of Desire: A Brief History of Scientific &amp; Technological Innovation</em> '
          '(second edition) — Innovation in Every Kitchen. Previous: '
          '<a href="articles-power-of-desire-turning-decay-into-delicacies.html">Turning Decay into Delicacies</a>. '
          'Next: Silk Technology Travels West (to follow). See the '
          '<a href="serial-power-of-desire.html">full serialization index</a>.</p>')

for epub_path, lang, title, sectitle, deck, pub, buy in (
        (ZH_EPUB, 'zh', TITLE_ZH, SECTITLE_ZH, DECK_ZH, PUB_ZH, BUY_ZH),
        (EN_EPUB, 'en', TITLE_EN, SECTITLE_EN, DECK_EN, PUB_EN, BUY_EN)):
    z = zipfile.ZipFile(epub_path)
    doc = lh.fromstring(z.read('EPUB/unit07.xhtml'))
    els = list(doc.find('.//body'))
    assert len(els) == 105, len(els)
    assert clean(''.join(els[63].itertext())) == sectitle, els[63]
    assert els[63].tag == ('h4' if lang == 'zh' else 'h2'), els[63].tag
    assert clean(''.join(els[78].itertext())) == ('主要参考文献' if lang == 'zh'
                                                  else 'Selected References'), els[78]
    body, stats = render_section(els[64:78], lang)
    # char count over ALL <p> elements (unit 21 method, captions included)
    nchars_all = sum(len(clean(''.join(el.itertext())).replace(' ', ''))
                     for el in els[64:78] if el.tag == 'p')
    if lang == 'zh':
        assert nchars_all < 2500, 'over split line: %d' % nchars_all
    byline = '董洁林' if lang == 'zh' else 'Jielin Dong'
    lines = ['<div>',
             '<h3>%s</h3>' % htmllib.escape(sectitle),
             '<p class="article-deck">%s</p>' % htmllib.escape(deck),
             '<p class="byline">%s</p>' % byline] + body + [pub, buy, '</div>']
    fname = SRC / ('%s-power-of-desire-%s.html' % (lang, SLUG))
    fname.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('unit 25 %s: %s | paras=%d figs=%d chars(body p)=%d chars(all p)=%d words=%d'
          % (lang, fname.name, stats['paras'], stats['figs'],
             stats['chars'], nchars_all, stats['words']))
    print('  title len:', len(title), '| guide len:', len(GUIDE_ZH if lang == 'zh' else GUIDE_EN),
          '| guide contains kw:', (KW_ZH if lang == 'zh' else KW_EN).lower() in
          (GUIDE_ZH if lang == 'zh' else GUIDE_EN).lower())
    print('  TITLE:', title)
    print('  GUIDE:', GUIDE_ZH if lang == 'zh' else GUIDE_EN)
    print('  KWSTR:', KWSTR_ZH if lang == 'zh' else KWSTR_EN)
