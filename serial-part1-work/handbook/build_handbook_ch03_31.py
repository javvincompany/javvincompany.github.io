#!/usr/bin/env python3
"""Handbook 3.1 Bandwidth Throughput and Goodput (363 words incl. ch3 intro els[2:4], body els[5:10], chunk07)."""
import re, zipfile, html as htmllib
from pathlib import Path
from lxml import etree

EPUB = '/home/hatch/workspace/user/files/Network_Protocols_Handbook_Fifth_Edition.epub'
WEB = Path('/home/hatch/workspace/website')
SRC = WEB / 'articles-src'
ASSETS = WEB / 'assets' / 'articles'
X = '{http://www.w3.org/1999/xhtml}'

z = zipfile.ZipFile(EPUB)

def clean(t):
    return ' '.join(t.split())

def inline_html(el):
    """Convert an EPUB <p> (text + inline spans) to HTML, escaping text.
    Based on build_serial_part1.inline_html, plus <code> and <br/>."""
    out = []
    def walk(node):
        if node.text:
            out.append(htmllib.escape(node.text))
        for ch in node:
            if ch.tag == X + 'a' and ch.get('href'):
                href = ch.get('href')
                if href.startswith('#'):
                    walk(ch)  # internal EPUB anchor: keep text, drop dead link
                else:
                    out.append('<a href="%s">' % htmllib.escape(href, quote=True))
                    walk(ch)
                    out.append('</a>')
            elif ch.tag in (X + 'i', X + 'em'):
                out.append('<i>'); walk(ch); out.append('</i>')
            elif ch.tag in (X + 'b', X + 'strong'):
                out.append('<b>'); walk(ch); out.append('</b>')
            elif ch.tag in (X + 'sup', X + 'sub'):
                tag = ch.tag.replace(X, '')
                out.append('<%s>' % tag); walk(ch); out.append('</%s>' % tag)
            elif ch.tag == X + 'code':
                out.append('<code>'); walk(ch); out.append('</code>')
            elif ch.tag == X + 'br':
                out.append('<br/>')
            else:
                walk(ch)
            if ch.tail:
                out.append(htmllib.escape(ch.tail))
    walk(el)
    return ''.join(out)

CAP_RE = re.compile(r'^(Figure|Table) (\d+\.\d+) (.+)$')

def render_table(el):
    rows = []
    for tr in el.findall(X + 'tr'):
        cells = []
        for cell in tr:
            tag = 'th' if cell.tag == X + 'th' else 'td'
            ps = cell.findall(X + 'p')
            inner = '<br/>'.join(inline_html(p) for p in ps) if ps else inline_html(cell)
            cells.append('<%s>%s</%s>' % (tag, inner, tag))
        rows.append('<tr>%s</tr>' % ''.join(cells))
    return '<table>\n%s\n</table>' % '\n'.join(rows)

def render_elements(els, stats):
    """Render EPUB body elements to article HTML. Figures consume the
    following caption paragraph; tables are preceded by their caption."""
    out = []
    i = 0
    pending_caption = None
    while i < len(els):
        el = els[i]
        if el.tag == X + 'p' and el.get('class') == 'caption':
            t = clean(''.join(el.itertext()))
            m = CAP_RE.match(t)
            assert m, 'unparsable caption: %r' % t
            if i + 1 < len(els) and els[i + 1].tag == X + 'table':
                pending_caption = t
                i += 1
                continue
            raise AssertionError('caption not attached to figure/table: %r' % t)
        if el.tag == X + 'figure':
            img = el.find('.//' + X + 'img')
            src = img.get('src').split('/')[-1]
            assert i + 1 < len(els) and els[i + 1].tag == X + 'p' \
                and els[i + 1].get('class') == 'caption', 'figure without caption'
            cap = clean(''.join(els[i + 1].itertext()))
            m = CAP_RE.match(cap)
            assert m, 'unparsable figure caption: %r' % cap
            fignum = m.group(2).replace('.', '-')
            asset = ASSETS / ('handbook-fig-%s.png' % fignum)
            if not asset.exists():
                asset.write_bytes(z.read('EPUB/images/' + src))
                print('  asset:', asset.name, asset.stat().st_size, 'bytes')
            out.append('<p class="fig-caption">%s</p>' % htmllib.escape(cap))
            out.append('<figure class="article-fig"><img loading="lazy" src="../assets/articles/%s" alt="%s"/></figure>'
                       % (asset.name, htmllib.escape(m.group(3), quote=True)))
            stats['figures'] += 1
            i += 2
            continue
        if el.tag == X + 'table':
            if pending_caption:
                out.append('<p class="fig-caption">%s</p>' % htmllib.escape(pending_caption))
                pending_caption = None
            out.append(render_table(el))
            stats['tables'] += 1
            i += 1
            continue
        if el.tag == X + 'h3':
            out.append('<h3>%s</h3>' % htmllib.escape(clean(''.join(el.itertext()))))
            i += 1
            continue
        if el.tag == X + 'p':
            out.append('<p>%s</p>' % inline_html(el))
            stats['paras'] += 1
            i += 1
            continue
        raise AssertionError('unhandled element: %s' % el.tag)
    assert pending_caption is None, 'dangling table caption'
    return out

# ---------------------------------------------------------------- 3.1
SLUG = 'handbook-ch03-bandwidth-throughput-and-goodput'
SECTITLE = 'Bandwidth Throughput and Goodput'
TITLE = 'Bandwidth Throughput and Goodput'
KW = 'bandwidth throughput goodput'
DECK = ('A 100 Mbps link does not deliver 100 megabits of useful content per '
        'second: capacity, measured throughput, and goodput are three different '
        'numbers, and the gaps between them explain most surprises.')
GUIDE = ('Bandwidth throughput goodput: link capacity vs measured rate vs useful '
         'data delivered, and why the gaps matter — Network Protocols Handbook, '
         'Chapter 3.')
KWSTR = ('bandwidth throughput goodput, Network Protocols Handbook, Jielin Dong, '
         'bandwidth, throughput, goodput, serialization delay, fifth edition')
BUY = ('<div class="prod-actions"><a class="buy-btn" href="https://payhip.com/b/rG6sm" '
       'rel="noopener" target="_blank"><span>Buy the eBook · $24.95</span></a>'
       '<a class="buy-btn" href="https://www.amazon.com/dp/1602670323" '
       'rel="noopener" target="_blank"><span>Buy the Paperback · $49.99</span></a></div>')

doc = etree.fromstring(z.read('EPUB/text/chunk07.xhtml'))
els = list(doc.find(X + 'body'))
assert len(els) == 74, len(els)
assert clean(''.join(els[1].itertext())) == 'Performance Reliability and Scale', els[1]
assert clean(''.join(els[4].itertext())) == '3.1 ' + SECTITLE, els[4]
assert clean(''.join(els[10].itertext())).startswith('3.2 '), els[10]
intro_els = els[2:4]
sec_els = els[5:10]
assert all(el.tag == X + 'p' for el in intro_els + sec_els), 'unexpected element found'

stats = {'paras': 0, 'figures': 0, 'tables': 0}
body = render_elements(intro_els + sec_els, stats)
pub = ('<p class="pub-note">This article is from Chapter 3, Performance Reliability and Scale, '
       'of <em>Network Protocols Handbook</em> (fifth edition) — %s. '
       'Previous: <a href="articles-handbook-ch02-standards-organizations-rfcs-and-protocol-evolution.html">'
       'Standards Organizations RFCs and Protocol Evolution</a>. '
       'Next: Latency Jitter and Tail Latency (to follow).</p>' % TITLE)
lines = ['<div>',
         '<h3>%s</h3>' % htmllib.escape(SECTITLE),
         '<p class="article-deck">%s</p>' % htmllib.escape(DECK),
         '<p class="byline">Jielin Dong</p>'] + body + [pub, BUY, '</div>']
fname = SRC / ('en-%s.html' % SLUG)
fname.write_text('\n'.join(lines) + '\n', encoding='utf-8')
nwords = sum(len(clean(''.join(el.itertext())).split()) for el in intro_els + sec_els)
assert nwords == 363, 'word count mismatch: %d (registry says 363)' % nwords
print('handbook 3.1: %s | paras=%d words=%d' % (fname.name, stats['paras'], nwords))
print('title len:', len(TITLE), '| guide len:', len(GUIDE),
      '| guide contains kw:', KW.lower() in GUIDE.lower())
print('TITLE:', TITLE)
print('GUIDE:', GUIDE)
print('KWSTR:', KWSTR)
