#!/usr/bin/env python3
"""Unit 30: Part III introduction, EPUB unit09, 10 paras + figs III-1/III-2."""
import re, zipfile, html as htmllib
from pathlib import Path
from lxml import html as lh

ZH_EPUB = '/home/hatch/workspace/goals/book-kdp-paperback-listing/files/ebook-zh-kdp.epub'
EN_EPUB = '/home/hatch/workspace/kdp-package-20261028/kindle/ebook-en-kdp.epub'
WEB = Path('/home/hatch/workspace/website')
SRC = WEB / 'articles-src'
ASSETS = WEB / 'assets' / 'articles'
X = '{http://www.w3.org/1999/xhtml}'

def clean(t): return ' '.join(t.split())

def inline_html(el):
    out = []
    def walk(node):
        if node.text: out.append(htmllib.escape(node.text))
        for ch in node:
            tag = ch.tag.replace(X, '')
            if tag in ('i','em','b','strong','sup','sub'):
                out.append('<%s>' % tag); walk(ch); out.append('</%s>' % tag)
            elif tag == 'a' and ch.get('href'):
                href = ch.get('href')
                if href.startswith('#'): walk(ch)
                else:
                    out.append('<a href="%s">' % htmllib.escape(href, quote=True)); walk(ch); out.append('</a>')
            elif tag == 'br': out.append('<br/>')
            else: walk(ch)
            if ch.tail: out.append(htmllib.escape(ch.tail))
    walk(el); return ''.join(out)

SLUG = 'part-3-introduction'
TITLE_ZH = '安全与健康创新：刚需篇导言'
TITLE_EN = 'Security and Health Innovation: Introduction'
KW_ZH = '安全与健康创新'; KW_EN = 'security and health innovation'
DECK_ZH = '人人都希望健康长寿、平安多福，疾病、战乱与事故却长期威胁寿命。医疗、建筑与军事技术怎样为脆弱的身体寻找保护？'
DECK_EN = ('Everyone hopes for a long and healthy life, yet disease, war, and accidents '
           'have long threatened it. How did medicine, architecture, and military '
           'technology seek protection for vulnerable bodies?')
GUIDE_ZH = ('安全与健康创新：人人都希望健康长寿、平安多福，疾病、战乱与事故却长期威胁寿命。'
            '从各地传统医学、石砌建筑与冷兵器构成的传统体系，到18世纪以后现代医学、建筑工程与武器技术相继突破，'
            '安全健康类重大科技成就经历两波较快增长，中国曾长期领先，欧洲与美国随后赶上——《欲望的力量》第三编导言。')
GUIDE_EN = ('Security and health innovation: medicine, architecture, and military '
            'technology in two great waves — The Power of Desire, Part III.')
KWSTR_ZH = '安全与健康创新, 欲望的力量, 董洁林, 科技创新史, 安全与健康, 传统医学, 现代医学, 建筑, 军事技术'
KWSTR_EN = ('security and health innovation, The Power of Desire, Jielin Dong, '
            'history of innovation, security and health, traditional medicine, '
            'modern medicine, architecture, military technology')
BUY_ZH = ('<div class="prod-actions"><a class="buy-btn" href="https://payhip.com/b/ioAfP" '
          'rel="noopener" target="_blank"><span>购买电子书 · $12.99</span></a></div>')
BUY_EN = ('<div class="prod-actions"><a class="buy-btn" href="https://payhip.com/b/LdW15" '
          'rel="noopener" target="_blank"><span>Buy the eBook · $12.99</span></a>'
          '<a class="buy-btn" href="https://www.amazon.com/dp/1602670315" '
          'rel="noopener" target="_blank"><span>Buy the Paperback · $29.99</span></a></div>')
PUB_ZH = ('<p class="pub-note">本文选自《欲望的力量：人类科技创新简史》（第二版）第三编“刚需篇 安全与健康”导言——'
          '安全与健康创新：刚需篇导言。上一篇：<a href="articles-power-of-desire-textiles-in-the-homeland-of-silk.html">'
          '丝绸故乡的纺织业</a>；下一篇：远古经验医学和巫医（待续）。连载总索引见'
          '<a href="serial-power-of-desire.html">《欲望的力量》连载总索引</a>。</p>')
PUB_EN = ('<p class="pub-note">This article is the introduction to Part III, Essential Needs: Security and Health, of '
          '<em>The Power of Desire: A Brief History of Scientific &amp; Technological Innovation</em> '
          '(second edition) — Security and Health Innovation: Introduction. Previous: '
          '<a href="articles-power-of-desire-textiles-in-the-homeland-of-silk.html">Textiles in the Homeland of Silk</a>. '
          'Next: Early Practical Healing and Ritual Medicine (to follow). See the '
          '<a href="serial-power-of-desire.html">full serialization index</a>.</p>')

for epub_path, lang, title, sectitle, deck, pub, buy in (
        (ZH_EPUB,'zh',TITLE_ZH,'刚需篇导言',DECK_ZH,PUB_ZH,BUY_ZH),
        (EN_EPUB,'en',TITLE_EN,'Introduction',DECK_EN,PUB_EN,BUY_EN)):
    z = zipfile.ZipFile(epub_path)
    doc = lh.fromstring(z.read('EPUB/unit09.xhtml'))
    els = list(doc.find('.//body'))
    assert len(els) == 15, len(els)
    out = []; paras = figs = chars = words = 0; i = 1
    while i < len(els):
        el = els[i]
        if el.tag == 'figure':
            src = el.find('.//img').get('src').split('/')[-1]
            cap_raw = clean(''.join(els[i+1].itertext()))
            if lang == 'zh':
                m = re.match(r'^图III-(\d+)\s+(.*?)（(.+)）$', cap_raw); assert m, cap_raw
                num, main, note = m.group(1), m.group(2), m.group(3)
                cap = '图III-%s　%s' % (num, main); alt = main
            else:
                m = re.match(r'^Figure III-(\d+)\.\s+(.*?)\s+Source: (.+)$', cap_raw); assert m, cap_raw
                num, main, note = m.group(1), m.group(2), 'Source: ' + m.group(3)
                cap = 'Figure III-%s. %s' % (num, main); alt = main
            ext = src.rsplit('.',1)[1]
            fname = 'power-of-desire-fig-iii%s%s.%s' % (num, '' if lang=='zh' else '-en', ext)
            data = z.read('EPUB/images/' + src)
            asset = ASSETS / fname
            if asset.exists(): assert asset.read_bytes() == data
            else: asset.write_bytes(data); print('  asset:', fname, len(data))
            out.append('<p class="fig-caption">%s</p>' % htmllib.escape(cap))
            out.append('<figure class="article-fig"><img loading="lazy" src="../assets/articles/%s" alt="%s"/></figure>'
                       % (fname, htmllib.escape(alt, quote=True)))
            out.append('<p class="fig-note">%s</p>' % htmllib.escape(note))
            figs += 1; i += 2; continue
        assert el.tag == 'p', el.tag
        out.append('<p>%s</p>' % inline_html(el))
        t = clean(''.join(el.itertext())); chars += len(t.replace(' ','')); words += len(t.split()); paras += 1; i += 1
    assert paras == 10 and figs == 2, (paras, figs)
    if lang == 'zh': assert chars < 2500, chars
    byline = '董洁林' if lang=='zh' else 'Jielin Dong'
    lines = ['<div>','<h3>%s</h3>' % htmllib.escape(sectitle),
             '<p class="article-deck">%s</p>' % htmllib.escape(deck),
             '<p class="byline">%s</p>' % byline] + out + [pub, buy, '</div>']
    f = SRC / ('%s-power-of-desire-%s.html' % (lang, SLUG))
    f.write_text('\n'.join(lines)+'\n', encoding='utf-8')
    print('unit30 %s %s paras=%d figs=%d chars=%d words=%d guide_len=%d' % (lang,f.name,paras,figs,chars,words,len(GUIDE_ZH if lang=='zh' else GUIDE_EN)))
    print(' TITLE:', title); print(' GUIDE:', GUIDE_ZH if lang=='zh' else GUIDE_EN)
    print(' KWSTR:', KWSTR_ZH if lang=='zh' else KWSTR_EN)
