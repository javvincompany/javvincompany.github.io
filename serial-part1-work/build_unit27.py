#!/usr/bin/env python3
"""Unit 27 build: see tail metadata. Chapter 4 section, els[24] heading, body 25:40, figs 4-2/4-3 (zh/en images byte-identical)."""
import re, zipfile, html as htmllib
from pathlib import Path
from lxml import html as lh

ZH_EPUB = '/home/hatch/workspace/goals/book-kdp-paperback-listing/files/ebook-zh-kdp.epub'
EN_EPUB = '/home/hatch/workspace/kdp-package-20261028/kindle/ebook-en-kdp.epub'
WEB = Path('/home/hatch/workspace/website')
SRC = WEB / 'articles-src'
ASSETS = WEB / 'assets' / 'articles'
X = '{http://www.w3.org/1999/xhtml}'

def clean(t):
    return ' '.join(t.split())

def inline_html(el):
    out = []
    def walk(node):
        if node.text:
            out.append(htmllib.escape(node.text))
        for ch in node:
            tag = ch.tag.replace(X, '')
            if tag in ('i', 'em', 'b', 'strong', 'sup', 'sub'):
                out.append('<%s>' % tag); walk(ch); out.append('</%s>' % tag)
            elif tag == 'a' and ch.get('href'):
                href = ch.get('href')
                if href.startswith('#'):
                    walk(ch)
                else:
                    out.append('<a href="%s">' % htmllib.escape(href, quote=True))
                    walk(ch); out.append('</a>')
            elif tag == 'br':
                out.append('<br/>')
            else:
                walk(ch)
            if ch.tail:
                out.append(htmllib.escape(ch.tail))
    walk(el)
    return ''.join(out)

def split_zh_caption(t):
    """Split a ZH caption: photo-credit parenthetical -> fig-note."""
    m = re.match(r'^(.*)（(作者[^）]*)）。$', t)
    assert m, 'unparsable ZH caption: %r' % t
    return m.group(1) + '。', m.group(2) + '。'

def split_en_caption(t):
    """Split an EN caption: trailing photo-credit sentence -> fig-note."""
    m = re.match(r'^(.*) (Photograph by the author[^.]*\.)$', t)
    assert m, 'unparsable EN caption: %r' % t
    return m.group(1), m.group(2)

FIG_CAP_RE_ZH = re.compile(r'^图4-(\d+)：(.+)$')
FIG_CAP_RE_EN = re.compile(r'^Figure 4-(\d+)\. (.+)$')

def render_section(els, lang):
    """Render body elements (body + 1 figure) to article HTML."""
    out = []
    stats = {'paras': 0, 'figs': 0, 'chars': 0, 'words': 0}
    i = 0
    while i < len(els):
        el = els[i]
        if el.tag == 'figure':
            img = el.find('.//img')
            src = img.get('src').split('/')[-1]
            assert i + 1 < len(els) and els[i + 1].tag == 'p', 'figure without caption'
            cap_raw = clean(''.join(els[i + 1].itertext()))
            if lang == 'zh':
                cap, note = split_zh_caption(cap_raw)
                m = FIG_CAP_RE_ZH.match(cap)
                assert m, 'unparsable ZH caption: %r' % cap
                fignum, alt = m.group(1), m.group(2)
            else:
                cap, note = split_en_caption(cap_raw)
                m = FIG_CAP_RE_EN.match(cap)
                assert m, 'unparsable EN caption: %r' % cap
                fignum, alt = m.group(1), m.group(2)
            asset = ASSETS / ('power-of-desire-fig-4-%s.jpg' % fignum)
            z = zipfile.ZipFile(ZH_EPUB if lang == 'zh' else EN_EPUB)
            data = z.read('EPUB/images/' + src)
            if not asset.exists():
                asset.write_bytes(data)
                print('  asset:', asset.name, asset.stat().st_size, 'bytes')
            else:
                assert asset.read_bytes() == data, 'asset mismatch for %s' % asset.name
            out.append('<p class="fig-caption">%s</p>' % htmllib.escape(cap))
            out.append('<figure class="article-fig"><img loading="lazy" src="../assets/articles/%s" alt="%s"/></figure>'
                       % (asset.name, htmllib.escape(alt, quote=True)))
            out.append('<p class="fig-note">%s</p>' % htmllib.escape(note))
            stats['figs'] += 1
            i += 2
            continue
        if el.tag == 'p':
            out.append('<p>%s</p>' % inline_html(el))
            t = clean(''.join(el.itertext()))
            stats['chars'] += len(t.replace(' ', ''))
            stats['words'] += len(t.split())
            stats['paras'] += 1
            i += 1
            continue
        raise AssertionError('unhandled element: %s' % el.tag)
    return out, stats

# ---------------------------------------------------------------- unit 27
SLUG = 'industrial-espionage-and-the-rise-of-british-textiles'
SECTITLE_ZH = '商业间谍撬动现代英国纺织工业'
SECTITLE_EN = 'Industrial Espionage and the Rise of British Textiles'
TITLE_ZH = '商业间谍：商业间谍撬动现代英国纺织工业'
TITLE_EN = 'Industrial Espionage: Industrial Espionage and the Rise of British Textiles'
KW_ZH = '商业间谍'
KW_EN = 'industrial espionage'
DECK_ZH = ('约翰·洛姆潜入意大利丝厂偷师，带回了丝线加工机械的秘密；此后飞梭、珍妮机、'
           '水力纺纱机与雅卡尔提花装置接连登场，英国纺织工业就此起飞。')
DECK_EN = ('John Lombe slipped into an Italian silk mill and carried its machinery '
           'secrets back to Derby; the flying shuttle, spinning jenny, water frame, '
           'and Jacquard loom followed as British textiles took off.')
GUIDE_ZH = ('商业间谍：约翰·洛姆潜入意大利偷师丝线加工机械，飞梭、珍妮机与雅卡尔提花'
            '装置接连登场——《欲望的力量》第四章。')
GUIDE_EN = ('Industrial espionage: John Lombe stole silk-machinery secrets in Italy; '
            'the flying shuttle and Jacquard loom followed — The Power of Desire, Ch. 4.')
KWSTR_ZH = ('商业间谍, 欲望的力量, 董洁林, 约翰·洛姆, 英国纺织工业, 飞梭, 珍妮机, 雅卡尔提花机, 科技创新简史')
KWSTR_EN = ('industrial espionage, The Power of Desire, Jielin Dong, John Lombe, '
            'British textiles, flying shuttle, spinning jenny, Jacquard loom, '
            'history of innovation')
BUY_ZH = ('<div class="prod-actions"><a class="buy-btn" href="https://payhip.com/b/ioAfP" '
          'rel="noopener" target="_blank"><span>购买电子书 · $12.99</span></a></div>')
BUY_EN = ('<div class="prod-actions"><a class="buy-btn" href="https://payhip.com/b/LdW15" '
          'rel="noopener" target="_blank"><span>Buy the eBook · $12.99</span></a>'
          '<a class="buy-btn" href="https://www.amazon.com/dp/1602670315" '
          'rel="noopener" target="_blank"><span>Buy the Paperback · $29.99</span></a></div>')
PUB_ZH = ('<p class="pub-note">本文选自《欲望的力量：人类科技创新简史》（第二版）第 4 章——商业间谍撬动现代英国纺织工业。'
          '上一篇：<a href="articles-power-of-desire-silk-technology-travels-west.html">“丝绸技术东学西渐”</a>；'
          '下一篇：螳螂捕蝉，黄雀在后（待续）。连载总索引见'
          '<a href="serial-power-of-desire.html">《欲望的力量》连载总索引</a>。</p>')
PUB_EN = ('<p class="pub-note">This article is from Chapter 4, Conspiracies and Legends on the Silk Road, of '
          '<em>The Power of Desire: A Brief History of Scientific &amp; Technological Innovation</em> '
          '(second edition) — Industrial Espionage and the Rise of British Textiles. Previous: '
          '<a href="articles-power-of-desire-silk-technology-travels-west.html">Silk Technology Travels West</a>. '
          'Next: The Mantis and the Oriole (to follow). See the '
          '<a href="serial-power-of-desire.html">full serialization index</a>.</p>')

for epub_path, lang, title, sectitle, deck, pub, buy in (
        (ZH_EPUB, 'zh', TITLE_ZH, SECTITLE_ZH, DECK_ZH, PUB_ZH, BUY_ZH),
        (EN_EPUB, 'en', TITLE_EN, SECTITLE_EN, DECK_EN, PUB_EN, BUY_EN)):
    z = zipfile.ZipFile(epub_path)
    doc = lh.fromstring(z.read('EPUB/unit08.xhtml'))
    els = list(doc.find('.//body'))
    assert len(els) == 98, len(els)
    assert clean(''.join(els[24].itertext())) == sectitle, els[24]
    assert els[24].tag == ('h4' if lang == 'zh' else 'h2'), els[24].tag
    assert clean(''.join(els[40].itertext())) == ('螳螂捕蝉，黄雀在后' if lang == 'zh'
                                                  else 'The Mantis and the Oriole'), els[40]
    body, stats = render_section(els[25:40], lang)
    nchars_all = sum(len(clean(''.join(el.itertext())).replace(' ', ''))
                     for el in els[25:40] if el.tag == 'p')
    if lang == 'zh':
        assert nchars_all < 2500, 'over split line: %d' % nchars_all
    byline = '董洁林' if lang == 'zh' else 'Jielin Dong'
    lines = ['<div>',
             '<h3>%s</h3>' % htmllib.escape(sectitle),
             '<p class="article-deck">%s</p>' % htmllib.escape(deck),
             '<p class="byline">%s</p>' % byline] + body + [pub, buy, '</div>']
    fname = SRC / ('%s-power-of-desire-%s.html' % (lang, SLUG))
    fname.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('unit 27 %s: %s | paras=%d figs=%d chars(body p)=%d chars(all p)=%d words=%d'
          % (lang, fname.name, stats['paras'], stats['figs'],
             stats['chars'], nchars_all, stats['words']))
    print('  title len:', len(title), '| guide len:', len(GUIDE_ZH if lang == 'zh' else GUIDE_EN),
          '| guide contains kw:', (KW_ZH if lang == 'zh' else KW_EN).lower() in
          (GUIDE_ZH if lang == 'zh' else GUIDE_EN).lower())
    print('  TITLE:', title)
    print('  GUIDE:', GUIDE_ZH if lang == 'zh' else GUIDE_EN)
    print('  KWSTR:', KWSTR_ZH if lang == 'zh' else KWSTR_EN)
