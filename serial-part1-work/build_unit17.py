#!/usr/bin/env python3
"""Prepare serial unit #17 (next after unit 16): Chapter 2, section 2,
'Shennong Was More Likely a Woman' / '“神农”更可能是女人'.

Sources: ZH EPUB (Oct 21) and EN EPUB (Oct 28), unit06.xhtml elements
46-67 (heading at 46, next heading 'Floods and the Origins of Kingdoms' /
'王国起源和大洪水' at 68). Two figures inside the section:
  fig 2-3 (element 49, caption 50): Çatalhöyük female figurine;
  fig 2-4 (element 66, caption 67): Yuanyang Hani terraces.

COUNT (verified by this script): whole section ZH ~2,090 chars (no spaces,
captions excluded) -- under the 2,500-char split line, so it is ONE article,
not split. EN ~1,030 words.

Keywords (checked against the master table 2026-12-03, no collision --
row 18 keyword columns were blank; '神农'/'Shennong' appear nowhere else
in the table):
  ZH: 神农        EN: Shennong

Deploy note (NOT done here): flip serial-units.json row 18 to published
true with href articles-power-of-desire-shennong-was-more-likely-a-woman.html,
fill the keyword-table row 18, add the ARTICLES entries in build_pages.py
(titles/guides/keywords printed below); then build, deploy, and submit to
Search Console when she says 发.

This script writes ONLY the draft article fragments + figure assets. It
does NOT update serial-units.json, build_pages.py, or the keyword table,
does NOT build/deploy the site, and does NOT submit to Search Console.
"""
import hashlib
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

SLUG = 'shennong-was-more-likely-a-woman'
TITLE_ZH = '“神农”更可能是女人'
TITLE_EN = 'Shennong Was More Likely a Woman'
KW_ZH = '神农'
KW_EN = 'Shennong'
DECK_ZH = ('传说把农业起源归于男性文化英雄神农，但最早辨认植物、留种试种的，'
           '很可能是一代代女人。恰塔霍裕克的女性塑像与古DNA研究，提供了新的线索。')
DECK_EN = ('Legend credits the male culture hero Shennong with the origins of farming — '
           'but the first people to recognize plants, save seed, and try cultivation '
           'were more likely generations of women. Figurines and ancient DNA from '
           'Çatalhöyük add new clues.')
GUIDE_ZH = ('“神农”更可能是女人：传说把农业起源归于男性文化英雄，但采集分工、女性塑像与古DNA研究提示，'
            '最早的农耕创造者可能是一代代女人——《欲望的力量》第 2 章。')
GUIDE_EN = ('Shennong was more likely a woman: legend credits a male culture hero with farming’s origins, '
            'but the division of labor, female figurines, and ancient DNA point to generations of women '
            '— The Power of Desire, Chapter 2.')
KW_STR_ZH = '神农, 欲望的力量, 董洁林, 科技创新史, 农业革命, 女性, 恰塔霍裕克, 母系亲缘, 良渚, 仰韶'
KW_STR_EN = ('Shennong, The Power of Desire, Jielin Dong, history of innovation, '
             'Agricultural Revolution, women, Çatalhöyük, maternal kinship, Liangzhu, Yangshao')
H3_ZH = '“神农”更可能是女人'
H3_EN = 'Shennong Was More Likely a Woman'


def _cap_note(lang, text, fig):
    """Split a figure caption into (caption, note, alt)."""
    if lang == 'zh':
        if fig == '2-3':
            m = re.match(r'^图2-3：(.*?)（作者摄于(.+)）。$', text)
            assert m, text
            return '图2-3：' + m.group(1) + '。', '作者摄于' + m.group(2) + '。', m.group(1)
        m = re.match(r'^图2-4：(.*?)（图片由(.+)拍摄提供）。$', text)
        assert m, text
        return '图2-4：' + m.group(1) + '。', '图片由' + m.group(2) + '拍摄提供。', m.group(1)
    if fig == '2-3':
        m = re.match(r'^Figure 2-3\. (.*) Photograph by the author at (.+)\.$', text)
        assert m, text
        cap = 'Figure 2-3. ' + m.group(1)
        return cap, 'Photograph by the author at ' + m.group(2) + '.', m.group(1)
    m = re.match(r'^Figure 2-4\. (.*)\. Photograph supplied by (.+)\.$', text)
    assert m, text
    return ('Figure 2-4. ' + m.group(1) + '.',
            'Photograph supplied by ' + m.group(2) + '.', m.group(1) + '.')


def pub_buy(lang):
    if lang == 'zh':
        pub = ('<p class="pub-note">本文选自《欲望的力量：人类科技创新简史》（第二版）第 2 章——“神农”更可能是女人。'
               '上一篇：<a href="articles-power-of-desire-from-foraging-to-farming-part-2.html">从觅食到农耕（续）</a>；'
               '下一篇：王国起源和大洪水（待续）。'
               '连载总索引见<a href="serial-power-of-desire.html">《欲望的力量》连载总索引</a>。</p>')
        buy = ('<div class="prod-actions"><a class="buy-btn" href="https://payhip.com/b/ioAfP" '
               'rel="noopener" target="_blank"><span>购买电子书 · $12.99</span></a></div>')
    else:
        pub = ('<p class="pub-note">This article is from Chapter 2, The Trap of the Agricultural Revolution, of '
               '<em>The Power of Desire: A Brief History of Scientific &amp; Technological Innovation</em> '
               '(second edition) — Shennong Was More Likely a Woman. '
               'Previous: <a href="articles-power-of-desire-from-foraging-to-farming-part-2.html">'
               'From Foraging to Farming (continued)</a>. '
               'Next: Chapter 2, Floods and the Origins of Kingdoms (to follow). '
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
    assert ''.join(elems[46].itertext()).strip() == (H3_ZH if lang == 'zh' else H3_EN), elems[46]
    assert ''.join(elems[68].itertext()).strip().startswith('王国起源' if lang == 'zh' else 'Floods')

    out = ['<div>']
    out.append('<h3>%s</h3>' % (H3_ZH if lang == 'zh' else H3_EN))
    out.append('<p class="article-deck">%s</p>' % (DECK_ZH if lang == 'zh' else DECK_EN))
    out.append('<p class="byline">%s</p>' % ('董洁林' if lang == 'zh' else 'Jielin Dong'))
    n_para = 0
    for i in range(47, 68):
        el = elems[i]
        if el.tag == 'figure':
            continue  # figure emitted with its caption below
        t = ''.join(el.itertext()).strip()
        if i in (50, 67):  # caption paragraph -> fig-caption + figure + fig-note
            fig = '2-3' if i == 50 else '2-4'
            cap, note, alt = _cap_note(lang, t, fig)
            fname = 'power-of-desire-fig-%s.jpg' % fig
            if fig == '2-4' and FIG24_SPLIT:
                fname = fname.replace('.jpg', '-en.jpg') if lang == 'en' else fname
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
          'count:', count(lang, elems, 47, 67, skip=(50, 67)))


# figure assets: compare ZH vs EN bytes for each figure first
def _img(epub_path, name):
    with zipfile.ZipFile(epub_path) as z:
        return z.read('EPUB/images/' + name)


zh23, en23 = _img(ZH_EPUB, 'img_20_002.jpg'), _img(EN_EPUB, 'img_15_002.jpg')
print('fig 2-3 identical:', zh23 == en23, len(zh23), 'bytes')
(ASSETS / 'power-of-desire-fig-2-3.jpg').write_bytes(zh23)
print('asset:', ASSETS / 'power-of-desire-fig-2-3.jpg', len(zh23), 'bytes')

zh24, en24 = _img(ZH_EPUB, 'img_20_003.jpg'), _img(EN_EPUB, 'img_15_003.jpg')
FIG24_SPLIT = zh24 != en24
print('fig 2-4 identical:', not FIG24_SPLIT, len(zh24), 'vs', len(en24), 'bytes')
(ASSETS / 'power-of-desire-fig-2-4.jpg').write_bytes(zh24)
print('asset:', ASSETS / 'power-of-desire-fig-2-4.jpg', len(zh24), 'bytes')
if FIG24_SPLIT:
    (ASSETS / 'power-of-desire-fig-2-4-en.jpg').write_bytes(en24)
    print('asset:', ASSETS / 'power-of-desire-fig-2-4-en.jpg', len(en24), 'bytes')

build('zh', ZH_EPUB)
build('en', EN_EPUB)
for tag, g, kw in [('ZH', GUIDE_ZH, KW_ZH), ('EN', GUIDE_EN, KW_EN)]:
    print('GUIDE_%s len:' % tag, len(g), 'contains kw:', kw in g if tag == 'ZH' else kw.lower() in g.lower())
print('KW_STR_ZH:', KW_STR_ZH)
print('KW_STR_EN:', KW_STR_EN)
print('TITLES:', TITLE_ZH, '|', TITLE_EN)
