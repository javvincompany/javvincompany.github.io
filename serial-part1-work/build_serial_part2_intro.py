#!/usr/bin/env python3
"""Generate the Part II introduction serial article fragments (unit #10).

Sources: ZH EPUB (Oct 21) and EN EPUB (Oct 28) unit04.xhtml — the Part II
introduction (导言), 13 body paragraphs + 3 figures in both languages.
Body text is reproduced VERBATIM; only figures are converted to
<figure class="article-fig"> with fig-caption / fig-note, and the fixed
ending (pub-note + buy buttons) is appended.

Figure images are extracted from the EPUBs into website/assets/articles/
as power-of-desire-fig-ii<N>[-en].<ext>.

Part II caption formats differ from Part I:
- ZH: "图II-1 <text>" (space, not ：); trailing （数据来源：...） is split
  off as fig-note; II-1's source is a SEPARATE following paragraph, which
  is consumed as the fig-note.
- EN: "Figure II-1. <text>"; trailing "(Source: ...)" parenthetical or
  ". Source: " is split off as fig-note.

Titles/guides/keywords are also added to keywords.json under key "10".
Guides are 150-160 chars and contain the main keyword (case-insensitive).
"""
import importlib.util, json, re, zipfile, html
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

SLUG = 'part-2-introduction'
H3 = {'zh': '必需篇导言', 'en': 'Introduction'}
DECK_ZH = '人类怎样改变获取食物、抵御寒冷的方式？生存与温饱的创新如何扩大了可利用的资源，支撑了人口繁衍？'
DECK_EN = ('How did humans change how they obtain food and protect themselves from '
           'the cold — and how did subsistence innovation expand resources and sustain population growth?')
GUIDE_ZH = ('生存温饱创新：人类怎样改变获取食物、抵御寒冷的方式？从走出非洲、开垦土地，到烹调食物、纺织衣物，'
            '生存与温饱技术扩大了可利用的资源，提高了土地承载人口的能力；约四成生存温饱类重大成就出现于公元前5000年及更早时期，'
            '耕作、灌溉与食物加工技术随后数千年继续积累，至公元之初已占约74%——《欲望的力量》第二编导言。')
GUIDE_EN = ('History of subsistence innovation: how humans changed how they obtain food and stay warm — '
            'leaving Africa, farming, cooking, and textiles — The Power of Desire.')
KW_STR_ZH = '生存温饱创新, 欲望的力量, 董洁林, 科技创新史, 生存与温饱, 农业, 食物与纺织'
KW_STR_EN = ('history of subsistence innovation, The Power of Desire, Jielin Dong, '
             'history of innovation, subsistence, agriculture, food and textiles')
TITLE_ZH = '生存温饱创新：必需篇导言'
TITLE_EN = 'History of Subsistence Innovation: Introduction'
KW_ZH = '生存温饱创新'
KW_EN = 'history of subsistence innovation'

CAP_ZH = re.compile(r'^图II-(\d+)\s+(.*)$')
CAP_EN = re.compile(r'^Figure II-(\d+)\.\s+(.*)$')
NOTE_PARA_ZH = re.compile(r'^（数据来源：(.+)）$')

def is_caption(lang, text):
    return bool(CAP_ZH.match(text) if lang == 'zh' else CAP_EN.match(text))

def split_caption(lang, text):
    """Return (fig_no, caption_main, note_or_None, alt)."""
    if lang == 'zh':
        m = CAP_ZH.match(text)
        num, rest = m.group(1), m.group(2)
        mm = re.match(r'^(.*?)（(.+)）$', rest)
        if mm:
            return num, '图II-%s　%s' % (num, mm.group(1)), mm.group(2), mm.group(1)
        return num, '图II-%s　%s' % (num, rest), None, rest
    m = CAP_EN.match(text)
    num, rest = m.group(1), m.group(2)
    mm = re.match(r'^(.*?) \(Source: (.+)\)$', rest)
    if mm:
        main, note = mm.group(1), 'Source: ' + mm.group(2)
        main = main if main.endswith('.') else main + '.'
        return num, 'Figure II-%s. %s' % (num, main), note, main
    if '. Source: ' in rest:
        main, note = rest.split('. Source: ', 1)
        return num, 'Figure II-%s. %s.' % (num, main), 'Source: ' + note, main + '.'
    main = rest if rest.endswith('.') else rest + '.'
    return num, 'Figure II-%s. %s' % (num, main), None, main

def parse_unit04(path):
    """Return the ordered body elements (p / figure) of unit04.xhtml, skipping h1."""
    z = zipfile.ZipFile(path)
    doc = b.lh.fromstring(z.read('EPUB/unit04.xhtml'))
    body = doc.find('.//body')
    elems = [el for el in body if el.tag in ('p', 'figure')]
    return elems, z

def render_elements(lang, elements, z, stats):
    out = []
    i = 0
    while i < len(elements):
        el = elements[i]
        if el.tag == 'figure':
            img = el.find('.//img')
            src = img.get('src')
            imgname = src.split('/')[-1]
            cap_text, note = None, None
            if i + 1 < len(elements) and elements[i+1].tag == 'p':
                t = ' '.join(elements[i+1].text_content().split())
                if is_caption(lang, t):
                    cap_text = t
                    i += 1
                    # ZH II-1: source note is a separate following paragraph
                    if lang == 'zh' and i + 1 < len(elements) and elements[i+1].tag == 'p':
                        nt = ' '.join(elements[i+1].text_content().split())
                        nm = NOTE_PARA_ZH.match(nt)
                        if nm:
                            note = '数据来源：' + nm.group(1)
                            i += 1
            assert cap_text, 'figure without caption in %s' % lang
            num, cap_main, cap_note, alt = split_caption(lang, cap_text)
            if cap_note:
                assert note is None, 'two notes for figure %s' % num
                note = cap_note
            ext = imgname.rsplit('.', 1)[1]
            suffix = '' if lang == 'zh' else '-en'
            fname = 'power-of-desire-fig-ii%s%s.%s' % (num, suffix, ext)
            data = z.read('EPUB/images/' + imgname)
            (ASSETS / fname).write_bytes(data)
            out.append('<p class="fig-caption">%s</p>' % html.escape(cap_main))
            out.append('<figure class="article-fig"><img loading="lazy" src="../assets/articles/%s" alt="%s"/></figure>'
                       % (fname, html.escape(alt, quote=True)))
            if note:
                out.append('<p class="fig-note">%s</p>' % html.escape(note))
            stats['figures'] += 1
            stats['captions'].append((num, cap_main[:60], 'note' if note else 'no-note'))
        elif el.tag == 'p':
            t = ' '.join(el.text_content().split())
            if is_caption(lang, t):
                raise AssertionError('orphan caption paragraph: %s' % t[:60])
            if NOTE_PARA_ZH.match(t):
                raise AssertionError('orphan source-note paragraph: %s' % t[:60])
            out.append('<p>%s</p>' % inline_html(el))
            stats['paras'] += 1
        i += 1
    return out

def ending(lang):
    if lang == 'zh':
        pub = ('<p class="pub-note">本文选自《欲望的力量：人类科技创新简史》（第二版）第二编“必需篇 生存与温饱”导言——'
               '生存温饱创新：必需篇导言。上一篇：<a href="articles-power-of-desire-population-size-and-scientific-and-technological-innovation-part-2.html">'
               '重大创新结构：人口规模与科技创新（续）</a>；下一篇：第 1 章 非洲的智人与变化的环境（待续）。'
               '连载总索引见<a href="serial-power-of-desire.html">《欲望的力量》连载总索引</a>。</p>')
        buy = ('<div class="prod-actions"><a class="buy-btn" href="https://payhip.com/b/ioAfP" rel="noopener" target="_blank">'
               '<span>购买电子书 · $12.99</span></a></div>')
    else:
        pub = ('<p class="pub-note">This article is the introduction to Part II, Necessities: Subsistence, of '
               '<em>The Power of Desire: A Brief History of Scientific &amp; Technological Innovation</em> '
               '(second edition) — History of Subsistence Innovation: Introduction. '
               'Previous: <a href="articles-power-of-desire-population-size-and-scientific-and-technological-innovation-part-2.html">'
               'Structure of Major Innovation</a>. '
               'Next: Chapter 1, Homo sapiens in a Changing African Environment (to follow). '
               'See the <a href="serial-power-of-desire.html">full serialization index</a>.</p>')
        buy = ('<div class="prod-actions"><a class="buy-btn" href="https://payhip.com/b/LdW15" rel="noopener" target="_blank">'
               '<span>Buy the eBook · $12.99</span></a><a class="buy-btn" href="https://www.amazon.com/dp/1602670315" '
               'rel="noopener" target="_blank"><span>Buy the Paperback · $29.99</span></a></div>')
    return [pub, buy]

def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    # verify title/guide constraints (Part I rules)
    assert len(TITLE_EN) <= 60, len(TITLE_EN)
    assert len(TITLE_ZH) <= 60, len(TITLE_ZH)
    assert 150 <= len(GUIDE_EN) <= 160, len(GUIDE_EN)
    assert 150 <= len(GUIDE_ZH) <= 160, len(GUIDE_ZH)
    assert KW_EN.lower() in GUIDE_EN.lower(), 'EN guide lacks keyword'
    assert KW_ZH in GUIDE_ZH, 'ZH guide lacks keyword'
    report = {}
    for lang, epub in (('zh', ZH_EPUB), ('en', EN_EPUB)):
        elements, z = parse_unit04(epub)
        stats = {'paras': 0, 'figures': 0, 'captions': []}
        body = render_elements(lang, elements, z, stats)
        assert stats['paras'] == 13, (lang, stats['paras'])
        assert stats['figures'] == 3, (lang, stats['figures'])
        # verbatim body size
        chars = sum(len(' '.join(el.text_content().split())) for el in elements if el.tag == 'p')
        words = sum(len(' '.join(el.text_content().split()).split()) for el in elements if el.tag == 'p')
        byline = '董洁林' if lang == 'zh' else 'Jielin Dong'
        lines = ['<div>',
                 '<h3>%s</h3>' % html.escape(H3[lang]),
                 '<p class="article-deck">%s</p>' % html.escape(DECK_ZH if lang == 'zh' else DECK_EN),
                 '<p class="byline">%s</p>' % byline]
        lines += body
        lines += ending(lang)
        lines.append('</div>')
        out_path = SRC / ('%s-power-of-desire-%s.html' % (lang, SLUG))
        out_path.write_text('\n'.join(lines) + '\n')
        report[lang] = {'file': str(out_path), 'paras': stats['paras'],
                        'figures': stats['figures'], 'captions': stats['captions'],
                        'p_chars': chars, 'p_words': words}
        print('%s: %s | paras=%d figs=%d | p_chars=%d p_words=%d'
              % (lang.upper(), out_path.name, stats['paras'], stats['figures'], chars, words))
    # keywords.json: add key "10"
    kw = json.load(open(WORK / 'keywords.json'))
    kw['kw_en']['10'] = KW_EN
    kw['kw_zh']['10'] = KW_ZH
    kw['titles_en']['10'] = TITLE_EN
    kw['titles_zh']['10'] = TITLE_ZH
    kw['guides_en']['10'] = GUIDE_EN
    kw['guides_zh']['10'] = GUIDE_ZH
    json.dump(kw, open(WORK / 'keywords.json', 'w'), ensure_ascii=False, indent=1)
    print('keywords.json: key 10 added (kw/titles/guides, en+zh)')
    json.dump(report, open(WORK / 'build_part2_intro_report.json', 'w'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main()
