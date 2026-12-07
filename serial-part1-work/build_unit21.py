#!/usr/bin/env python3
"""Prepare serial unit #21 (next after unit 20): Chapter 2, section 5,
'Getting More Food from the Land' / '向土地要更多粮食'.

Sources: ZH EPUB (Oct 21) and EN EPUB (Oct 28), unit06.xhtml elements
95-110 (heading at 95, next heading '主要参考文献' / 'Selected References'
at 111). No figures in this section (all 15 body paragraphs are plain <p>).

COUNT (verified by this script): whole section ZH ~1,665 chars (no spaces)
-- under the 2,500-char split line, so it is ONE article, not split.
EN ~783 words.

This is the LAST section of Chapter 2, so the pub-note's "Next" names
Chapter 3 (following unit 15, the last section of Chapter 1), and the
chapter references (elements 111+) are NOT part of the section.

Keywords (checked against the master table 2026-12-07, no collision --
row 21 keyword columns were blank; '粮食增产' appears 0 times in the table
and 'food production' appears nowhere in it):
  ZH: 粮食增产        EN: food production

Deploy note (NOT done here): flip serial-units.json row 21 to published
true with href articles-power-of-desire-getting-more-food-from-the-land.html,
fill the keyword-table row 21, add the ARTICLES entries in build_pages.py
(titles/guides/keywords printed below); then build, deploy, and submit to
Search Console when she says 发. Handbook 2.1
('Why Networks Use Layers') goes out with the same batch.

This script writes ONLY the draft article fragments. It does NOT update
serial-units.json, build_pages.py, or the keyword table, does NOT
build/deploy the site, and does NOT submit to Search Console.
"""
import importlib.util
import re
import zipfile
from pathlib import Path

WORK = Path('/home/hatch/workspace/website/serial-part1-work')
WEB = Path('/home/hatch/workspace/website')
SRC = WEB / 'articles-src'

ZH_EPUB = '/home/hatch/workspace/goals/book-kdp-paperback-listing/files/ebook-zh-kdp.epub'
EN_EPUB = '/home/hatch/workspace/kdp-package-20261028/kindle/ebook-en-kdp.epub'

spec = importlib.util.spec_from_file_location('b1', WORK / 'build_serial_part1.py')
b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)
inline_html = b.inline_html
from lxml import html as lh

SLUG = 'getting-more-food-from-the-land'
TITLE_ZH = '向土地要更多粮食'
TITLE_EN = 'Getting More Food from the Land'
KW_ZH = '粮食增产'
KW_EN = 'food production'
DECK_ZH = ('向现有土地要更多产量，办法很多：施肥、防治病虫害、选种育种、引种交流；'
           '近代以来，化肥、农药与基因工程又把增产推向新的天地，也带来了新的讨论。')
DECK_EN = ('Raising yields on existing land took many routes — fertilizers, pest control, '
           'seed selection, and the exchange of species; modern chemistry and genetic '
           'engineering pushed the race further, and raised new questions.')
GUIDE_ZH = ('粮食增产：施肥、防治病虫害、选种育种与引种交流，如何让土地产出更多粮食；'
            '化肥、农药与转基因作物又带来了哪些讨论——《欲望的力量》第 2 章。')
GUIDE_EN = ('Food production: fertilizers, pest control, seed selection, and the exchange of '
            'species raised yields — and modern chemistry and genetic engineering raised new '
            'questions — The Power of Desire, Chapter 2.')
KW_STR_ZH = '粮食增产, 欲望的力量, 董洁林, 科技创新史, 农业革命, 肥料, 病虫害防治, 选种育种, 袁隆平, 转基因作物'
KW_STR_EN = ('food production, The Power of Desire, Jielin Dong, history of innovation, '
             'Agricultural Revolution, fertilizer, pest control, seed selection, Yuan Longping, '
             'genetically modified crops')
H3_ZH = '向土地要更多粮食'
H3_EN = 'Getting More Food from the Land'


def pub_buy(lang):
    if lang == 'zh':
        pub = ('<p class="pub-note">本文选自《欲望的力量：人类科技创新简史》（第二版）第 2 章——向土地要更多粮食。'
               '上一篇：<a href="articles-power-of-desire-farming-tools-and-machinery.html">“农耕工具和机械”</a>；'
               '下一篇：第 3 章 陶器、瓷器和China（待续）。'
               '连载总索引见<a href="serial-power-of-desire.html">《欲望的力量》连载总索引</a>。</p>')
        buy = ('<div class="prod-actions"><a class="buy-btn" href="https://payhip.com/b/ioAfP" '
               'rel="noopener" target="_blank"><span>购买电子书 · $12.99</span></a></div>')
    else:
        pub = ('<p class="pub-note">This article is from Chapter 2, The Trap of the Agricultural Revolution, of '
               '<em>The Power of Desire: A Brief History of Scientific &amp; Technological Innovation</em> '
               '(second edition) — Getting More Food from the Land. '
               'Previous: <a href="articles-power-of-desire-farming-tools-and-machinery.html">'
               'Farming Tools and Machinery</a>. '
               'Next: Chapter 3, Pottery, Porcelain, and China (to follow). '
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
    assert ''.join(elems[95].itertext()).strip() == (H3_ZH if lang == 'zh' else H3_EN), elems[95]
    assert ''.join(elems[111].itertext()).strip().startswith('主要参考文献' if lang == 'zh' else 'Selected References')

    out = ['<div>']
    out.append('<h3>%s</h3>' % (H3_ZH if lang == 'zh' else H3_EN))
    out.append('<p class="article-deck">%s</p>' % (DECK_ZH if lang == 'zh' else DECK_EN))
    out.append('<p class="byline">%s</p>' % ('董洁林' if lang == 'zh' else 'Jielin Dong'))
    n_para = 0
    for i in range(96, 111):
        el = elems[i]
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
          'count:', count(lang, elems, 96, 110))


build('zh', ZH_EPUB)
build('en', EN_EPUB)
for tag, g, kw in [('ZH', GUIDE_ZH, KW_ZH), ('EN', GUIDE_EN, KW_EN)]:
    print('GUIDE_%s len:' % tag, len(g), 'contains kw:', kw in g if tag == 'ZH' else kw.lower() in g.lower())
print('KW_STR_ZH:', KW_STR_ZH)
print('KW_STR_EN:', KW_STR_EN)
print('TITLES:', TITLE_ZH, '|', TITLE_EN)
print('ARTICLE_TITLE_EN: Food Production: Getting More Food from the Land')
print('ARTICLE_TITLE_ZH: 粮食增产：向土地要更多粮食')
