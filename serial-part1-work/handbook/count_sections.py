#!/usr/bin/env python3
"""Handbook serialization: section word counts across all 29 chapters.

Parses EPUB chunk files, splits each chapter by h1 (chapter title) and h2
(section headings), counts words per section (whitespace tokens of visible
text), and counts img/table elements per section. Prints a compact table.
"""
import zipfile, re, json
from lxml import etree

EPUB = '/home/hatch/workspace/user/files/Network_Protocols_Handbook_Fifth_Edition.epub'
NS = {'x': 'http://www.w3.org/1999/xhtml'}
X = '{http://www.w3.org/1999/xhtml}'

def visible_text(el):
    return ' '.join(el.itertext())

def count_words(el):
    return len(visible_text(el).split())

z = zipfile.ZipFile(EPUB)
nav = z.read('EPUB/nav.xhtml')
ndoc = etree.fromstring(nav)

# Build ordered list of (label, href) from nav, depth 2 = chapter, depth 3 = section
entries = []
def walk(ol, depth=0, part=None, ch=None):
    for li in ol.findall('x:li', NS):
        a = li.find('x:a', NS)
        txt = ''.join(a.itertext()).strip()
        href = a.get('href')
        sub = li.find('x:ol', NS)
        if depth == 0 and txt.startswith('Part '):
            part = txt
        if depth == 1 and txt.startswith('Chapter '):
            ch = txt
        if depth >= 2:
            entries.append((part, ch, txt, href))
        if sub is not None:
            walk(sub, depth+1, part, ch)
for ol in ndoc.iter(X+'ol'):
    if ol.getparent().tag == X+'nav':
        walk(ol)

# Parse chunks into ordered element lists
chunks = {}
for name in z.namelist():
    if name.startswith('EPUB/text/chunk') and name.endswith('.xhtml'):
        doc = etree.fromstring(z.read(name))
        body = doc.find(X+'body')
        chunks[name.split('/')[-1]] = list(body) if body is not None else []

# For each nav entry, find its heading element by id, then collect following
# siblings until the next h1/h2 heading.
def section_stats(href):
    fname, _, anchor = href.partition('#')
    els = chunks.get(fname.split('/')[-1], [])
    start = None
    for i, el in enumerate(els):
        if el.get('id') == anchor:
            start = i
            break
    if start is None:
        return None
    words = 0; imgs = 0; tables = 0; paras = 0
    # include the heading's own text? No: body text only, heading excluded
    for el in els[start+1:]:
        if el.tag in (X+'h1', X+'h2'):
            break
        words += count_words(el)
        imgs += len(el.findall('.//'+X+'img')) + (1 if el.tag == X+'img' else 0)
        tables += len(el.findall('.//'+X+'table')) + (1 if el.tag == X+'table' else 0)
        if el.tag == X+'p':
            paras += 1
    return {'words': words, 'imgs': imgs, 'tables': tables, 'paras': paras}

# Chapter intro: text between h1 and first h2 of each chapter chunk
def chapter_intro_stats(chapter_href):
    fname, _, anchor = chapter_href.partition('#')
    els = chunks.get(fname.split('/')[-1], [])
    start = None
    for i, el in enumerate(els):
        if el.get('id') == anchor:
            start = i
            break
    if start is None:
        return None
    words = 0; imgs = 0; tables = 0
    for el in els[start+1:]:
        if el.tag in (X+'h1', X+'h2'):
            break
        words += count_words(el)
        imgs += len(el.findall('.//'+X+'img')) + (1 if el.tag == X+'img' else 0)
        tables += len(el.findall('.//'+X+'table')) + (1 if el.tag == X+'table' else 0)
    return {'words': words, 'imgs': imgs, 'tables': tables}

rows = []
cur_ch = None
for part, ch, txt, href in entries:
    st = section_stats(href)
    rows.append({'part': part, 'chapter': ch, 'section': txt, 'href': href,
                 'words': st['words'] if st else -1,
                 'imgs': st['imgs'] if st else -1,
                 'tables': st['tables'] if st else -1,
                 'paras': st['paras'] if st else -1})

# chapter intros
intros = {}
for part, ch, txt, href in entries:
    pass
# collect chapter hrefs from nav depth-1
ch_hrefs = []
def walk_ch(ol, depth=0):
    for li in ol.findall('x:li', NS):
        a = li.find('x:a', NS)
        txt = ''.join(a.itertext()).strip()
        sub = li.find('x:ol', NS)
        if depth == 1 and txt.startswith('Chapter '):
            ch_hrefs.append((txt, a.get('href')))
        if sub is not None:
            walk_ch(sub, depth+1)
for ol in ndoc.iter(X+'ol'):
    if ol.getparent().tag == X+'nav':
        walk_ch(ol)
for chtxt, chhref in ch_hrefs:
    intros[chtxt] = chapter_intro_stats(chhref)

print(f"sections: {len(rows)}  chapters: {len(ch_hrefs)}")
print(f"{'chapter':<12}{'section':<58}{'words':>6} {'img':>3} {'tbl':>3} {'para':>4}")
cur = None
for r in rows:
    chnum = r['chapter'].split()[1]
    if chnum != cur:
        cur = chnum
        it = intros.get(r['chapter']) or {}
        print(f"--- {r['chapter']}  (intro words: {it.get('words')}, imgs: {it.get('imgs')}, tbls: {it.get('tables')})")
    print(f"{chnum:<12}{r['section'][:58]:<58}{r['words']:>6} {r['imgs']:>3} {r['tables']:>3} {r['paras']:>4}")
tot = sum(r['words'] for r in rows)
print('TOTAL section words:', tot, '| TOTAL intro words:', sum(v['words'] for v in intros.values()))
json.dump({'rows': rows, 'intros': {k: v for k, v in intros.items()}}, open('section_counts.json', 'w'), ensure_ascii=False, indent=1)
print('saved section_counts.json')
