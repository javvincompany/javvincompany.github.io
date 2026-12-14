#!/usr/bin/env python3
"""Network Protocols Handbook serialization: unit plan + Chapter 1 drafts.

Sources: handbook EPUB (same text as the KDP interior). The preface is
already published (en/articles-handbook-preface.html); 29 chapters remain.

Cut rule (her 2026-11-23 decision): English only, section boundaries,
~800 words per unit; a section much longer than ~1600 words splits at a
natural paragraph break. Verified 2026-11-28: the longest section in the
whole book is 941 words, so NO section needs splitting. Chapter intro text
follows the Power of Desire precedent and rides with the chapter's first
section unit.

This script writes:
  - website/handbook-units.json (the registry; all published=false)
  - articles-src/en-handbook-ch01-*.html (6 Chapter 1 fragments)
  - assets/articles/handbook-fig-1-1.png, handbook-fig-1-2.png
It does NOT touch serial-units.json, sitemap.xml, or build_pages.py
(the ARTICLES registry edit for Chapter 1 is a separate, reviewed step),
and it does NOT deploy or submit anything.
"""
import json, re, zipfile, html as htmllib
from pathlib import Path
from lxml import etree

EPUB = '/home/hatch/workspace/user/files/Network_Protocols_Handbook_Fifth_Edition.epub'
WEB = Path('/home/hatch/workspace/website')
WORK = WEB / 'serial-part1-work' / 'handbook'
SRC = WEB / 'articles-src'
ASSETS = WEB / 'assets' / 'articles'
X = '{http://www.w3.org/1999/xhtml}'
NS = {'x': 'http://www.w3.org/1999/xhtml'}

# ---------------------------------------------------------------- EPUB parse
z = zipfile.ZipFile(EPUB)
nav = etree.fromstring(z.read('EPUB/nav.xhtml'))

def clean(t):
    return ' '.join(t.split())

chunks = {}
for name in z.namelist():
    if name.startswith('EPUB/text/chunk') and name.endswith('.xhtml'):
        doc = etree.fromstring(z.read(name))
        body = doc.find(X + 'body')
        chunks[name.split('/')[-1]] = list(body) if body is not None else []

def elements_from(href):
    """Body elements from the heading at href up to (not incl.) the next h1/h2."""
    fname, _, anchor = href.partition('#')
    els = chunks[fname.split('/')[-1]]
    start = next(i for i, el in enumerate(els) if el.get('id') == anchor)
    out = []
    for el in els[start + 1:]:
        if el.tag in (X + 'h1', X + 'h2'):
            break
        out.append(el)
    return out

def words_of(els):
    return sum(len(clean(''.join(el.itertext())).split()) for el in els
               if el.tag not in (X + 'figure', X + 'table'))

def slugify(text):
    s = re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')
    return re.sub(r'-+', '-', s)

# ---------------------------------------------------------------- nav walk
# structure: list of parts; each part: (part_no, part_title, part_href, chapters)
# each chapter: (ch_no, ch_title, ch_href, sections [(sec_label, sec_href)])
parts = []
for ol in nav.iter(X + 'ol'):
    if ol.getparent().tag != X + 'nav':
        continue
    for li in ol.findall('x:li', NS):
        a = li.find('x:a', NS)
        ptxt, phref = clean(''.join(a.itertext())), a.get('href')
        if not ptxt.startswith('Part '):
            continue  # title page, copyright, preface, appendices, index
        sub = li.find('x:ol', NS)
        chapters = []
        if sub is not None:
            for cli in sub.findall('x:li', NS):
                ca = cli.find('x:a', NS)
                ctxt, chref = clean(''.join(ca.itertext())), ca.get('href')
                csub = cli.find('x:ol', NS)
                secs = []
                if csub is not None:
                    for sli in csub.findall('x:li', NS):
                        sa = sli.find('x:a', NS)
                        secs.append((clean(''.join(sa.itertext())), sa.get('href')))
                chapters.append((ctxt, chref, secs))
        parts.append((ptxt, phref, chapters))

ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII']
registry = []
for pi, (ptxt, phref, chapters) in enumerate(parts, start=1):
    pnum = ROMAN[pi - 1]
    ptitle = ptxt[len('Part %s ' % pnum):]
    # part intro: body elements after the part h1
    pintro = elements_from(phref)
    registry.append({
        'part': 'part%d' % pi, 'part_en': '%s %s' % (pnum, ptitle),
        'chapter': '', 'chapter_en': '',
        'slug': 'handbook-part-%d-%s' % (pi, slugify(ptitle)),
        'en': 'Part %s: %s' % (pnum, ptitle),
        'published': False, 'href': None,
        'kind': 'part-intro', 'words': words_of(pintro)})
    for ctxt, chref, secs in chapters:
        m = re.match(r'Chapter (\d+) (.+)', ctxt)
        chno, chtitle = int(m.group(1)), m.group(2)
        chintro = elements_from(chref)
        chintro_words = words_of(chintro)
        for si, (stxt, shref) in enumerate(secs):
            sm = re.match(r'(\d+\.\d+) (.+)', stxt)
            if sm:
                sectitle = sm.group(2)
                kind = 'section'
            elif stxt == 'Questions for Review and Practice':
                sectitle, kind = stxt, 'questions'
            elif stxt == 'References and Further Reading':
                sectitle, kind = stxt, 'references'
            else:
                raise AssertionError('unexpected section label: %s' % stxt)
            els = elements_from(shref)
            w = words_of(els) + (chintro_words if si == 0 else 0)
            registry.append({
                'part': 'part%d' % pi, 'part_en': '%s %s' % (pnum, ptitle),
                'chapter': 'ch%02d' % chno,
                'chapter_en': 'Chapter %d %s' % (chno, chtitle),
                'slug': 'handbook-ch%02d-%s' % (chno, slugify(sectitle)),
                'en': sectitle,
                'published': False, 'href': None,
                'kind': kind, 'words': w})

out = WEB / 'handbook-units.json'
out.write_text(json.dumps(registry, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
n_sec = sum(1 for r in registry if r['kind'] == 'section')
n_q = sum(1 for r in registry if r['kind'] == 'questions')
n_r = sum(1 for r in registry if r['kind'] == 'references')
n_p = sum(1 for r in registry if r['kind'] == 'part-intro')
print('registry:', out, '| total units:', len(registry),
      '| sections:', n_sec, '| questions:', n_q, '| references:', n_r,
      '| part-intros:', n_p)
print('registry words total:', sum(r['words'] for r in registry),
      '| max unit words:', max(r['words'] for r in registry))
# sanity: slugs unique
slugs = [r['slug'] for r in registry]
assert len(slugs) == len(set(slugs)), 'duplicate slug'
print('slugs unique: OK')

# ---------------------------------------------------------------- rendering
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
            # caption before a table (or orphan): hold it for the next element
            if i + 1 < len(els) and els[i + 1].tag == X + 'table':
                pending_caption = t
                i += 1
                continue
            raise AssertionError('caption not attached to figure/table: %r' % t)
        if el.tag == X + 'figure':
            img = el.find('.//' + X + 'img')
            src = img.get('src').split('/')[-1]
            # next element must be the caption paragraph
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

# ---------------------------------------------------------------- Chapter 1
# (title, keyword, deck, guide, keywords-string); titles <=60 chars,
# guides <=160 chars and contain the keyword. Checked against the PoD
# master keyword table 2026-11-28: no collisions.
CH1 = [
    ('handbook-ch01-from-a-user-prompt-to-a-remote-service',
     'From a User Prompt to a Remote Service',
     'AI Conversation Network Path: Prompt to Remote Service',
     'AI conversation network path',
     'One question, one tap — and a chain of networks, gateways, and model servers goes to work.',
     'AI conversation network path: follow one prompt from browser to remote model service — Network Protocols Handbook, Chapter 1.',
     'AI conversation network path, Network Protocols Handbook, Jielin Dong, AI application, remote model service, gateway, network path, fifth edition'),
    ('handbook-ch01-finding-the-service-with-dns',
     'Finding the Service with DNS',
     'DNS Lookup for AI Services: Finding the Service with DNS',
     'DNS lookup for AI services',
     'Names are for people; packets need addresses — DNS bridges the two before any connection exists.',
     'DNS lookup for AI services: how a name becomes an address and why a failed lookup is not a model problem — Network Protocols Handbook, Chapter 1.',
     'DNS lookup for AI services, Network Protocols Handbook, Jielin Dong, DNS, name resolution, cached answers, recursive DNS, fifth edition'),
    ('handbook-ch01-establishing-a-secure-connection',
     'Establishing a Secure Connection',
     'AI Service TLS Handshake: Establishing a Secure Connection',
     'AI service TLS handshake',
     'Before a single answer can travel, the client and the service must agree on a protected channel.',
     'AI service TLS handshake: TCP, TLS, and certificates establish a protected channel, and where that protection ends — Network Protocols Handbook, Chapter 1.',
     'AI service TLS handshake, Network Protocols Handbook, Jielin Dong, TLS, TCP, certificates, HTTPS, QUIC, fifth edition'),
    ('handbook-ch01-sending-requests-and-streaming-responses',
     'Sending Requests and Streaming Responses',
     'Streaming AI Responses: Requests and Streaming Responses',
     'streaming AI responses',
     'The answer arrives piece by piece — and the network, the transport, and the application each have their own idea of when it is complete.',
     'Streaming AI responses: SSE, tokens, and message boundaries — why one socket read is not one answer — Network Protocols Handbook, Chapter 1.',
     'streaming AI responses, Network Protocols Handbook, Jielin Dong, Server-Sent Events, SSE, WebSocket, tokens, HTTP, fifth edition'),
    ('handbook-ch01-connecting-models-to-tools-and-data',
     'Connecting Models to Tools and Data',
     'AI Model Tool Calls: Connecting Models to Tools and Data',
     'AI model tool calls',
     'A model that can look things up and take actions needs more than a prompt — it needs connections it can trust, and boundaries it must respect.',
     'AI model tool calls: retrieval, tool requests, and the trust boundaries between a model and the systems it touches — Network Protocols Handbook, Chapter 1.',
     'AI model tool calls, Network Protocols Handbook, Jielin Dong, Model Context Protocol, MCP, retrieval, agent communication, fifth edition'),
    ('handbook-ch01-separating-network-delay-from-service-and-model-delay',
     'Separating Network Delay from Service and Model Delay',
     'Network Delay vs Model Delay: Separating the Causes',
     'network delay vs model delay',
     'When the answer is slow, is the network to blame? A timing budget shows how to tell.',
     'Network delay vs model delay: a timing budget separates resolution, connection setup, queueing, and inference — Network Protocols Handbook, Chapter 1.',
     'network delay vs model delay, Network Protocols Handbook, Jielin Dong, time to first token, latency, queueing, inference delay, fifth edition'),
]

BUY = ('<div class="prod-actions"><a class="buy-btn" href="https://payhip.com/b/rG6sm" '
       'rel="noopener" target="_blank"><span>Buy the eBook · $24.95</span></a>'
       '<a class="buy-btn" href="https://www.amazon.com/dp/1602670323" '
       'rel="noopener" target="_blank"><span>Buy the Paperback · $49.99</span></a></div>')

ch1_chunk = chunks['chunk05.xhtml']
# chapter intro elements (after h1, before first h2) + section elements
h1_idx = next(i for i, el in enumerate(ch1_chunk) if el.tag == X + 'h1')
intro_els = []
for el in ch1_chunk[h1_idx + 1:]:
    if el.tag == X + 'h2':
        break
    intro_els.append(el)
sec_els = {}
cur = None
for el in ch1_chunk[h1_idx + 1:]:
    if el.tag == X + 'h2':
        cur = clean(''.join(el.itertext()))
        sec_els[cur] = []
    elif cur is not None:
        sec_els[cur].append(el)
assert len(sec_els) == 6, list(sec_els)

for idx, (slug, sectitle, title, kw, deck, guide, kwstr) in enumerate(CH1):
    assert len(title) <= 60, (title, len(title))
    assert len(guide) <= 160, (guide, len(guide))
    assert kw.lower() in guide.lower(), (kw, guide)
    key = '1.%d %s' % (idx + 1, sectitle)
    els = (intro_els if idx == 0 else []) + sec_els[key]
    stats = {'paras': 0, 'figures': 0, 'tables': 0}
    body = render_elements(els, stats)
    # pub-note: previous unit (preface for 1.1, else previous Ch 1 unit),
    # next unit named as "(to follow)"
    if idx == 0:
        prev = ('Previous: <a href="articles-handbook-preface.html">'
                'Preface to the Fifth Edition</a>. ')
    else:
        pslug, ptitle = CH1[idx - 1][0], CH1[idx - 1][1]
        prev = ('Previous: <a href="articles-%s.html">%s</a>. ' % (pslug, ptitle))
    if idx < 5:
        nxt = '%s (to follow).' % CH1[idx + 1][1]
    else:
        nxt = 'Chapter 2: Why Networks Use Layers (to follow).'
    pub = ('<p class="pub-note">This article is from Chapter 1, An AI Conversation Across the Network, '
           'of <em>Network Protocols Handbook</em> (fifth edition) — %s. %sNext: %s</p>'
           % (title, prev, nxt))
    lines = ['<div>',
             '<h3>%s</h3>' % htmllib.escape(sectitle),
             '<p class="article-deck">%s</p>' % htmllib.escape(deck),
             '<p class="byline">Jielin Dong</p>'] + body + [pub, BUY, '</div>']
    fname = SRC / ('en-%s.html' % slug)
    fname.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    nwords = sum(len(clean(''.join(el.itertext())).split()) for el in els
                 if el.tag not in (X + 'figure', X + 'table'))
    print('ch1 unit %d: %s | paras=%d figs=%d words=%d | kw=%r | title_len=%d guide_len=%d'
          % (idx + 1, fname.name, stats['paras'], stats['figures'], nwords,
             kw, len(title), len(guide)))
print('Chapter 1 fragments done.')
