#!/usr/bin/env python3
"""Unit 31: Chapter 5 first section, heading els[10], body 11:27, no figs."""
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

# ---------------------------------------------------------------- unit 31
SLUG = 'early-practical-healing-and-ritual-medicine'
SECTITLE_ZH = '远古经验医学和巫医'
SECTITLE_EN = 'Early Practical Healing and Ritual Medicine'
TITLE_ZH = '巫医：远古经验医学和巫医'
TITLE_EN = 'Ritual Medicine: Early Practical Healing and Ritual Medicine'
KW_ZH = '巫医'
KW_EN = 'ritual medicine'
DECK_ZH = ('从驱灵仪式与经验药物，到两河流域的阿什普、阿苏和《汉谟拉比法典》，'
           '再到古埃及纸莎草医书——远古医者怎样在巫术与经验之间治病。')
DECK_EN = ('From spirit-expelling rituals and practical remedies to Mesopotamian '
           'healers, the Code of Hammurabi, and Egyptian medical papyri: how '
           'early healers worked between ritual and experience.')
GUIDE_ZH = ('巫医：从驱灵仪式、经验药物与安慰效应，到两河流域医者、《汉谟拉比法典》'
            '与古埃及纸莎草医书——《欲望的力量》第五章。')
GUIDE_EN = ('Ritual medicine: spirit healing, practical remedies, Mesopotamian '
            'physicians, Hammurabi, and Egyptian papyri — The Power of Desire, Ch. 5.')
KWSTR_ZH = ('巫医, 欲望的力量, 董洁林, 经验医学, 两河流域医学, 汉谟拉比法典, '
            '古埃及医学, 纸莎草医书, 科技创新简史')
KWSTR_EN = ('ritual medicine, The Power of Desire, Jielin Dong, early medicine, '
            'Mesopotamian medicine, Code of Hammurabi, Egyptian medicine, '
            'medical papyri, history of innovation')
BUY_ZH = ('<div class="prod-actions"><a class="buy-btn" href="https://payhip.com/b/ioAfP" '
          'rel="noopener" target="_blank"><span>购买电子书 · $12.99</span></a></div>')
BUY_EN = ('<div class="prod-actions"><a class="buy-btn" href="https://payhip.com/b/LdW15" '
          'rel="noopener" target="_blank"><span>Buy the eBook · $12.99</span></a>'
          '<a class="buy-btn" href="https://www.amazon.com/dp/1602670315" '
          'rel="noopener" target="_blank"><span>Buy the Paperback · $29.99</span></a></div>')
PUB_ZH = ('<p class="pub-note">本文选自《欲望的力量：人类科技创新简史》（第二版）第 5 章——远古经验医学和巫医。'
          '上一篇：<a href="articles-power-of-desire-part-3-introduction.html">安全与健康创新：刚需篇导言</a>；'
          '下一篇：地中海地区的医疗突破（待续）。连载总索引见'
          '<a href="serial-power-of-desire.html">《欲望的力量》连载总索引</a>。</p>')
PUB_EN = ('<p class="pub-note">This article is from Chapter 5, The Rise of Traditional Medicine, of '
          '<em>The Power of Desire: A Brief History of Scientific &amp; Technological Innovation</em> '
          '(second edition) — Early Practical Healing and Ritual Medicine. Previous: '
          '<a href="articles-power-of-desire-part-3-introduction.html">Security and Health Innovation: Introduction</a>. '
          'Next: Medical Advances in the Mediterranean (to follow). See the '
          '<a href="serial-power-of-desire.html">full serialization index</a>.</p>')

for epub_path, lang, title, sectitle, deck, pub, buy in (
        (ZH_EPUB, 'zh', TITLE_ZH, SECTITLE_ZH, DECK_ZH, PUB_ZH, BUY_ZH),
        (EN_EPUB, 'en', TITLE_EN, SECTITLE_EN, DECK_EN, PUB_EN, BUY_EN)):
    z = zipfile.ZipFile(epub_path)
    doc = lh.fromstring(z.read('EPUB/unit10.xhtml'))
    els = list(doc.find('.//body'))
    assert len(els) == 100, len(els)
    assert clean(''.join(els[10].itertext())) == sectitle, els[10]
    assert clean(''.join(els[27].itertext())) == ('地中海地区的医疗突破' if lang == 'zh' else 'Medical Advances in the Mediterranean'), els[27]
    body, stats = render_section(els[11:27], lang)
    nchars_all = sum(len(clean(''.join(el.itertext())).replace(' ', ''))
                     for el in els[11:27] if el.tag == 'p')
    if lang == 'zh':
        assert nchars_all < 2500, 'over split line: %d' % nchars_all
    byline = '董洁林' if lang == 'zh' else 'Jielin Dong'
    lines = ['<div>',
             '<h3>%s</h3>' % htmllib.escape(sectitle),
             '<p class="article-deck">%s</p>' % htmllib.escape(deck),
             '<p class="byline">%s</p>' % byline] + body + [pub, buy, '</div>']
    fname = SRC / ('%s-power-of-desire-%s.html' % (lang, SLUG))
    fname.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('unit 31 %s: %s | paras=%d figs=%d chars(body p)=%d chars(all p)=%d words=%d'
          % (lang, fname.name, stats['paras'], stats['figs'],
             stats['chars'], nchars_all, stats['words']))
    print('  title len:', len(title), '| guide len:', len(GUIDE_ZH if lang == 'zh' else GUIDE_EN),
          '| guide contains kw:', (KW_ZH if lang == 'zh' else KW_EN).lower() in
          (GUIDE_ZH if lang == 'zh' else GUIDE_EN).lower())
    print('  TITLE:', title)
    print('  GUIDE:', GUIDE_ZH if lang == 'zh' else GUIDE_EN)
    print('  KWSTR:', KWSTR_ZH if lang == 'zh' else KWSTR_EN)
