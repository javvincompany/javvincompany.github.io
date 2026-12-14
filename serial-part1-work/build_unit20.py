#!/usr/bin/env python3
"""Prepare serial unit #20 (next after unit 19): Chapter 2, section 4,
'Farming Tools and Machinery' / '农耕工具和机械'.

Sources: ZH EPUB (Oct 21) and EN EPUB (Oct 28), unit06.xhtml elements
82-94 (heading at 82, next heading 'Getting More Food from the Land' /
'向土地要更多粮食' at 95). Two figures inside the section:
  fig 2-6 (element 86, caption 87): Book of the Dead of Ani fields.
  fig 2-7 (element 90, caption 91): dragon-bone chain pump.

COUNT (verified by this script): whole section ZH ~775 chars (no spaces,
captions excluded) -- under the 2,500-char split line, so it is ONE article,
not split. EN ~379 words.

Both figures are IDENTICAL in the ZH and EN EPUBs (byte-compared), so each
gets a single shared asset (power-of-desire-fig-2-6.jpg /
power-of-desire-fig-2-7.jpg), following the fig 2-4 precedent -- no -en
variant. Fig 2-6 has a parenthetical note (museum + photograph credit);
fig 2-7 has none, so it is emitted caption + figure only, no fig-note.

Keywords (checked against the master table 2026-12-06, no collision --
row 20 keyword columns were blank; '农具' appears 0 times in the table
and 'farm tools' appears nowhere in build_pages.py or the table):
  ZH: 农具        EN: farm tools

Deploy note (NOT done here): flip serial-units.json row 20 to published
true with href articles-power-of-desire-farming-tools-and-machinery.html,
fill the keyword-table row 20, add the ARTICLES entries in build_pages.py
(titles/guides/keywords printed below); then build, deploy, and submit to
Search Console when she says 发. Handbook 1.6
('Separating Network Delay from Service and Model Delay') is already
pre-built in website/en/ (Nov 28) and goes out with the same batch.

This script writes ONLY the draft article fragments + figure assets. It
does NOT update serial-units.json, build_pages.py, or the keyword table,
does NOT build/deploy the site, and does NOT submit to Search Console.
"""
import importlib.util
import re
import zipfile
from pathlib import Path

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

SLUG = 'farming-tools-and-machinery'
TITLE_ZH = '农耕工具和机械'
TITLE_EN = 'Farming Tools and Machinery'
KW_ZH = '农具'
KW_EN = 'farm tools'
DECK_ZH = ('农耕劳动繁重，减轻劳动、提高效率一直是农具创新的动力。'
           '从石锄石镰到拖拉机与农用机器人，农具与提水机械一路演进。')
DECK_EN = ('Farm work was heavy, so easing labor and raising efficiency drove '
           'tool innovation — from stone hoes and sickles to tractors and '
           'agricultural robots, with water-lifting machines along the way.')
GUIDE_ZH = ('农具：从石锄、石镰到拖拉机与联合收割机，农具与提水机械如何减轻劳动、提高效率'
            '——《欲望的力量》第 2 章。')
GUIDE_EN = ('Farm tools: from stone hoes and sickles to tractors and combine harvesters, '
            'how farm tools and water-lifting machines eased labor and raised efficiency '
            '— The Power of Desire, Chapter 2.')
KW_STR_ZH = '农具, 欲望的力量, 董洁林, 科技创新史, 农业革命, 犁, 龙骨水车, 阿基米德螺旋, 拖拉机, 联合收割机'
KW_STR_EN = ('farm tools, The Power of Desire, Jielin Dong, history of innovation, '
             'Agricultural Revolution, plow, dragon-bone waterwheel, Archimedes screw, '
             'tractor, combine harvester')
H3_ZH = '农耕工具和机械'
H3_EN = 'Farming Tools and Machinery'


def _cap_note(lang, text, fig):
    """Split a figure caption into (caption, note-or-None, alt)."""
    if fig == '2-6':
        if lang == 'zh':
            m = re.match(r'^图2-6：(.*?)（大英博物馆藏，编号EA10470,35；作者摄于英国伦敦大英博物馆）。$', text)
            assert m, text
            return ('图2-6：' + m.group(1) + '。',
                    '大英博物馆藏，编号EA10470,35；作者摄于英国伦敦大英博物馆。', m.group(1))
        m = re.match(r'^Figure 2-6\. (.*?) British Museum, EA10470,35\. Photograph by the author at the British Museum, London\.$', text)
        assert m, text
        return ('Figure 2-6. ' + m.group(1),
                'British Museum, EA10470,35. Photograph by the author at the British Museum, London.',
                m.group(1))
    assert fig == '2-7', fig
    if lang == 'zh':
        assert text == '图2-7：元朝《王祯农书》中的龙骨水车插图。', text
        return text, None, '元朝《王祯农书》中的龙骨水车插图'
    assert text == 'Figure 2-7. A dragon-bone chain pump illustrated in Wang Zhen’s Agricultural Treatise, Yuan dynasty.', text
    return text, None, 'A dragon-bone chain pump illustrated in Wang Zhen’s Agricultural Treatise, Yuan dynasty'


def pub_buy(lang):
    if lang == 'zh':
        pub = ('<p class="pub-note">本文选自《欲望的力量：人类科技创新简史》（第二版）第 2 章——农耕工具和机械。'
               '上一篇：<a href="articles-power-of-desire-floods-and-the-origins-of-kingdoms.html">“王国起源和大洪水”</a>；'
               '下一篇：向土地要更多粮食（待续）。'
               '连载总索引见<a href="serial-power-of-desire.html">《欲望的力量》连载总索引</a>。</p>')
        buy = ('<div class="prod-actions"><a class="buy-btn" href="https://payhip.com/b/ioAfP" '
               'rel="noopener" target="_blank"><span>购买电子书 · $12.99</span></a></div>')
    else:
        pub = ('<p class="pub-note">This article is from Chapter 2, The Trap of the Agricultural Revolution, of '
               '<em>The Power of Desire: A Brief History of Scientific &amp; Technological Innovation</em> '
               '(second edition) — Farming Tools and Machinery. '
               'Previous: <a href="articles-power-of-desire-floods-and-the-origins-of-kingdoms.html">'
               'Floods and the Origins of Kingdoms</a>. '
               'Next: Getting More Food from the Land (to follow). '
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
    assert ''.join(elems[82].itertext()).strip() == (H3_ZH if lang == 'zh' else H3_EN), elems[82]
    assert ''.join(elems[95].itertext()).strip().startswith('向土地要更多粮食' if lang == 'zh' else 'Getting More Food')

    out = ['<div>']
    out.append('<h3>%s</h3>' % (H3_ZH if lang == 'zh' else H3_EN))
    out.append('<p class="article-deck">%s</p>' % (DECK_ZH if lang == 'zh' else DECK_EN))
    out.append('<p class="byline">%s</p>' % ('董洁林' if lang == 'zh' else 'Jielin Dong'))
    n_para = 0
    for i in range(83, 95):
        el = elems[i]
        if el.tag == 'figure':
            continue  # figure emitted with its caption below
        t = ''.join(el.itertext()).strip()
        if i in (87, 91):  # caption paragraph -> fig-caption + figure [+ fig-note]
            fig = '2-6' if i == 87 else '2-7'
            cap, note, alt = _cap_note(lang, t, fig)
            fname = 'power-of-desire-fig-%s.jpg' % fig
            out.append('<p class="fig-caption">%s</p>' % cap)
            out.append('<figure class="article-fig"><img loading="lazy" src="../assets/articles/%s" alt="%s"/></figure>'
                       % (fname, alt))
            if note:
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
          'count:', count(lang, elems, 83, 94, skip=(87, 91)))


# figure assets: identical in ZH and EN EPUBs (byte-compared) -> one shared file each
def _img(epub_path, name):
    with zipfile.ZipFile(epub_path) as z:
        return z.read('EPUB/images/' + name)


zh26 = _img(ZH_EPUB, 'img_20_005.jpg')
en26 = _img(EN_EPUB, 'img_15_005.jpg')
print('fig 2-6 identical:', zh26 == en26, len(zh26), 'bytes')
(ASSETS / 'power-of-desire-fig-2-6.jpg').write_bytes(zh26)
print('asset:', ASSETS / 'power-of-desire-fig-2-6.jpg', len(zh26), 'bytes')
zh27 = _img(ZH_EPUB, 'img_20_006.jpg')
en27 = _img(EN_EPUB, 'img_15_006.jpg')
print('fig 2-7 identical:', zh27 == en27, len(zh27), 'bytes')
(ASSETS / 'power-of-desire-fig-2-7.jpg').write_bytes(zh27)
print('asset:', ASSETS / 'power-of-desire-fig-2-7.jpg', len(zh27), 'bytes')

build('zh', ZH_EPUB)
build('en', EN_EPUB)
for tag, g, kw in [('ZH', GUIDE_ZH, KW_ZH), ('EN', GUIDE_EN, KW_EN)]:
    print('GUIDE_%s len:' % tag, len(g), 'contains kw:', kw in g if tag == 'ZH' else kw.lower() in g.lower())
print('KW_STR_ZH:', KW_STR_ZH)
print('KW_STR_EN:', KW_STR_EN)
print('TITLES:', TITLE_ZH, '|', TITLE_EN)
