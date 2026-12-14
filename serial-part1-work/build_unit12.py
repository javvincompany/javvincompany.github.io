#!/usr/bin/env python3
"""Prepare serial unit #12 (next after unit 11): Chapter 1, section 2,
'Migration Traced in Genes' / '基因留下的迁徙线索'.

Sources: ZH EPUB (Oct 21) and EN EPUB (Oct 28), unit05.xhtml elements
33-46 (heading at 33, next heading at 47). Body text reproduced VERBATIM
via inline_html from build_serial_part1.py; figure 1-2 image is byte-identical
in both EPUBs (zh img_14_001.jpg == en img_04_001.jpg, md5
8c0099c1ee370eb0ad6d53b973f40c6c, 1024x526), so one asset serves both.

Verified counts (2026-11-26): ZH 12 body paragraphs, 1,318 chars (no spaces),
EN 12 body paragraphs, 655 words, 1 figure (1-2). Under the 2,500-char split
line: single article per language, no split needed.

Keywords (checked against the master table 2026-11-26, no collision;
row 38 '基因技术与精准医疗' is a different later unit):
  ZH: 基因迁徙线索   EN: ancient human migration genetics

This script writes ONLY the draft article fragments + figure asset. It does
NOT update serial-units.json, does NOT build/deploy the site, and does NOT
submit to Search Console -- those happen when she says 发.
"""
import importlib.util, json, re, zipfile, shutil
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

SLUG = 'migration-traced-in-genes'
TITLE_ZH = '基因迁徙线索：基因留下的迁徙线索'
TITLE_EN = 'Ancient Human Migration Genetics: Migration Traced in Genes'
KW_ZH = '基因迁徙线索'
KW_EN = 'ancient human migration genetics'
DECK_ZH = '化石、工具和基因怎样留下迁徙的线索？一群屡败屡迁的人怎样走向世界？'
DECK_EN = 'How do fossils, tools, and genes trace migration — and how did repeated displacement carry Homo sapiens around the world?'
GUIDE_ZH = ('基因迁徙线索：化石、工具与基因共同留下迁徙的线索；智人约六万至七万年前走出非洲，'
            '屡败屡迁的人群最终遍布世界——《欲望的力量》第 1 章。')
GUIDE_EN = ('Ancient human migration genetics: mitochondrial Eve and Y-chromosomal Adam trace Homo sapiens '
            'leaving Africa for the world — The Power of Desire, Chapter 1.')
KW_STR_ZH = '基因迁徙线索, 欲望的力量, 董洁林, 科技创新史, 人类迁徙, 线粒体夏娃, Y染色体亚当'
KW_STR_EN = ('ancient human migration genetics, The Power of Desire, Jielin Dong, history of innovation, '
             'human migration, mitochondrial Eve, Y-chromosomal Adam')
H3_ZH = '基因留下的迁徙线索'
H3_EN = 'Migration Traced in Genes'

# Caption handling for chapter 1 (format "图1-2：" / "Figure 1-2. ... Source: ...")
def split_caption(lang, text):
    if lang == 'zh':
        m = re.match(r'^图1-2：(.*?)（图片来源：(.+)）$', text)
        main, note = m.group(1), m.group(2)
        # note is "Maulucioni，CC BY 3.0，https://..." -> "图片来源：Maulucioni，CC BY 3.0（https://...）。"
        mm = re.match(r'^(.*?)，(https?://\S+)$', note)
        if mm:
            note = '图片来源：%s（%s）。' % (mm.group(1), mm.group(2))
        else:
            note = '图片来源：' + note + '。'
        return '图1-2：' + main, note, main
    m = re.match(r'^Figure 1-2\. (.*?) Source: (.+)$', text)
    main, note = m.group(1), 'Source: ' + m.group(2)
    if not main.endswith('.'):
        main += '.'
    return 'Figure 1-2. ' + main, note, main

def build(lang, epub_path):
    z = zipfile.ZipFile(epub_path)
    doc = lh.fromstring(z.read('EPUB/unit05.xhtml'))
    body = doc.find('.//body')
    elems = [el for el in body]
    assert ''.join(elems[33].itertext()).strip() == (H3_ZH if lang == 'zh' else H3_EN), elems[33]
    assert ''.join(elems[47].itertext()).strip().startswith('来到中国' if lang == 'zh' else 'Homo sapiens Reach')
    out = ['<div>']
    out.append('<h3>%s</h3>' % (H3_ZH if lang == 'zh' else H3_EN))
    out.append('<p class="article-deck">%s</p>' % (DECK_ZH if lang == 'zh' else DECK_EN))
    out.append('<p class="byline">%s</p>' % ('董洁林' if lang == 'zh' else 'Jielin Dong'))
    n_para = 0
    for i in range(34, 47):
        el = elems[i]
        if el.tag == 'figure':
            continue
        t = ''.join(el.itertext()).strip()
        if i == 37:  # caption paragraph -> fig-caption + figure + fig-note
            cap, note, alt = split_caption(lang, t)
            out.append('<p class="fig-caption">%s</p>' % cap)
            out.append('<figure class="article-fig"><img loading="lazy" src="../assets/articles/power-of-desire-fig-1-2.jpg" alt="%s"/></figure>' % alt)
            out.append('<p class="fig-note">%s</p>' % note)
            continue
        out.append('<p>%s</p>' % inline_html(el))
        n_para += 1
    if lang == 'zh':
        pub = ('<p class="pub-note">本文选自《欲望的力量：人类科技创新简史》（第二版）第 1 章——基因迁徙线索：基因留下的迁徙线索。'
               '上一篇：<a href="articles-power-of-desire-homo-sapiens-in-a-changing-african-environment-part-2.html">'
               '尼安德特人与智人：非洲的智人与变化的环境（续）</a>；下一篇：第 1 章 来到中国大地的智人（待续）。'
               '连载总索引见<a href="serial-power-of-desire.html">《欲望的力量》连载总索引</a>。</p>')
        buy = ('<div class="prod-actions"><a class="buy-btn" href="https://payhip.com/b/ioAfP" '
               'rel="noopener" target="_blank"><span>购买电子书 · $12.99</span></a></div>')
    else:
        pub = ('<p class="pub-note">This article is from Chapter 1, Makers Go Global, of '
               '<em>The Power of Desire: A Brief History of Scientific &amp; Technological Innovation</em> '
               '(second edition) — Ancient Human Migration Genetics: Migration Traced in Genes. '
               'Previous: <a href="articles-power-of-desire-homo-sapiens-in-a-changing-african-environment-part-2.html">'
               'Neanderthals and Homo sapiens: Homo sapiens in a Changing African Environment (continued)</a>. '
               'Next: Chapter 1, Homo sapiens Reach What Is Now China (to follow). '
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
    # counts for verification
    body_text = ''.join(''.join(elems[i].itertext()) for i in range(34, 47) if elems[i].tag == 'p' and i != 37)
    if lang == 'zh':
        n = len(re.sub(r'\s', '', body_text))
    else:
        n = len(body_text.split())
    print(lang, 'file:', fname, 'paras:', n_para, 'count:', n, 'guide_en_len:', len(GUIDE_EN) if lang == 'en' else '-')
    return fname

# figure asset (byte-identical in both EPUBs; extract once from ZH)
z = zipfile.ZipFile(ZH_EPUB)
img = z.read('EPUB/images/img_14_001.jpg')
asset = ASSETS / 'power-of-desire-fig-1-2.jpg'
asset.write_bytes(img)
print('asset:', asset, len(img), 'bytes')

build('zh', ZH_EPUB)
build('en', EN_EPUB)
print('GUIDE_EN len:', len(GUIDE_EN), 'contains kw:', KW_EN.lower() in GUIDE_EN.lower())
print('GUIDE_ZH len:', len(GUIDE_ZH), 'contains kw:', KW_ZH in GUIDE_ZH)
print('KW_STR_EN:', KW_STR_EN)
print('KW_STR_ZH:', KW_STR_ZH)
