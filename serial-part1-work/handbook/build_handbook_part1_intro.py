#!/usr/bin/env python3
"""Prepare the Network Protocols Handbook Part I introduction as a serial
draft fragment, so the user can decide concretely whether the handbook
serial opens with this intro or goes straight to Chapter 1 unit 1.1
(the question put to her 2026-11-28, still unanswered).

Sources: handbook EPUB (same text as the KDP interior),
EPUB/text/chunk04.xhtml, elements after the Part I h1 (id b03p0001):
exactly 2 paragraphs, 137 words. Body text reproduced VERBATIM via the
same inline_html logic as build_handbook.py. No figures, no tables.

Decision-relevant fact: at 137 words this intro is far thinner than the
Power of Desire Part 2 introduction (823 English words) that opened that
serial. If she picks intro-first, the first handbook article will be a
short orientation piece; 1.1 (422 words, chapter intro included) is the
substantive alternative.

Keyword checked 2026-11-29 against the Power of Desire master table and
the Chapter 1 handbook keywords (AI conversation network path, DNS lookup
for AI services, AI service TLS handshake, streaming AI responses, AI model
tool calls, network delay vs model delay): no collision with
'understanding network communication'.

Buy buttons: handbook eBook https://payhip.com/b/rG6sm ($24.95) + paperback
https://www.amazon.com/dp/1602670323 ($49.99), same as the Chapter 1
fragments and the published preface.

This script writes ONLY the draft fragment. It does NOT update
handbook-units.json, build_pages.py, or the handbook index, does NOT
deploy, and does NOT submit to Search Console -- those happen when she
says which unit goes first and says 发.
"""
import html as htmllib
import zipfile
from pathlib import Path
from lxml import etree

EPUB = '/home/hatch/workspace/user/files/Network_Protocols_Handbook_Fifth_Edition.epub'
SRC = Path('/home/hatch/workspace/website/articles-src')
X = '{http://www.w3.org/1999/xhtml}'
NS = {'x': 'http://www.w3.org/1999/xhtml'}

SLUG = 'handbook-part-1-understanding-network-communication'
SECTITLE = 'Part I: Understanding Network Communication'
TITLE = 'Understanding Network Communication: Part I Introduction'
KW = 'understanding network communication'
DECK = ('A network lets programs in different places talk — but how is the '
        'destination found, and what happens when data is delayed, lost, or '
        'delivered twice?')
GUIDE = ('Understanding network communication: destination, delivery, delay, '
         'loss, and who may read the exchange — Network Protocols Handbook, Part I.')
KWSTR = ('understanding network communication, Network Protocols Handbook, '
         'Jielin Dong, network communication, destination, delivery, delay, '
         'loss, fifth edition')
BUY = ('<div class="prod-actions"><a class="buy-btn" href="https://payhip.com/b/rG6sm" '
       'rel="noopener" target="_blank"><span>Buy the eBook · $24.95</span></a>'
       '<a class="buy-btn" href="https://www.amazon.com/dp/1602670323" '
       'rel="noopener" target="_blank"><span>Buy the Paperback · $49.99</span></a></div>')

assert len(TITLE) <= 60, (TITLE, len(TITLE))
assert len(GUIDE) <= 160, (GUIDE, len(GUIDE))
assert KW.lower() in GUIDE.lower(), (KW, GUIDE)


def clean(t):
    return ' '.join(t.split())


def inline_html(el):
    """Same logic as build_handbook.py inline_html (text + inline spans)."""
    out = []

    def walk(node):
        if node.text:
            out.append(htmllib.escape(node.text))
        for ch in node:
            if ch.tag in (X + 'i', X + 'em'):
                out.append('<i>')
                walk(ch)
                out.append('</i>')
            elif ch.tag in (X + 'b', X + 'strong'):
                out.append('<b>')
                walk(ch)
                out.append('</b>')
            elif ch.tag in (X + 'sup', X + 'sub'):
                tag = ch.tag.replace(X, '')
                out.append('<%s>' % tag)
                walk(ch)
                out.append('</%s>' % tag)
            elif ch.tag == X + 'code':
                out.append('<code>')
                walk(ch)
                out.append('</code>')
            elif ch.tag == X + 'br':
                out.append('<br/>')
            elif ch.tag == X + 'a' and ch.get('href'):
                href = ch.get('href')
                if href.startswith('#'):
                    walk(ch)
                else:
                    out.append('<a href="%s">' % htmllib.escape(href, quote=True))
                    walk(ch)
                    out.append('</a>')
            else:
                walk(ch)
            if ch.tail:
                out.append(htmllib.escape(ch.tail))
    walk(el)
    return ''.join(out)


z = zipfile.ZipFile(EPUB)
nav = etree.fromstring(z.read('EPUB/nav.xhtml'))
part_href = None
for ol in nav.iter(X + 'ol'):
    if ol.getparent().tag != X + 'nav':
        continue
    for li in ol.findall('x:li', NS):
        a = li.find('x:a', NS)
        if clean(''.join(a.itertext())).startswith('Part I '):
            part_href = a.get('href')
            break
assert part_href == 'text/chunk04.xhtml#b03p0001', part_href

doc = etree.fromstring(z.read('EPUB/text/chunk04.xhtml'))
els = list(doc.find(X + 'body'))
assert clean(''.join(els[1].itertext())) == 'Understanding Network Communication', els[1]
intro = els[2:]
assert len(intro) == 2 and all(el.tag == X + 'p' for el in intro), intro
words = sum(len(clean(''.join(el.itertext())).split()) for el in intro)
assert words == 137, words

body = ['<p>%s</p>' % inline_html(el) for el in intro]
pub = ('<p class="pub-note">This article is Part I, Understanding Network Communication, '
       'of <em>Network Protocols Handbook</em> (fifth edition) — %s. '
       'Previous: <a href="articles-handbook-preface.html">Preface to the Fifth Edition</a>. '
       'Next: From a User Prompt to a Remote Service (to follow).</p>' % TITLE)
lines = ['<div>',
         '<h3>%s</h3>' % htmllib.escape(SECTITLE),
         '<p class="article-deck">%s</p>' % htmllib.escape(DECK),
         '<p class="byline">Jielin Dong</p>'] + body + [pub, BUY, '</div>']
fname = SRC / ('en-%s.html' % SLUG)
fname.write_text('\n'.join(lines) + '\n', encoding='utf-8')
print('part1 intro:', fname, '| paras:', len(intro), '| words:', words,
      '| kw:', repr(KW), '| title_len:', len(TITLE), '| guide_len:', len(GUIDE))
