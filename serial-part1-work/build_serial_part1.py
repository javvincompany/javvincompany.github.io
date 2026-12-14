#!/usr/bin/env python3
"""Generate the 10 Part I serial article fragments for The Power of Desire.

Sources: ZH EPUB (Oct 21, verified identical to Oct 27 interior PDF) and
EN EPUB (Oct 28) unit03.xhtml — the Part I opening (intro + 5 sections +
references). Body text is reproduced VERBATIM; only figures are converted
to <figure class="article-fig"> with fig-caption / fig-note, and the fixed
ending (pub-note + related links + buy buttons) is appended.

Figure images are extracted from the EPUBs into website/assets/articles/
as power-of-desire-fig-i<N>[ -en].<ext>.

Keywords/titles/guides come from keywords.json (verified 2026-11-23:
all titles <=60 chars containing the keyword; all guides 150-160 chars
containing the keyword; no collisions with published main keywords).
"""
import json, re, zipfile, html, shutil
from pathlib import Path
from lxml import html as lh

WORK = Path('/home/hatch/workspace/website/serial-part1-work')
WEB = Path('/home/hatch/workspace/website')
ASSETS = WEB / 'assets' / 'articles'
SRC = WEB / 'articles-src'

ZH_EPUB = '/home/hatch/workspace/goals/book-kdp-paperback-listing/files/ebook-zh-kdp.epub'
EN_EPUB = '/home/hatch/workspace/kdp-package-20261028/kindle/ebook-en-kdp.epub'

KW = json.load(open(WORK / 'keywords.json'))
SLUGS = [
    'human-needs-and-the-dynamics-of-innovation',
    'six-categories-of-scientific-and-technological-value',
    'ten-thousand-years-at-the-scientific-and-technological-frontier',
    'three-great-scientific-and-technological-revolutions',
    'population-size-and-scientific-and-technological-innovation',
]

DECKS_ZH = {
    1: '人为什么要创新？欲望、社会需求与外部条件怎样共同推动创造？',
    2: '按人的需求为科技分类，六类价值如何涵盖全部科技成就？',
    3: '过去一万多年，科技前沿怎样演进，又呈现出怎样的长期趋势？',
    4: '生存、交流、效率——三次大革命如何改变了人类社会？',
    5: '人口越多，重大创新就越多吗？人口规模与科技创新有什么关系？',
}
DECKS_EN = {
    1: 'Why do humans innovate? How do desires, social needs, and external conditions drive creation together?',
    2: 'Classifying science and technology by human needs — what do the six categories cover?',
    3: 'Over more than ten thousand years, how has the technological frontier evolved, and what long-term patterns emerge?',
    4: 'Subsistence, communication, efficiency — how did three great revolutions change human society?',
    5: 'Do more people mean more major innovations? What is the relationship between population size and technological innovation?',
}

KW_STR_ZH = {
    1: '需求创新动力学, 欲望的力量, 董洁林, 科技创新史, 马斯洛需求理论, 人类为什么创新',
    2: '科技六类价值, 欲望的力量, 董洁林, 科技创新史, 科技分类, 需求理论',
    3: '万年科技前沿, 欲望的力量, 董洁林, 科技创新史, 重大科技成就, 科技前沿',
    4: '三次科技革命, 欲望的力量, 董洁林, 科技创新史, 生存革命, 交流革命, 效率革命',
    5: '人口与科技创新, 欲望的力量, 董洁林, 科技创新史, 重大首创, 人口规模',
}
KW_STR_EN = {
    1: 'Maslow hierarchy of needs innovation, The Power of Desire, Jielin Dong, history of innovation, Maslow needs, why humans innovate',
    2: 'six categories of technological value, The Power of Desire, Jielin Dong, history of innovation, classification of technology, needs framework',
    3: 'ten thousand years of innovation, The Power of Desire, Jielin Dong, history of innovation, major achievements, technological frontier',
    4: 'three great technological revolutions, The Power of Desire, Jielin Dong, history of innovation, Subsistence Revolution, Communication Revolution, Efficiency Revolution',
    5: 'population size and technological innovation, The Power of Desire, Jielin Dong, history of innovation, major firsts, population and innovation',
}

CAP_ZH = re.compile(r'^图I-(\d+)：(.*)$')
CAP_EN = re.compile(r'^Figure I-(\d+)\.\s+(.*)$')

def inline_html(el):
    """Convert an EPUB <p> (text + inline spans) to HTML, escaping text."""
    out = []
    def walk(node):
        if node.text:
            out.append(html.escape(node.text))
        for ch in node:
            if ch.tag == 'a' and ch.get('href'):
                out.append('<a href="%s">' % html.escape(ch.get('href'), quote=True))
                walk(ch)
                out.append('</a>')
            elif ch.tag in ('i', 'em'):
                out.append('<i>'); walk(ch); out.append('</i>')
            elif ch.tag in ('b', 'strong'):
                out.append('<b>'); walk(ch); out.append('</b>')
            elif ch.tag in ('sup', 'sub'):
                out.append('<%s>' % ch.tag); walk(ch); out.append('</%s>' % ch.tag)
            else:
                walk(ch)
            if ch.tail:
                out.append(html.escape(ch.tail))
    walk(el)
    return ''.join(out)

def split_caption(lang, text):
    """Split a caption paragraph into (fig_no, caption_main, note_or_None, alt)."""
    if lang == 'zh':
        m = CAP_ZH.match(text)
        num, rest = m.group(1), m.group(2)
        mm = re.match(r'^(.*?)（(.+)）$', rest)
        if mm:
            return num, '图I-%s　%s' % (num, mm.group(1)), mm.group(2), mm.group(1)
        return num, '图I-%s　%s' % (num, rest), None, rest
    m = CAP_EN.match(text)
    num, rest = m.group(1), m.group(2)
    if '. Source: ' in rest:
        main, note = rest.split('. Source: ', 1)
        return num, 'Figure I-%s. %s.' % (num, main), 'Source: ' + note, main + '.'
    return num, 'Figure I-%s. %s' % (num, rest), None, rest

def is_caption(lang, text):
    return bool(CAP_ZH.match(text) if lang == 'zh' else CAP_EN.match(text))

def parse_epub(path):
    """Return (intro_elements, sections, ref_elements) in document order.
    sections: list of (h2_title, [elements]) for the 5 sections.
    elements are lxml nodes (p / figure)."""
    z = zipfile.ZipFile(path)
    doc = lh.fromstring(z.read('EPUB/unit03.xhtml'))
    body = doc.find('.//body')
    intro, sections, refs = [], [], []
    cur = None  # None=intro, ('sec', title), ('ref', title)
    for el in body:
        if el.tag == 'h1':
            continue
        if el.tag == 'h2':
            t = ' '.join(el.text_content().split())
            if '参考文献' in t or 'References' in t:
                cur = ('ref', t)
            else:
                cur = ('sec', t)
                sections.append((t, []))
            continue
        if cur is None:
            intro.append(el)
        elif cur[0] == 'sec':
            sections[-1][1].append(el)
        else:
            refs.append(el)
    return intro, sections, refs, z

def render_elements(lang, elements, z, stats):
    """Render a list of EPUB body elements to article HTML.
    Figures consume the following caption paragraph."""
    out = []
    i = 0
    while i < len(elements):
        el = elements[i]
        if el.tag == 'figure':
            img = el.find('.//img')
            src = img.get('src')  # images/img_31_000.jpg
            imgname = src.split('/')[-1]
            # next element should be the caption paragraph
            cap_text = None
            if i + 1 < len(elements) and elements[i+1].tag == 'p':
                t = ' '.join(elements[i+1].text_content().split())
                if is_caption(lang, t):
                    cap_text = t
                    i += 1  # consume caption paragraph
            assert cap_text, 'figure without caption in %s' % lang
            num, cap_main, note, alt = split_caption(lang, cap_text)
            ext = imgname.rsplit('.', 1)[1]
            suffix = '' if lang == 'zh' else '-en'
            fname = 'power-of-desire-fig-i%s%s.%s' % (num, suffix, ext)
            data = z.read('EPUB/images/' + imgname)
            (ASSETS / fname).write_bytes(data)
            out.append('<p class="fig-caption">%s</p>' % html.escape(cap_main))
            out.append('<figure class="article-fig"><img loading="lazy" src="../assets/articles/%s" alt="%s"/></figure>'
                       % (fname, html.escape(alt, quote=True)))
            if note:
                out.append('<p class="fig-note">%s</p>' % html.escape(note))
            stats['figures'] += 1
            stats['captions'].append((num, cap_main[:60]))
        elif el.tag == 'p':
            t = ' '.join(el.text_content().split())
            if is_caption(lang, t):
                raise AssertionError('orphan caption paragraph: %s' % t[:60])
            out.append('<p>%s</p>' % inline_html(el))
            stats['paras'] += 1
        i += 1
    return out

def ending(lang, idx, titles):
    """Fixed ending: pub-note (prev/next/index) + related links + buy buttons."""
    slug = SLUGS[idx - 1]
    others = [(j, SLUGS[j-1], titles[str(j)]) for j in range(1, 6) if j != idx]
    if lang == 'zh':
        prev = ''
        if idx > 1:
            prev = '上一篇：<a href="articles-power-of-desire-%s.html">%s</a>；' % (SLUGS[idx-2], titles[str(idx-1)])
        if idx < 5:
            nxt = '下一篇：<a href="articles-power-of-desire-%s.html">%s</a>；' % (SLUGS[idx], titles[str(idx+1)])
        else:
            nxt = '开篇到此结束，连载待续：第一编 必需篇 生存与温饱。'
        pub = ('<p class="pub-note">本文选自《欲望的力量：人类科技创新简史》（第二版）开篇“欲望与创新”——%s。%s%s'
               '连载总索引见<a href="serial-power-of-desire.html">《欲望的力量》连载总索引</a>。</p>'
               % (titles[str(idx)], prev, nxt))
        rel = ('<p class="pub-note">本编其他连载：%s</p>'
               % ' · '.join('<a href="articles-power-of-desire-%s.html">%s</a>' % (s, t) for _, s, t in others))
        buy = ('<div class="prod-actions"><a class="buy-btn" href="https://payhip.com/b/ioAfP" rel="noopener" target="_blank">'
               '<span>购买电子书 · $12.99</span></a></div>')
    else:
        prev = ''
        if idx > 1:
            prev = 'Previous: <a href="articles-power-of-desire-%s.html">%s</a>. ' % (SLUGS[idx-2], titles[str(idx-1)])
        if idx < 5:
            nxt = 'Next: <a href="articles-power-of-desire-%s.html">%s</a>. ' % (SLUGS[idx], titles[str(idx+1)])
        else:
            nxt = 'This concludes Part I; the serialization continues with Part II, Necessities: Subsistence. '
        pub = ('<p class="pub-note">This article is from Part I, Desire and Innovation, of <em>The Power of Desire: '
               'A Brief History of Scientific &amp; Technological Innovation</em> (second edition) — %s. %s%s'
               'See the <a href="serial-power-of-desire.html">full serialization index</a>.</p>'
               % (titles[str(idx)], prev, nxt))
        rel = ('<p class="pub-note">More from Part I: %s</p>'
               % ' · '.join('<a href="articles-power-of-desire-%s.html">%s</a>' % (s, t) for _, s, t in others))
        buy = ('<div class="prod-actions"><a class="buy-btn" href="https://payhip.com/b/LdW15" rel="noopener" target="_blank">'
               '<span>Buy the eBook · $12.99</span></a><a class="buy-btn" href="https://www.amazon.com/dp/1602670315" '
               'rel="noopener" target="_blank"><span>Buy the Paperback · $29.99</span></a></div>')
    return [pub, rel, buy]

def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    report = {}
    for lang, epub in (('zh', ZH_EPUB), ('en', EN_EPUB)):
        intro, sections, refs, z = parse_epub(epub)
        assert len(sections) == 5, (lang, len(sections))
        titles = KW['titles_%s' % lang]
        decks = DECKS_ZH if lang == 'zh' else DECKS_EN
        byline = '董洁林' if lang == 'zh' else 'Jielin Dong'
        ref_h = '主要参考文献' if lang == 'zh' else 'Selected References'
        for idx, (sec_title, elems) in enumerate(sections, start=1):
            stats = {'paras': 0, 'figures': 0, 'captions': []}
            body = []
            if idx == 1:
                body += render_elements(lang, intro, z, stats)
            body += render_elements(lang, elems, z, stats)
            if idx == 5:
                body.append('<h2>%s</h2>' % ref_h)
                body += render_elements(lang, refs, z, stats)
            lines = ['<div>',
                     '<h3>%s</h3>' % html.escape(sec_title),
                     '<p class="article-deck">%s</p>' % html.escape(decks[idx]),
                     '<p class="byline">%s</p>' % byline]
            lines += body
            lines += ending(lang, idx, titles)
            lines.append('</div>')
            out_path = SRC / ('%s-power-of-desire-%s.html' % (lang, SLUGS[idx-1]))
            out_path.write_text('\n'.join(lines) + '\n')
            report['%s-%d' % (lang, idx)] = {
                'file': str(out_path), 'paras': stats['paras'],
                'figures': stats['figures'], 'title': titles[str(idx)],
            }
            print('%s unit %d: %s | paras=%d figs=%d | %s'
                  % (lang.upper(), idx, out_path.name, stats['paras'], stats['figures'], titles[str(idx)]))
    json.dump(report, open(WORK / 'build_report.json', 'w'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main()
