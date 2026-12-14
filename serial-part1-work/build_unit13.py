#!/usr/bin/env python3
"""Prepare serial unit #13 (next after unit 12): Chapter 1, section 3,
'Homo sapiens Reach What Is Now China' / '来到中国大地的智人'.

Sources: ZH EPUB (Oct 21) and EN EPUB (Oct 28), unit05.xhtml elements
47-58 (heading at 47, next heading '边走边创' / 'Inventing on the Move'
at 59). Body text reproduced VERBATIM via inline_html from
build_serial_part1.py. No figures, no tables in this section.

Verified counts (2026-11-29): ZH 11 body paragraphs, 1,100 chars (no
spaces); EN 11 body paragraphs, 553 words. Under the 2,500-char split
line: single article per language, no split needed.

Keywords (checked against the master table 2026-11-29, no collision;
rows 1-13 keywords: 薛澜推荐序欲望的力量 / 需求创新动力学 / 科技六类价值 /
万年科技前沿 / 三次科技革命 / 人口与科技创新 / 重大创新结构 /
生存温饱创新 / 智人走出非洲 / 尼安德特人与智人 / 基因迁徙线索 and their
English counterparts — none is '东亚智人祖源' / 'ancient East Asian ancestry'):
  ZH: 东亚智人祖源   EN: ancient East Asian ancestry

Buy buttons (checked 2026-11-29 against all 10 live English serial pages):
EN uses the English eBook https://payhip.com/b/LdW15 plus the paperback
https://www.amazon.com/dp/1602670315 ($29.99); ZH uses the Chinese eBook
https://payhip.com/b/ioAfP only (no paperback button — Chinese paperback
is not on Amazon). Unit 12's English draft wrongly used ioAfP and omitted
the paperback; that is fixed in build_unit12.py and in the live unit 12
files, and NOT repeated here.

This script writes ONLY the draft article fragments. It does NOT update
serial-units.json, build_pages.py ARTICLES, or the keyword master table,
does NOT build/deploy the site, and does NOT submit to Search Console --
those happen when she says 发.
"""
import importlib.util, re, zipfile
from pathlib import Path

WORK = Path('/home/hatch/workspace/website/serial-part1-work')
SRC = Path('/home/hatch/workspace/website/articles-src')

ZH_EPUB = '/home/hatch/workspace/goals/book-kdp-paperback-listing/files/ebook-zh-kdp.epub'
EN_EPUB = '/home/hatch/workspace/kdp-package-20261028/kindle/ebook-en-kdp.epub'

spec = importlib.util.spec_from_file_location('b1', WORK / 'build_serial_part1.py')
b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)
inline_html = b.inline_html
from lxml import html as lh

SLUG = 'homo-sapiens-reach-what-is-now-china'
TITLE_ZH = '东亚智人祖源：来到中国大地的智人'
TITLE_EN = 'Ancient East Asian Ancestry: Homo sapiens Reach What Is Now China'
KW_ZH = '东亚智人祖源'
KW_EN = 'ancient East Asian ancestry'
DECK_ZH = '田园洞人、单倍群与南北渐变：基因怎样重建东亚的人口历史？'
DECK_EN = 'Tianyuan Man, haplogroups, and a north–south gradient: how do genes reconstruct East Asia’s population history?'
GUIDE_ZH = ('东亚智人祖源：四万年前的田园洞人、广泛分布的 C 与 O 单倍群、汉族形成中的多重祖源与南北遗传渐变'
            '——《欲望的力量》第 1 章。')
GUIDE_EN = ('Ancient East Asian ancestry: Tianyuan Man forty thousand years ago, haplogroups C and O, '
            'and the varied ancestry behind the Han Chinese — The Power of Desire, Chapter 1.')
KW_STR_ZH = '东亚智人祖源, 欲望的力量, 董洁林, 科技创新史, 田园洞人, 单倍群, 汉族祖源'
KW_STR_EN = ('ancient East Asian ancestry, The Power of Desire, Jielin Dong, history of innovation, '
             'Tianyuan Man, haplogroups, Han Chinese ancestry')
H3_ZH = '来到中国大地的智人'
H3_EN = 'Homo sapiens Reach What Is Now China'


def build(lang, epub_path):
    z = zipfile.ZipFile(epub_path)
    doc = lh.fromstring(z.read('EPUB/unit05.xhtml'))
    body = doc.find('.//body')
    elems = [el for el in body]
    assert ''.join(elems[47].itertext()).strip() == (H3_ZH if lang == 'zh' else H3_EN), elems[47]
    assert ''.join(elems[59].itertext()).strip().startswith('边走边创' if lang == 'zh' else 'Inventing on the Move')
    out = ['<div>']
    out.append('<h3>%s</h3>' % (H3_ZH if lang == 'zh' else H3_EN))
    out.append('<p class="article-deck">%s</p>' % (DECK_ZH if lang == 'zh' else DECK_EN))
    out.append('<p class="byline">%s</p>' % ('董洁林' if lang == 'zh' else 'Jielin Dong'))
    n_para = 0
    for i in range(48, 59):
        el = elems[i]
        assert el.tag == 'p', (i, el.tag)
        out.append('<p>%s</p>' % inline_html(el))
        n_para += 1
    if lang == 'zh':
        pub = ('<p class="pub-note">本文选自《欲望的力量：人类科技创新简史》（第二版）第 1 章——东亚智人祖源：来到中国大地的智人。'
               '上一篇：<a href="articles-power-of-desire-migration-traced-in-genes.html">'
               '基因迁徙线索：基因留下的迁徙线索</a>；下一篇：第 1 章 边走边创（待续）。'
               '连载总索引见<a href="serial-power-of-desire.html">《欲望的力量》连载总索引</a>。</p>')
        buy = ('<div class="prod-actions"><a class="buy-btn" href="https://payhip.com/b/ioAfP" '
               'rel="noopener" target="_blank"><span>购买电子书 · $12.99</span></a></div>')
    else:
        pub = ('<p class="pub-note">This article is from Chapter 1, Makers Go Global, of '
               '<em>The Power of Desire: A Brief History of Scientific &amp; Technological Innovation</em> '
               '(second edition) — Ancient East Asian Ancestry: Homo sapiens Reach What Is Now China. '
               'Previous: <a href="articles-power-of-desire-migration-traced-in-genes.html">'
               'Ancient Human Migration Genetics: Migration Traced in Genes</a>. '
               'Next: Chapter 1, Inventing on the Move (to follow). '
               'See the <a href="serial-power-of-desire.html">full serialization index</a>.</p>')
        buy = ('<div class="prod-actions"><a class="buy-btn" href="https://payhip.com/b/LdW15" '
               'rel="noopener" target="_blank"><span>Buy the eBook · $12.99</span></a><a class="buy-btn" '
               'href="https://www.amazon.com/dp/1602670315" rel="noopener" target="_blank">'
               '<span>Buy the Paperback · $29.99</span></a></div>')
    out.append(pub)
    out.append(buy)
    out.append('</div>')
    fname = SRC / ('%s-power-of-desire-%s.html' % (lang, SLUG))
    fname.write_text('\n'.join(out) + '\n', encoding='utf-8')
    body_text = ''.join(''.join(elems[i].itertext()) for i in range(48, 59))
    if lang == 'zh':
        n = len(re.sub(r'\s', '', body_text))
    else:
        n = len(body_text.split())
    print(lang, 'file:', fname, 'paras:', n_para, 'count:', n)
    return fname


build('zh', ZH_EPUB)
build('en', EN_EPUB)
print('GUIDE_EN len:', len(GUIDE_EN), 'contains kw:', KW_EN.lower() in GUIDE_EN.lower())
print('GUIDE_ZH len:', len(GUIDE_ZH), 'contains kw:', KW_ZH in GUIDE_ZH)
print('KW_STR_EN:', KW_STR_EN)
print('KW_STR_ZH:', KW_STR_ZH)
