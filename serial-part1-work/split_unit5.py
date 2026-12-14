#!/usr/bin/env python3
"""Split Part I unit 5 (population size) into two installments.

Split point (both languages, same content boundary): after element [14],
the Figure I-10 caption. Part 1 = the empirical population analysis
(paras 0-14, Figures I-8/I-9/I-10, ZH 1,635 chars / EN 833 words).
Part 2 = the structure of innovation: major vs incremental, the pyramid,
the three paths, heroes, social transformation, transition to chapters
(paras 15-22, ZH 1,261 chars / EN 672 words) + the references, which
belong at the end of the unit (chapter end), so they move to part 2.

Part 1 keeps slug, title, keywords, URL. Part 2 gets a new slug
(population-size-and-scientific-and-technological-innovation-part-2)
and new main keywords (ZH 重大创新结构 / EN structure of major innovation),
verified against the full master table (no collisions).

Also updates: keywords.json (adds "5b" package + revised ZH guide for
unit 5), serial-units.json (inserts the new unit after unit 5),
the keyword master table (inserts a row after #8, renumbers, fixes the
footer counts), and sitemap.xml (adds the part-2 URLs).
build_pages.py ARTICLES entries are edited separately (see script output).
"""
import importlib.util, json, re
from pathlib import Path

WORK = Path('/home/hatch/workspace/website/serial-part1-work')
WEB = Path('/home/hatch/workspace/website')
SRC = WEB / 'articles-src'
MASTER = Path('/home/hatch/workspace/your_files/欲望的力量连载关键词总表.md')

spec = importlib.util.spec_from_file_location('b', WORK / 'build_serial_part1.py')
b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)

SLUG5 = 'population-size-and-scientific-and-technological-innovation'
SLUG5B = SLUG5 + '-part-2'

# --- Part 2 metadata (verified: titles <=60 chars w/ keyword;
# guides 150-160 chars w/ keyword; keywords unique vs master table) ---
T2_ZH = '重大创新结构：人口规模与科技创新（续）'
T2_EN = 'Structure of Major Innovation'
KW2_ZH = '重大创新结构'
KW2_EN = 'structure of major innovation'
DECK2_ZH = '重大首创与微创新如何构成科技发展的金字塔？重大突破怎样先于人口变化，打开新的生存空间？'
DECK2_EN = ('How do major firsts and incremental innovations form the structure of '
            'technological development — and why do breakthroughs precede population change?')
GUIDE2_ZH = ('重大创新结构：重大创新与微创新共同构成科技发展的结构，顶端是数量较少的重大首创，下面是大量改进与应用；'
             '重大成就往往具有很长的生命力，并在周围催生密集的后续创新；从创造过程看，有理论、想象出发与从用户、实际问题出发两种方式；'
             '重大突破先于人口变化，打开新的生存与发展空间，人口和经济随后扩展——《欲望的力量》开篇。')
GUIDE2_EN = ('Structure of major innovation: major firsts atop a pyramid of incremental improvements; '
             'breakthroughs open space for later creation — from The Power of Desire.')
KWSTR2_ZH = '重大创新结构, 欲望的力量, 董洁林, 科技创新史, 重大首创, 微创新, 创新金字塔'
KWSTR2_EN = ('structure of major innovation, The Power of Desire, Jielin Dong, history of innovation, '
             'major firsts, incremental innovation, pyramid of innovation')
# Revised part-1 ZH guide (old one described part-2 content too); EN guide unchanged.
GUIDE1_ZH = ('人口与科技创新：人口越多，重大首创就越多吗？马尔萨斯、熊彼特、索罗、罗默从不同角度讨论人口、知识与增长；'
             '图I-8显示人均年均重大首创自二十世纪二十年代后达到高点，此后明显下降；图I-9显示人口超过约20亿后，两者转为负相关；'
             '科研投入增加而突破相对减少，促使我们重新思考创新的投入方式——《欲望的力量》开篇。')

TITLES_ZH = b.KW['titles_zh']
TITLES_EN = b.KW['titles_en']
H3_ZH = '人口规模与科技创新'
H3_EN = 'Population Size and Scientific and Technological Innovation'
H3B_ZH = '人口规模与科技创新（续）'
H3B_EN = 'Population Size and Scientific and Technological Innovation (continued)'

def ending(lang, which, titles):
    """which: 'p1' or 'p2'. titles: dict idx->title for units 1-4 + '5' + '5b'."""
    units = [(1, 'human-needs-and-the-dynamics-of-innovation'),
             (2, 'six-categories-of-scientific-and-technological-value'),
             (3, 'ten-thousand-years-at-the-scientific-and-technological-frontier'),
             (4, 'three-great-scientific-and-technological-revolutions')]
    if lang == 'zh':
        if which == 'p1':
            prev = '上一篇：<a href="articles-power-of-desire-%s.html">%s</a>；' % (units[3][1], titles['4'])
            nxt = '下一篇：<a href="articles-power-of-desire-%s.html">%s</a>；' % (SLUG5B, titles['5b'])
            pub = ('<p class="pub-note">本文选自《欲望的力量：人类科技创新简史》（第二版）开篇“欲望与创新”——%s。%s%s'
                   '连载总索引见<a href="serial-power-of-desire.html">《欲望的力量》连载总索引</a>。</p>'
                   % (titles['5'], prev, nxt))
            others = units + [(5, SLUG5B)]
        else:
            prev = '上一篇：<a href="articles-power-of-desire-%s.html">%s</a>；' % (SLUG5, titles['5'])
            nxt = '开篇到此结束，连载待续：第一编 必需篇 生存与温饱。'
            pub = ('<p class="pub-note">本文选自《欲望的力量：人类科技创新简史》（第二版）开篇“欲望与创新”——%s。%s%s'
                   '连载总索引见<a href="serial-power-of-desire.html">《欲望的力量》连载总索引</a>。</p>'
                   % (titles['5b'], prev, nxt))
            others = units + [(5, SLUG5)]
        rel = ('<p class="pub-note">本编其他连载：%s</p>'
               % ' · '.join('<a href="articles-power-of-desire-%s.html">%s</a>' % (s, titles[str(j)]) for j, s in others))
        buy = ('<div class="prod-actions"><a class="buy-btn" href="https://payhip.com/b/ioAfP" rel="noopener" target="_blank">'
               '<span>购买电子书 · $12.99</span></a></div>')
    else:
        if which == 'p1':
            prev = 'Previous: <a href="articles-power-of-desire-%s.html">%s</a>. ' % (units[3][1], titles['4'])
            nxt = 'Next: <a href="articles-power-of-desire-%s.html">%s</a>. ' % (SLUG5B, titles['5b'])
            pub = ('<p class="pub-note">This article is from Part I, Desire and Innovation, of <em>The Power of Desire: '
                   'A Brief History of Scientific &amp; Technological Innovation</em> (second edition) — %s. %s%s'
                   'See the <a href="serial-power-of-desire.html">full serialization index</a>.</p>'
                   % (titles['5'], prev, nxt))
            others = units + [(5, SLUG5B)]
        else:
            prev = 'Previous: <a href="articles-power-of-desire-%s.html">%s</a>. ' % (SLUG5, titles['5'])
            nxt = 'This concludes Part I; the serialization continues with Part II, Necessities: Subsistence. '
            pub = ('<p class="pub-note">This article is from Part I, Desire and Innovation, of <em>The Power of Desire: '
                   'A Brief History of Scientific &amp; Technological Innovation</em> (second edition) — %s. %s%s'
                   'See the <a href="serial-power-of-desire.html">full serialization index</a>.</p>'
                   % (titles['5b'], prev, nxt))
            others = units + [(5, SLUG5)]
        rel = ('<p class="pub-note">More from Part I: %s</p>'
               % ' · '.join('<a href="articles-power-of-desire-%s.html">%s</a>' % (s, titles[str(j)]) for j, s in others))
        buy = ('<div class="prod-actions"><a class="buy-btn" href="https://payhip.com/b/LdW15" rel="noopener" target="_blank">'
               '<span>Buy the eBook · $12.99</span></a><a class="buy-btn" href="https://www.amazon.com/dp/1602670315" '
               'rel="noopener" target="_blank"><span>Buy the Paperback · $29.99</span></a></div>')
    return [pub, rel, buy]

def main():
    # --- sanity: new keywords collide with nothing in the master table ---
    master = MASTER.read_text()
    for kw in (KW2_ZH, KW2_EN):
        assert kw not in master, 'keyword collision: %s' % kw
    assert len(T2_ZH) <= 60 and KW2_ZH in T2_ZH
    assert len(T2_EN) <= 60 and KW2_EN in T2_EN.lower()
    assert 150 <= len(GUIDE2_ZH) <= 160 and KW2_ZH in GUIDE2_ZH
    assert 150 <= len(GUIDE2_EN) <= 160 and KW2_EN in GUIDE2_EN.lower()
    assert 150 <= len(GUIDE1_ZH) <= 160 and '人口与科技创新' in GUIDE1_ZH

    titles_zh = dict(TITLES_ZH); titles_zh['5b'] = T2_ZH
    titles_en = dict(TITLES_EN); titles_en['5b'] = T2_EN
    report = {}
    for lang, epub in (('zh', b.ZH_EPUB), ('en', b.EN_EPUB)):
        intro, sections, refs, z = b.parse_epub(epub)
        elems = sections[4][1]
        assert len(elems) == 23, (lang, len(elems))
        p1, p2 = elems[:15], elems[15:]
        titles = titles_zh if lang == 'zh' else titles_en
        decks = {'5': (b.DECKS_ZH[5] if lang == 'zh' else b.DECKS_EN[5]),
                 '5b': (DECK2_ZH if lang == 'zh' else DECK2_EN)}
        h3s = {'5': (H3_ZH if lang == 'zh' else H3_EN),
               '5b': (H3B_ZH if lang == 'zh' else H3B_EN)}
        byline = '董洁林' if lang == 'zh' else 'Jielin Dong'
        ref_h = '主要参考文献' if lang == 'zh' else 'Selected References'
        for which, slug, elems_part, with_refs in (
                ('p1', SLUG5, p1, False), ('p2', SLUG5B, p2, True)):
            key = '5' if which == 'p1' else '5b'
            stats = {'paras': 0, 'figures': 0, 'captions': []}
            body = b.render_elements(lang, elems_part, z, stats)
            if with_refs:
                body.append('<h2>%s</h2>' % ref_h)
                body += b.render_elements(lang, refs, z, stats)
            lines = ['<div>',
                     '<h3>%s</h3>' % h3s[key],
                     '<p class="article-deck">%s</p>' % decks[key],
                     '<p class="byline">%s</p>' % byline]
            lines += body
            lines += ending(lang, which, titles)
            lines.append('</div>')
            out_path = SRC / ('%s-power-of-desire-%s.html' % (lang, slug))
            out_path.write_text('\n'.join(lines) + '\n')
            n_chars = sum(len(' '.join(el.text_content().split())) for el in elems_part if el.tag == 'p')
            report['%s-%s' % (lang, which)] = {
                'file': str(out_path), 'paras': stats['paras'],
                'figures': stats['figures'], 'chars': n_chars,
                'title': titles[key]}
            print('%s %s: %s | paras=%d figs=%d chars=%d | %s'
                  % (lang.upper(), which, out_path.name, stats['paras'], stats['figures'], n_chars, titles[key]))

    # --- keywords.json: add 5b package, revise ZH guide 5 ---
    kw = json.load(open(WORK / 'keywords.json'))
    kw['kw_zh']['5b'] = KW2_ZH; kw['kw_en']['5b'] = KW2_EN
    kw['titles_zh']['5b'] = T2_ZH; kw['titles_en']['5b'] = T2_EN
    kw['guides_zh']['5b'] = GUIDE2_ZH; kw['guides_en']['5b'] = GUIDE2_EN
    kw['guides_zh']['5'] = GUIDE1_ZH
    json.dump(kw, open(WORK / 'keywords.json', 'w'), ensure_ascii=False, indent=1)
    print('keywords.json updated (5b added, zh guide 5 revised)')

    # --- serial-units.json: insert new unit right after unit 5 (index 7) ---
    units = json.load(open(WEB / 'serial-units.json'))
    assert units[7]['slug'] == SLUG5 and units[7]['published'], units[7]
    new_unit = {"part": "part1", "part_en": "I Desire and Innovation",
                "part_zh": "I 开篇 欲望与创新", "chapter": None,
                "chapter_en": None, "chapter_zh": None,
                "slug": SLUG5B,
                "en": "Population Size and Scientific and Technological Innovation (continued)",
                "zh": "人口规模与科技创新（续）",
                "published": True,
                "href": "articles-power-of-desire-%s.html" % SLUG5B}
    units.insert(8, new_unit)
    json.dump(units, open(WEB / 'serial-units.json', 'w'), ensure_ascii=False, indent=1)
    print('serial-units.json: %d units, %d published'
          % (len(units), sum(1 for u in units if u['published'])))

    # --- keyword master table: insert row after #8, renumber, fix footer ---
    lines = master.splitlines()
    hdr = [i for i, l in enumerate(lines) if l.startswith('| # |')]
    assert len(hdr) == 1
    rows = []
    for l in lines[hdr[0]+2:]:
        if not l.startswith('|'):
            break
        rows.append(l)
    assert len(rows) == 142, len(rows)
    new_row = ('| 9 | 人口规模与科技创新（续） | Population Size and Scientific and Technological '
               'Innovation (continued) | 重大创新结构 | structure of major innovation | 已发布 |')
    rows.insert(8, new_row)
    renumbered = []
    for i, l in enumerate(rows, start=1):
        renumbered.append(re.sub(r'^\| \d+ \|', '| %d |' % i, l, count=1))
    out = lines[:hdr[0]+2] + renumbered + lines[hdr[0]+2+142:]
    text = '\n'.join(out) + '\n'
    text = text.replace('已发布 3 篇，待发布 139 篇（长小节分篇后总数约 160 对）。',
                        '已发布 9 篇，待发布 134 篇（长小节分篇后总数约 160 对）。')
    MASTER.write_text(text)
    print('master table: %d rows, published=%d'
          % (len(renumbered), sum(1 for l in renumbered if '已发布' in l)))

    # --- sitemap.xml: add part-2 URLs right after the unit-5 blocks ---
    sm = (WEB / 'sitemap.xml').read_text()
    for lang in ('en', 'zh'):
        old = ('    <loc>https://javvin.ai/%s/articles-power-of-desire-%s.html</loc>\n'
               '    <lastmod>2026-11-23</lastmod>\n'
               '    <changefreq>monthly</changefreq>\n'
               '    <priority>0.6</priority>\n  </url>' % (lang, SLUG5))
        assert old in sm, lang
        new = (old + '\n  <url>\n'
               '    <loc>https://javvin.ai/%s/articles-power-of-desire-%s.html</loc>\n'
               '    <lastmod>2026-11-23</lastmod>\n'
               '    <changefreq>monthly</changefreq>\n'
               '    <priority>0.6</priority>\n  </url>' % (lang, SLUG5B))
        sm = sm.replace(old, new, 1)
    (WEB / 'sitemap.xml').write_text(sm)
    print('sitemap.xml: part-2 URLs added (en + zh)')

    json.dump(report, open(WORK / 'split_report.json', 'w'), ensure_ascii=False, indent=1)
    print('NEXT: edit build_pages.py ARTICLES — replace ZH unit-5 guide with GUIDE1_ZH, '
          'insert part-2 tuples after unit-5 tuples in both languages, then run build_pages.py')

if __name__ == '__main__':
    main()
