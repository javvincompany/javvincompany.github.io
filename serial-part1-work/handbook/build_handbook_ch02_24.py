#!/usr/bin/env python3
"""Network Protocols Handbook serialization: Chapter 2, section 2.4,
'Frames Packets Segments Datagrams and Streams' (282 words, EN only).

Sources: handbook EPUB, text/chunk06.xhtml. Heading at element 27
(h2 '2.4 Frames Packets Segments Datagrams and Streams'); body
paragraphs 28-32; next heading at 33 (2.5). No figures, no tables.

Word count: registry says 282. Paragraphs only = 282 (verified
2026-12-10 before writing).

Metadata (following the 2.3 pattern; title <= 60 chars, guide <= 160
chars and contains the keyword; keyword checked 2026-12-10:
'frames packets segments datagrams' appears nowhere as a main
keyword in the handbook serial):
  slug:  handbook-ch02-frames-packets-segments-datagrams-and-streams
  title: Frames Packets Segments Datagrams and Streams (45 chars)
  kw:    frames packets segments datagrams
  deck:  A frame is a link-layer unit, an IP packet a network-layer
         unit, a TCP segment carries control information — and a TCP
         byte stream is not the same as the writes that fed it.
  guide: Frames packets segments datagrams: a frame rides the link, a
         packet the network, a segment carries TCP control — Network
         Protocols Handbook, Chapter 2.
  kwstr: frames packets segments datagrams, Network Protocols
         Handbook, Jielin Dong, Ethernet frame, IP packet, TCP
         segment, UDP datagram, fifth edition

This script writes ONLY the draft article fragment
articles-src/en-handbook-ch02-frames-packets-segments-datagrams-and-streams.html.
It does NOT update handbook-units.json or build_pages.py, does NOT
build/deploy the site, and does NOT submit to Search Console. The
article page itself is built by build_pages.py from a temporarily
added ARTICLES entry (the Chapter 1 / 2.1 precedent: entries are
removed again after the build so handbook units never appear in the
Articles list).

Helpers (clean / inline_html / render_elements / render_table) are
copied verbatim from build_handbook_ch02_21.py; that script is NOT
imported because importing it would re-run its 2.1 fragment build.
"""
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

# ---------------------------------------------------------------- 2.4
SLUG = 'handbook-ch02-frames-packets-segments-datagrams-and-streams'
SECTITLE = 'Frames Packets Segments Datagrams and Streams'
TITLE = 'Frames Packets Segments Datagrams and Streams'
KW = 'frames packets segments datagrams'
DECK = ('A frame is a link-layer unit, an IP packet a network-layer unit, a TCP '
        'segment carries control information — and a TCP byte stream is not the '
        'same as the writes that fed it.')
GUIDE = ('Frames packets segments datagrams: a frame rides the link, a packet the '
         'network, a segment carries TCP control — Network Protocols Handbook, '
         'Chapter 2.')
KWSTR = ('frames packets segments datagrams, Network Protocols Handbook, Jielin '
         'Dong, Ethernet frame, IP packet, TCP segment, UDP datagram, fifth edition')
BUY = ('<div class="prod-actions"><a class="buy-btn" href="https://payhip.com/b/rG6sm" '
       'rel="noopener" target="_blank"><span>Buy the eBook · $24.95</span></a>'
       '<a class="buy-btn" href="https://www.amazon.com/dp/1602670323" '
       'rel="noopener" target="_blank"><span>Buy the Paperback · $49.99</span></a></div>')

doc = etree.fromstring(z.read('EPUB/text/chunk06.xhtml'))
els = list(doc.find(X + 'body'))
assert clean(''.join(els[27].itertext())) == '2.4 ' + SECTITLE, els[27]
assert clean(''.join(els[33].itertext())).startswith('2.5 '), els[33]
sec_els = els[28:33]
assert all(el.tag == X + 'p' for el in sec_els), 'unexpected element found'

stats = {'paras': 0, 'figures': 0, 'tables': 0}
body = render_elements(sec_els, stats)
pub = ('<p class="pub-note">This article is from Chapter 2, Layers Packets and Protocols, '
       'of <em>Network Protocols Handbook</em> (fifth edition) — %s. '
       'Previous: <a href="articles-handbook-ch02-encapsulation-and-protocol-relationships.html">'
       'Encapsulation and Protocol Relationships</a>. '
       'Next: Addresses Names Ports and Endpoints (to follow).</p>' % TITLE)
lines = ['<div>',
         '<h3>%s</h3>' % htmllib.escape(SECTITLE),
         '<p class="article-deck">%s</p>' % htmllib.escape(DECK),
         '<p class="byline">Jielin Dong</p>'] + body + [pub, BUY, '</div>']
fname = SRC / ('en-%s.html' % SLUG)
fname.write_text('\n'.join(lines) + '\n', encoding='utf-8')
nwords_paras = sum(len(clean(''.join(el.itertext())).split())
                   for el in sec_els if el.tag == X + 'p' and el.get('class') != 'caption')
nwords_caption = sum(len(clean(''.join(el.itertext())).split())
                     for el in sec_els if el.get('class') == 'caption')
nwords = nwords_paras + nwords_caption
assert nwords == 282, 'word count mismatch: %d (registry says 282)' % nwords
print('handbook 2.4: %s | paras=%d figs=%d tables=%d words(paras)=%d words(+caption)=%d'
      % (fname.name, stats['paras'], stats['figures'], stats['tables'],
         nwords_paras, nwords))
print('title len:', len(TITLE), '| guide len:', len(GUIDE),
      '| guide contains kw:', KW.lower() in GUIDE.lower())
print('TITLE:', TITLE)
print('GUIDE:', GUIDE)
print('KWSTR:', KWSTR)
