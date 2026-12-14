#!/usr/bin/env python3
"""Prepare serial unit #19 (next after unit 18): Chapter 2, section 3,
'Floods and the Origins of Kingdoms' / '王国起源和大洪水'.

Sources: ZH EPUB (Oct 21) and EN EPUB (Oct 28), unit06.xhtml elements
68-81 (heading at 68, next heading 'Farming Tools and Machinery' /
'农耕工具和机械' at 82). One figure inside the section:
  fig 2-5 (element 70, caption 71): Map of Egypt.

COUNT (verified by this script): whole section ZH ~1,191 chars (no spaces,
captions excluded) -- under the 2,500-char split line, so it is ONE article,
not split. EN ~599 words.

Figure 2-5 is a SPLIT figure: ZH is a PNG (405x543) with Chinese labels,
EN is a JPEG (1100x1532) with translated labels, so the ZH article uses
power-of-desire-fig-2-5.jpg (ZH PNG converted to JPG) and the EN article
uses power-of-desire-fig-2-5-en.jpg, following the fig 2-4 precedent.

Keywords (checked against the master table 2026-12-05, no collision --
row 19 keyword columns were blank; '治水'/'flood control' appear nowhere
else in the table):
  ZH: 治水        EN: flood control

Deploy note (NOT done here): flip serial-units.json row 19 to published
true with href articles-power-of-desire-floods-and-the-origins-of-kingdoms.html,
fill the keyword-table row 19, add the ARTICLES entries in build_pages.py
(titles/guides/keywords printed below); then build, deploy, and submit to
Search Console when she says 发.

This script writes ONLY the draft article fragments + figure assets. It
does NOT update serial-units.json, build_pages.py, or the keyword table,
does NOT build/deploy the site, and does NOT submit to Search Console.
"""
import importlib.util
import re
import zipfile
from io import BytesIO
from pathlib import Path

from PIL import Image

WORK = Path('/home/hatch/workspace/website/serial-part1-work')
WEB = Path('/home/hatch/workspace/website')
ASSETS = WEB / 'assets' / 'articles'
SRC = WEB / 'articles-src'

ZH_EPUB = '/home/hatch/workspace/goals/book-kdp-paperback-listing/files/ebook-zh-kdp.epub'
EN_EPUB = '/home/hatch/workspace/kdp-package-20261028/kindle/ebook-en-kdp.epub'

spec = importlib.util.spec_from_file_location('b1', WORK / 'build_serial_part1.py')
b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)
inline_html = b.inline_html
from lxml import html as lh

SLUG = 'floods-and-the-origins-of-kingdoms'
TITLE_ZH = '王国起源和大洪水'
TITLE_EN = 'Floods and the Origins of Kingdoms'
KW_ZH = '治水'
KW_EN = 'flood control'
DECK_ZH = ('洪水既能毁掉田地，也能造就王国。尼罗河的涨落与大禹治水的传说，'
           '都把治水与政治权威连在一起。')
DECK_EN = ('Floods could destroy fields — and make kingdoms. The Nile\u2019s rise '
           'and fall and the legend of Yu the Great both tie flood control to '
           'political authority.')
GUIDE_ZH = ('王国起源和大洪水：尼罗河泛滥与治水合作如何催生早期国家，大禹治水传说又如何把治水与王权连在一起'
            '——《欲望的力量》第 2 章。')
GUIDE_EN = ('Floods and the origins of kingdoms: how Nile flooding and cooperation in flood control '
            'helped create early states, and how the legend of Yu the Great ties flood control to '
            'kingship — The Power of Desire, Chapter 2.')
KW_STR_ZH = '治水, 欲望的力量, 董洁林, 科技创新史, 农业革命, 大洪水, 尼罗河, 大禹, 埃及, 都江堰'
KW_STR_EN = ('flood control, The Power of Desire, Jielin Dong, history of innovation, '
             'Agricultural Revolution, floods, Nile River, Yu the Great, Egypt, Dujiangyan')
H3_ZH = '王国起源和大洪水'
H3_EN = 'Floods and the Origins of Kingdoms'


def _cap_note(lang, text, fig):
    """Split a figure caption into (caption, note, alt)."""
    assert fig == '2-5', fig
    if lang == 'zh':
        m = re.match(r'^图2-5：(.*?)（图片绘制：(.+)）。$', text)
        assert m, text
        return '图2-5：' + m.group(1) + '。', '图片绘制：' + m.group(2) + '。', m.group(1)
    m = re.match(r'^Figure 2-5\. (.*)\. Illustration by (.+); labels translated\.$', text)
    assert m, text
    return ('Figure 2-5. ' + m.group(1) + '.',
            'Illustration by ' + m.group(2) + '; labels translated.', m.group(1))


def pub_buy(lang):
    if lang == 'zh':
        pub = ('<p class="pub-note">本文选自《欲望的力量：人类科技创新简史》（第二版）第 2 章——王国起源和大洪水。'
               '上一篇：<a href="articles-power-of-desire-shennong-was-more-likely-a-woman.html">“神农”更可能是女人</a>；'
               '下一篇：农耕工具和机械（待续）。'
               '连载总索引见<a href="serial-power-of-desire.html">《欲望的力量》连载总索引</a>。</p>')
        buy = ('<div class="prod-actions"><a class="buy-btn" href="https://payhip.com/b/ioAfP" '
               'rel="noopener" target="_blank"><span>购买电子书 · $12.99</span></a></div>')
    else:
        pub = ('<p class="pub-note">This article is from Chapter 2, The Trap of the Agricultural Revolution, of '
               '<em>The Power of Desire: A Brief History of Scientific &amp; Technological Innovation</em> '
               '(second edition) — Floods and the Origins of Kingdoms. '
               'Previous: <a href="articles-power-of-desire-shennong-was-more-likely-a-woman.html">'
               'Shennong Was More Likely a Woman</a>. '
               'Next: Farming Tools and Machinery (to follow). '
               'See the <a href="serial-power-of-desire.html">full serialization index</a>.</p>')
        buy = ('<div class="prod-actions"><a class="buy-btn" href="https://payhip.com/b/LdW15" '
               'rel="noopener" target="_blank"><span>Buy the eBook · $12.99</span></a><a class="buy-btn" '
               'href="https://www.amazon.com/dp/1602670315" rel="noopener" target="_blank">'
               '<span>Buy the Paperback · $29.99</span></a></div>')
    return pub, buy


def count(lang, elems, lo, hi, skip=()):
    body_text = ''.join(''.join(elems[i].itertext()) for i in range(lo, hi + 1)
                        if elems[i].tag == 'p' and i not in skip)
    return len(re.sub(r'\s', '', body_text)) if lang == 'zh' else len(body_text.split())


def build(lang, epub_path):
    z = zipfile.ZipFile(epub_path)
    doc = lh.fromstring(z.read('EPUB/unit06.xhtml'))
    body = doc.find('.//body')
    elems = [el for el in body]
    assert ''.join(elems[68].itertext()).strip() == (H3_ZH if lang == 'zh' else H3_EN), elems[68]
    assert ''.join(elems[82].itertext()).strip().startswith('农耕工具' if lang == 'zh' else 'Farming Tools')

    out = ['<div>']
    out.append('<h3>%s</h3>' % (H3_ZH if lang == 'zh' else H3_EN))
    out.append('<p class="article-deck">%s</p>' % (DECK_ZH if lang == 'zh' else DECK_EN))
    out.append('<p class="byline">%s</p>' % ('董洁林' if lang == 'zh' else 'Jielin Dong'))
    n_para = 0
    for i in range(69, 82):
        el = elems[i]
        if el.tag == 'figure':
            continue  # figure emitted with its caption below
        t = ''.join(el.itertext()).strip()
        if i == 71:  # caption paragraph -> fig-caption + figure + fig-note
            cap, note, alt = _cap_note(lang, t, '2-5')
            fname = 'power-of-desire-fig-2-5.jpg' if lang == 'zh' else 'power-of-desire-fig-2-5-en.jpg'
            out.append('<p class="fig-caption">%s</p>' % cap)
            out.append('<figure class="article-fig"><img loading="lazy" src="../assets/articles/%s" alt="%s"/></figure>'
                       % (fname, alt))
            out.append('<p class="fig-note">%s</p>' % note)
            continue
        assert el.tag == 'p', (i, el.tag)
        out.append('<p>%s</p>' % inline_html(el))
        n_para += 1
    pub, buy = pub_buy(lang)
    out.append(pub)
    out.append(buy)
    out.append('</div>')
    fname = SRC / ('%s-power-of-desire-%s.html' % (lang, SLUG))
    fname.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print(lang, 'file:', fname, 'paras:', n_para,
          'count:', count(lang, elems, 69, 81, skip=(71,)))


# figure assets: ZH PNG (Chinese labels) vs EN JPEG (translated labels) -> split
def _img(epub_path, name):
    with zipfile.ZipFile(epub_path) as z:
        return z.read('EPUB/images/' + name)


zh25 = _img(ZH_EPUB, 'img_20_004.png')
en25 = _img(EN_EPUB, 'img_15_004.jpg')
print('fig 2-5 identical:', zh25 == en25, len(zh25), 'vs', len(en25), 'bytes')
im = Image.open(BytesIO(zh25)).convert('RGB')
buf = BytesIO()
im.save(buf, 'JPEG', quality=90)
(ASSETS / 'power-of-desire-fig-2-5.jpg').write_bytes(buf.getvalue())
print('asset:', ASSETS / 'power-of-desire-fig-2-5.jpg', len(buf.getvalue()), 'bytes (ZH PNG converted)')
(ASSETS / 'power-of-desire-fig-2-5-en.jpg').write_bytes(en25)
print('asset:', ASSETS / 'power-of-desire-fig-2-5-en.jpg', len(en25), 'bytes')

build('zh', ZH_EPUB)
build('en', EN_EPUB)
for tag, g, kw in [('ZH', GUIDE_ZH, KW_ZH), ('EN', GUIDE_EN, KW_EN)]:
    print('GUIDE_%s len:' % tag, len(g), 'contains kw:', kw in g if tag == 'ZH' else kw.lower() in g.lower())
print('KW_STR_ZH:', KW_STR_ZH)
print('KW_STR_EN:', KW_STR_EN)
print('TITLES:', TITLE_ZH, '|', TITLE_EN)
