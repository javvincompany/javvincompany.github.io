#!/usr/bin/env python3
"""Prepare serial unit #14 (next after unit 13): Chapter 1, section 4,
'Inventing on the Move' / '边走边创'.

Sources: ZH EPUB (Oct 21) and EN EPUB (Oct 28), unit05.xhtml elements
59-79 (heading at 59, next heading '主要参考文献' / 'Selected References'
at 80). Body text reproduced VERBATIM via inline_html from
build_serial_part1.py. 17 body paragraphs + Figure 1-3 + Figure 1-4 +
Table 1-2 (caption paragraph at 71, table at 72). Figure images are
byte-identical in both EPUBs, so one asset each serves both languages.

Verified counts (2026-11-30): ZH 17 body paragraphs, ~1,700 chars
(no spaces, captions/table excluded); EN 17 body paragraphs, ~850 words.
Under the 2,500-char split line: single article per language, no split.

Keywords (checked against the master table 2026-11-30; row 15 already
reserves this section, keywords were blank -- now filled):
  ZH: 边走边创   EN: inventing on the move

Buy buttons: EN uses the English eBook https://payhip.com/b/LdW15 plus
the paperback https://www.amazon.com/dp/1602670315 ($29.99); ZH uses the
Chinese eBook https://payhip.com/b/ioAfP only (no paperback button --
Chinese paperback is not on Amazon).

This script writes ONLY the draft article fragments + figure assets. It
does NOT update serial-units.json (published stays false), does NOT build/
deploy the site, and does NOT submit to Search Console -- those happen
when she says 发.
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

SLUG = 'inventing-on-the-move'
TITLE_ZH = '边走边创'
TITLE_EN = 'Inventing on the Move'
KW_ZH = '边走边创'
KW_EN = 'inventing on the move'
DECK_ZH = '新环境逼出新办法：骨针、取火、居所与装饰，怎样在迁徙中一次次重新发明？'
DECK_EN = ('New environments demanded new solutions: bone needles, fire-making, '
           'shelters, and ornament — how did migration keep forcing reinvention?')
GUIDE_ZH = ('边走边创：智人在走向世界的过程中，因地制宜地发明骨针、取火、居所与装饰；'
            '迁徙中的挫折一次次迫使人创造——《欲望的力量》第 1 章。')
GUIDE_EN = ('Inventing on the move: bone needles, fire, shelters, and ornament '
            'reinvented for new worlds — The Power of Desire, Chapter 1.')
KW_STR_ZH = '边走边创, 欲望的力量, 董洁林, 科技创新史, 骨针, 取火, 旧石器时代'
KW_STR_EN = ('inventing on the move, The Power of Desire, Jielin Dong, history of innovation, '
             'bone needles, fire-making, Paleolithic technology')
H3_ZH = '边走边创'
H3_EN = 'Inventing on the Move'

assert len(TITLE_EN) <= 60, (TITLE_EN, len(TITLE_EN))
assert len(GUIDE_EN) <= 160, (GUIDE_EN, len(GUIDE_EN))
assert len(GUIDE_ZH) <= 160, (GUIDE_ZH, len(GUIDE_ZH))
assert KW_EN.lower() in GUIDE_EN.lower(), GUIDE_EN
assert KW_ZH in GUIDE_ZH, GUIDE_ZH

CAP_FIG_ZH = re.compile(r'^图1-([34])：(.*?)（(.+)）$')
CAP_FIG_EN = re.compile(r'^Figure 1-([34])\. (.*?)\. Photograph by the author at (.+)$')
CAP_TAB_ZH = re.compile(r'^表1-2：(.*)$')
CAP_TAB_EN = re.compile(r'^Table 1-2\. (.*)$')

FIG_ASSET = {63: 'power-of-desire-fig-1-3.jpg', 66: 'power-of-desire-fig-1-4.jpg'}


def split_fig_caption(lang, text):
    if lang == 'zh':
        m = CAP_FIG_ZH.match(text)
        num, main, note = m.group(1), m.group(2), m.group(3)
        return '图1-%s：%s' % (num, main), note + '。', main
    m = CAP_FIG_EN.match(text)
    num, main, note = m.group(1), m.group(2), m.group(3)
    note = 'Photograph by the author at ' + note
    if not note.endswith('.'):
        note += '.'
    return 'Figure 1-%s. %s.' % (num, main), note, main + '.'


def render_table(el):
    rows = []
    for ri, tr in enumerate(el.findall('tr')):
        cells = []
        for cell in tr:
            tag = 'th' if ri == 0 else 'td'
            cells.append('<%s>%s</%s>' % (tag, inline_html(cell), tag))
        rows.append('<tr>%s</tr>' % ''.join(cells))
    return '<table>\n%s\n</table>' % '\n'.join(rows)


def build(lang, epub_path):
    z = zipfile.ZipFile(epub_path)
    doc = lh.fromstring(z.read('EPUB/unit05.xhtml'))
    body = doc.find('.//body')
    elems = [el for el in body]
    assert ''.join(elems[59].itertext()).strip() == (H3_ZH if lang == 'zh' else H3_EN), elems[59]
    assert ''.join(elems[80].itertext()).strip().startswith('主要参考文献' if lang == 'zh' else 'Selected References')
    out = ['<div>']
    out.append('<h3>%s</h3>' % (H3_ZH if lang == 'zh' else H3_EN))
    out.append('<p class="article-deck">%s</p>' % (DECK_ZH if lang == 'zh' else DECK_EN))
    out.append('<p class="byline">%s</p>' % ('董洁林' if lang == 'zh' else 'Jielin Dong'))
    n_para = 0
    i = 60
    while i < 80:
        el = elems[i]
        if el.tag == 'figure':
            cap, note, alt = split_fig_caption(lang, ''.join(elems[i + 1].itertext()).strip())
            out.append('<p class="fig-caption">%s</p>' % cap)
            out.append('<figure class="article-fig"><img loading="lazy" src="../assets/articles/%s" alt="%s"/></figure>'
                       % (FIG_ASSET[i], alt))
            out.append('<p class="fig-note">%s</p>' % note)
            i += 2
            continue
        if el.tag == 'p':
            t = ''.join(el.itertext()).strip()
            m_tab = (CAP_TAB_ZH if lang == 'zh' else CAP_TAB_EN).match(t)
            if m_tab:
                out.append('<p class="fig-caption">%s</p>' % t)
                i += 1
                continue
            out.append('<p>%s</p>' % inline_html(el))
            n_para += 1
            i += 1
            continue
        if el.tag == 'table':
            out.append(render_table(el))
            i += 1
            continue
        raise AssertionError('unhandled element: %s at %d' % (el.tag, i))
    if lang == 'zh':
        pub = ('<p class="pub-note">本文选自《欲望的力量：人类科技创新简史》（第二版）第 1 章——边走边创。'
               '上一篇：<a href="articles-power-of-desire-homo-sapiens-reach-what-is-now-china.html">'
               '东亚智人祖源：来到中国大地的智人</a>；下一篇：第 2 章 从觅食到农耕（待续）。'
               '连载总索引见<a href="serial-power-of-desire.html">《欲望的力量》连载总索引</a>。</p>')
        buy = ('<div class="prod-actions"><a class="buy-btn" href="https://payhip.com/b/ioAfP" '
               'rel="noopener" target="_blank"><span>购买电子书 · $12.99</span></a></div>')
    else:
        pub = ('<p class="pub-note">This article is from Chapter 1, Makers Go Global, of '
               '<em>The Power of Desire: A Brief History of Scientific &amp; Technological Innovation</em> '
               '(second edition) — Inventing on the Move. '
               'Previous: <a href="articles-power-of-desire-homo-sapiens-reach-what-is-now-china.html">'
               'Ancient East Asian Ancestry: Homo sapiens Reach What Is Now China</a>. '
               'Next: Chapter 2, From Foraging to Farming (to follow). '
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
    body_text = ''.join(''.join(elems[i].itertext()) for i in range(60, 80)
                        if elems[i].tag == 'p' and i not in (64, 67, 71))
    if lang == 'zh':
        n = len(re.sub(r'\s', '', body_text))
    else:
        n = len(body_text.split())
    print(lang, 'file:', fname, 'paras:', n_para, 'count:', n)
    return fname


# figure assets (byte-identical in both EPUBs; extract once from ZH)
z = zipfile.ZipFile(ZH_EPUB)
for idx, asset_name in ((63, 'power-of-desire-fig-1-3.jpg'), (66, 'power-of-desire-fig-1-4.jpg')):
    src = 'EPUB/images/img_14_00%d.jpg' % (2 if idx == 63 else 3)
    data = z.read(src)
    asset = ASSETS / asset_name
    asset.write_bytes(data)
    print('asset:', asset, len(data), 'bytes')

build('zh', ZH_EPUB)
build('en', EN_EPUB)
print('GUIDE_EN len:', len(GUIDE_EN), 'contains kw:', KW_EN.lower() in GUIDE_EN.lower())
print('GUIDE_ZH len:', len(GUIDE_ZH), 'contains kw:', KW_ZH in GUIDE_ZH)
print('TITLE_EN len:', len(TITLE_EN), '| TITLE_ZH len:', len(TITLE_ZH))
