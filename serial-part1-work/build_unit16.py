#!/usr/bin/env python3
"""Prepare serial unit #16 (next after unit 15): Chapter 2, section 1,
'From Foraging to Farming' / '从觅食到农耕'.

Sources: ZH EPUB (Oct 21) and EN EPUB (Oct 28), unit06.xhtml elements
12-45 (heading at 12, next heading 'Shennong Was More Likely a Woman' /
'“神农”更可能是女人' at 46).

SPLIT (verified 2026-12-02): whole section ZH 2,882 chars (no spaces) --
over the 2,500-char split line, so it is split into two articles at the
logical node, the sub-heading at element 28 ('用辛劳降低生存风险' /
'Working Harder to Reduce the Risk of Going Hungry'), the same precedent
as unit 5 (population, split into main + continued). Part 1 = elements
13-27 (domestication of barley/wheat/rice/millet/maize + figure 2-2);
part 2 = elements 28-45 (sub-heading + the hardship / why-farm argument).
Counts are printed by this script; both parts are well under 2,500 chars.

Figure 2-2: ZH img_20_001.jpg (61,393 bytes, 1100x802) and EN
img_15_001.jpg (61,373 bytes, 1100x805) are NOT byte-identical, so two
assets are written: power-of-desire-fig-2-2.jpg and
power-of-desire-fig-2-2-en.jpg (unlike unit 12's figure, which was
byte-identical in both EPUBs and used one asset).

Keywords (checked against the master table 2026-12-02, no collision):
  part 1  ZH: 作物驯化        EN: crop domestication
  part 2  ZH: 为何走进农耕    EN: why people took up farming

Deploy note (NOT done here): the split adds one index row, as the
population split did -- insert a serial-units.json entry after index 15
(slug from-foraging-to-farming-part-2, en 'From Foraging to Farming
(continued)', zh '从觅食到农耕（续）', published true, href
articles-power-of-desire-from-foraging-to-farming-part-2.html) and a
matching keyword-table row after row 16; add the four ARTICLES entries
in build_pages.py (titles/guides/keywords printed below); then build,
deploy, and submit to Search Console when she says 发.

This script writes ONLY the draft article fragments + figure assets. It
does NOT update serial-units.json, build_pages.py, or the keyword table,
does NOT build/deploy the site, and does NOT submit to Search Console.
"""
import importlib.util, re, zipfile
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

SLUG1 = 'from-foraging-to-farming'
SLUG2 = 'from-foraging-to-farming-part-2'
TITLE_ZH1 = '作物驯化：从觅食到农耕'
TITLE_EN1 = 'Crop Domestication: From Foraging to Farming'
TITLE_ZH2 = '为何走进农耕：从觅食到农耕（续）'
TITLE_EN2 = 'Why People Took Up Farming'
KW_ZH1 = '作物驯化'
KW_EN1 = 'crop domestication'
KW_ZH2 = '为何走进农耕'
KW_EN2 = 'why people took up farming'
DECK_ZH1 = '野生大麦、小麦、水稻、粟和玉米怎样变成栽培作物？驯化持续几千年，收割与留种一点一点改变了谷物。'
DECK_EN1 = 'How did wild barley, wheat, rice, millet, and maize become crops? Domestication took thousands of years of harvesting and seed-saving.'
DECK_ZH2 = '农耕辛苦、损害健康、还要看天吃饭，人们为什么还要走进田地？风险、气候与人口给出了线索。'
DECK_EN2 = 'Farming was hard on the body and at the mercy of the weather — so why did people take it up? Risk, climate, and population hold the clues.'
GUIDE_ZH1 = ('作物驯化：西亚的大麦小麦、中国的水稻与小米、墨西哥的玉米，怎样在几千年的收割与留种中变成栽培作物'
             '——《欲望的力量》第 2 章。')
GUIDE_EN1 = ('Crop domestication: barley and wheat in Southwest Asia, rice and millet in China, maize in Mexico — '
             'how harvesting and seed-saving turned wild plants into crops over thousands of years '
             '— The Power of Desire, Chapter 2.')
GUIDE_ZH2 = ('为何走进农耕：农耕辛苦又看天吃饭，人们为什么还要走进田地？新仙女木事件、风险感知与人口增长提供了一条线索'
             '——《欲望的力量》第 2 章。')
GUIDE_EN2 = ('Why people took up farming: farming was hard and weather-dependent, yet people entered the fields anyway '
             '— the Younger Dryas, risk, and population growth offer a clue — The Power of Desire, Chapter 2.')
KW_STR_ZH1 = '作物驯化, 欲望的力量, 董洁林, 科技创新史, 农业革命, 大麦, 小麦, 水稻, 粟, 玉米'
KW_STR_EN1 = ('crop domestication, The Power of Desire, Jielin Dong, history of innovation, '
              'Agricultural Revolution, barley, wheat, rice, millet, maize')
KW_STR_ZH2 = '为何走进农耕, 欲望的力量, 董洁林, 科技创新史, 农业革命, 新仙女木事件, 风险, 人口增长'
KW_STR_EN2 = ('why people took up farming, The Power of Desire, Jielin Dong, history of innovation, '
              'Agricultural Revolution, Younger Dryas, risk, population growth')
H3_ZH = '从觅食到农耕'
H3_EN = 'From Foraging to Farming'
H3_ZH2 = '用辛劳降低生存风险'
H3_EN2 = 'Working Harder to Reduce the Risk of Going Hungry'

def split_caption(lang, text):
    if lang == 'zh':
        m = re.match(r'^图2-2：(.*?)（图片绘制：(.+)）。$', text)
        assert m, text
        return '图2-2：' + m.group(1), '图片绘制：' + m.group(2) + '。', m.group(1)
    m = re.match(r'^Figure 2-2\. (.*?)\. Illustration by (.+)\.$', text)
    assert m, text
    return 'Figure 2-2. ' + m.group(1) + '.', 'Illustration by ' + m.group(2) + '.', m.group(1) + '.'

def pub_buy(lang, part):
    if lang == 'zh':
        if part == 1:
            pub = ('<p class="pub-note">本文选自《欲望的力量：人类科技创新简史》（第二版）第 2 章——作物驯化：从觅食到农耕。'
                   '上一篇：<a href="articles-power-of-desire-inventing-on-the-move.html">边走边创</a>；'
                   '下一篇：从觅食到农耕（续）（待续）。'
                   '连载总索引见<a href="serial-power-of-desire.html">《欲望的力量》连载总索引</a>。</p>')
        else:
            pub = ('<p class="pub-note">本文选自《欲望的力量：人类科技创新简史》（第二版）第 2 章——为何走进农耕：从觅食到农耕（续）。'
                   '上一篇：<a href="articles-power-of-desire-from-foraging-to-farming.html">作物驯化：从觅食到农耕</a>；'
                   '下一篇：第 2 章 “神农”更可能是女人（待续）。'
                   '连载总索引见<a href="serial-power-of-desire.html">《欲望的力量》连载总索引</a>。</p>')
        buy = ('<div class="prod-actions"><a class="buy-btn" href="https://payhip.com/b/ioAfP" '
               'rel="noopener" target="_blank"><span>购买电子书 · $12.99</span></a></div>')
    else:
        if part == 1:
            pub = ('<p class="pub-note">This article is from Chapter 2, The Trap of the Agricultural Revolution, of '
                   '<em>The Power of Desire: A Brief History of Scientific &amp; Technological Innovation</em> '
                   '(second edition) — Crop Domestication: From Foraging to Farming. '
                   'Previous: <a href="articles-power-of-desire-inventing-on-the-move.html">'
                   'Inventing on the Move</a>. '
                   'Next: From Foraging to Farming (continued) (to follow). '
                   'See the <a href="serial-power-of-desire.html">full serialization index</a>.</p>')
        else:
            pub = ('<p class="pub-note">This article is from Chapter 2, The Trap of the Agricultural Revolution, of '
                   '<em>The Power of Desire: A Brief History of Scientific &amp; Technological Innovation</em> '
                   '(second edition) — Why People Took Up Farming: From Foraging to Farming (continued). '
                   'Previous: <a href="articles-power-of-desire-from-foraging-to-farming.html">'
                   'Crop Domestication: From Foraging to Farming</a>. '
                   'Next: Chapter 2, Shennong Was More Likely a Woman (to follow). '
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
    assert ''.join(elems[12].itertext()).strip() == (H3_ZH if lang == 'zh' else H3_EN), elems[12]
    assert ''.join(elems[28].itertext()).strip() == (H3_ZH2 if lang == 'zh' else H3_EN2), elems[28]
    assert ''.join(elems[46].itertext()).strip().startswith('“神农”' if lang == 'zh' else 'Shennong')

    # ---- part 1: elements 13-27 (figure 22 + caption 23) ----
    out = ['<div>']
    out.append('<h3>%s</h3>' % H3_ZH if lang == 'zh' else '<h3>%s</h3>' % H3_EN)
    out.append('<p class="article-deck">%s</p>' % (DECK_ZH1 if lang == 'zh' else DECK_EN1))
    out.append('<p class="byline">%s</p>' % ('董洁林' if lang == 'zh' else 'Jielin Dong'))
    n_para = 0
    for i in range(13, 28):
        el = elems[i]
        if el.tag == 'figure':
            continue  # figure emitted with its caption below
        t = ''.join(el.itertext()).strip()
        if i == 23:  # caption paragraph -> fig-caption + figure + fig-note
            cap, note, alt = split_caption(lang, t)
            fname = 'power-of-desire-fig-2-2.jpg' if lang == 'zh' else 'power-of-desire-fig-2-2-en.jpg'
            out.append('<p class="fig-caption">%s</p>' % cap)
            out.append('<figure class="article-fig"><img loading="lazy" src="../assets/articles/%s" alt="%s"/></figure>'
                       % (fname, alt))
            out.append('<p class="fig-note">%s</p>' % note)
            continue
        out.append('<p>%s</p>' % inline_html(el))
        n_para += 1
    pub, buy = pub_buy(lang, 1)
    out.append(pub)
    out.append(buy)
    out.append('</div>')
    fname = SRC / ('%s-power-of-desire-%s.html' % (lang, SLUG1))
    fname.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print(lang, 'part1 file:', fname, 'paras:', n_para, 'count:', count(lang, elems, 13, 27, skip=(23,)))

    # ---- part 2: sub-heading 28 + elements 29-45 ----
    out = ['<div>']
    out.append('<h3>%s</h3>' % (H3_ZH2 if lang == 'zh' else H3_EN2))
    out.append('<p class="article-deck">%s</p>' % (DECK_ZH2 if lang == 'zh' else DECK_EN2))
    out.append('<p class="byline">%s</p>' % ('董洁林' if lang == 'zh' else 'Jielin Dong'))
    n_para = 0
    for i in range(29, 46):
        el = elems[i]
        assert el.tag == 'p', (i, el.tag)
        out.append('<p>%s</p>' % inline_html(el))
        n_para += 1
    pub, buy = pub_buy(lang, 2)
    out.append(pub)
    out.append(buy)
    out.append('</div>')
    fname = SRC / ('%s-power-of-desire-%s.html' % (lang, SLUG2))
    fname.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print(lang, 'part2 file:', fname, 'paras:', n_para, 'count:', count(lang, elems, 29, 45))

# figure assets (ZH and EN differ slightly; write both)
z = zipfile.ZipFile(ZH_EPUB)
img = z.read('EPUB/images/img_20_001.jpg')
(ASSETS / 'power-of-desire-fig-2-2.jpg').write_bytes(img)
print('asset zh:', ASSETS / 'power-of-desire-fig-2-2.jpg', len(img), 'bytes')
z2 = zipfile.ZipFile(EN_EPUB)
img2 = z2.read('EPUB/images/img_15_001.jpg')
(ASSETS / 'power-of-desire-fig-2-2-en.jpg').write_bytes(img2)
print('asset en:', ASSETS / 'power-of-desire-fig-2-2-en.jpg', len(img2), 'bytes')

build('zh', ZH_EPUB)
build('en', EN_EPUB)
for tag, g, kw in [('ZH1', GUIDE_ZH1, KW_ZH1), ('EN1', GUIDE_EN1, KW_EN1),
                   ('ZH2', GUIDE_ZH2, KW_ZH2), ('EN2', GUIDE_EN2, KW_EN2)]:
    print('GUIDE_%s len:' % tag, len(g), 'contains kw:', kw in g if tag.startswith('ZH') else kw.lower() in g.lower())
print('KW_STR_ZH1:', KW_STR_ZH1)
print('KW_STR_EN1:', KW_STR_EN1)
print('KW_STR_ZH2:', KW_STR_ZH2)
print('KW_STR_EN2:', KW_STR_EN2)
print('TITLES:', TITLE_ZH1, '|', TITLE_EN1, '|', TITLE_ZH2, '|', TITLE_EN2)
