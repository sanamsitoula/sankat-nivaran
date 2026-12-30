"""Builds the static website into devotional-channel/docs.

Run from anywhere:  python -X utf8 build_site.py
"""
import datetime
import html
import json
import os
import posixpath
import re
import shutil

from first_seven import FIRST_SEVEN, FULL
from md import render

HERE = os.path.dirname(os.path.abspath(__file__))
BRAND = os.path.dirname(os.path.dirname(HERE))
REPO = os.path.dirname(BRAND)
OUT = os.path.join(REPO, 'docs')
BASE = 'https://sanamsitoula.github.io/sankat-nivaran/'
GITHUB = 'https://github.com/sanamsitoula/sankat-nivaran/blob/main/'
TODAY = datetime.date.today().isoformat()
TAGLINE = 'संकट में स्मरण, विश्वास में शक्ति'
DEFAULT_CARE = 'मन बहुत दिनों से भारी हो, तो किसी अपने से या डॉक्टर से बात कीजिए।'

DOCS = [
    ('plan', 'sankat-nivaran/projects/README.md', '365 topics: the full plan', 'The full plan: every problem, mantra, story and source, and the topics to make next.'),
    ('references', 'sankat-nivaran/references.md', 'References', 'Sources for the first seven topics, with links and what is still not confirmed.'),
    ('seo-guide', 'sankat-nivaran/seo-guide.md', 'SEO guide', 'Title, tag, description and thumbnail rules used for every video.'),
    ('brand', 'sankat-nivaran/brand-guidelines.md', 'Brand guidelines', 'Colours, voice, logo, pictures and care rules of Sankat Nivaran.'),
    ('production', 'sankat-nivaran/production-standard.md', 'Production standard', 'What every video must have before it is made and published.'),
    ('pronunciation', 'sankat-nivaran/sanskrit_pronunciation.md', 'Sanskrit pronunciation', 'How to speak and sing the Sanskrit lines clearly.'),
    ('quality-check', 'sankat-nivaran/sanskrit_quality_check.md', 'Sanskrit quality check', 'Checks to make after a song is downloaded.'),
    ('channel-setup', 'sankat-nivaran/channel-setup.md', 'Channel setup', 'Channel name, description, keywords and playlists.'),
    ('competitors', 'competitor-report.md', 'Competitor study', 'What similar devotional channels do, and what we use or leave out.'),
]


def esc(text):
    return html.escape(str(text), quote=True)


def read(path):
    with open(os.path.join(REPO, path), encoding='utf-8') as handle:
        return handle.read()


def write(path, text):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'w', encoding='utf-8', newline='\n') as handle:
        handle.write(text)


def linker(source, up, topic_dirs):
    """Point links between project files to site pages, or to GitHub."""
    docs = {src: f'{slug}/' for slug, src, _, _ in DOCS}

    def link(url):
        if re.match(r'[a-z]+:', url) or url.startswith('#'):
            return url
        path = posixpath.normpath(posixpath.join(posixpath.dirname(source), url.split('#')[0]))
        if path in docs:
            return up + docs[path]
        found = re.match(r'sankat-nivaran/(?:videos|projects)/([^/]+)', path)
        if found and found.group(1) in topic_dirs:
            return f'{up}topics/{found.group(1)}/'
        return GITHUB + path
    return link


def ld(data):
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace('</', '<\\/') + '</script>'


ORG = {'@context': 'https://schema.org', '@type': 'Organization', 'name': 'Sankat Nivaran', 'alternateName': 'संकट निवारण', 'url': BASE, 'logo': BASE + 'assets/profile.png'}


def crumbs(items):
    return ld({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': n, 'item': BASE + u} for i, (n, u) in enumerate(items, 1)]})


def page(path, title, description, body, schema='', lang='hi'):
    up = '../' * path.count('/')
    url = BASE + path.replace('index.html', '')
    nav = ''.join(f'<a href="{up}{u}">{n}</a>' for n, u in (('विषय', 'index.html#topics'), ('योजना', 'plan/'), ('स्रोत', 'references/'), ('कैसे बनता है', 'production/')))
    foot = ''.join(f'<li><a href="{up}{slug}/">{name}</a></li>' for slug, _, name, _ in DOCS)
    robots = '<meta name="robots" content="noindex">' if path == '404.html' else ''
    write(path, f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
{robots}<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Sankat Nivaran">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}assets/social.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1B1F4B">
<link rel="icon" href="{up}assets/symbol.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Baloo+2:wght@600;700&family=Mukta:wght@400;600;700&family=Tiro+Devanagari+Sanskrit&display=swap">
<link rel="stylesheet" href="{up}assets/site.css">
{schema}
</head>
<body>
<a class="skip" href="#main">सीधे सामग्री पर जाएँ</a>
<header class="top"><a class="brand" href="{up}index.html"><img src="{up}assets/symbol.svg" alt="" width="40" height="40"><span>संकट <b>निवारण</b></span></a><nav aria-label="मुख्य">{nav}</nav></header>
<main id="main">
{body}
</main>
<footer><div class="wrap"><p class="tag">{TAGLINE}</p><p>यह आस्था और परंपरा की सामग्री है। यह किसी परिणाम की गारंटी नहीं देती, और डॉक्टर या जानकार की सलाह की जगह नहीं लेती।</p><h2>परियोजना के काग़ज़</h2><ul class="links" lang="en">{foot}</ul></div></footer>
<script src="{up}assets/site.js" defer></script>
</body>
</html>
''')
    return url


def faq_block(items):
    body = ''.join(f'<h3>{esc(q)}</h3><p>{esc(a)}</p>' for q, a in items)
    schema = ld({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in items]})
    return f'<section class="faq"><h2>अक्सर पूछे जाने वाले सवाल</h2>{body}</section>', schema


def facts(rows):
    return '<table class="facts"><tbody>' + ''.join(f'<tr><th scope="row">{k}</th><td>{v}</td></tr>' for k, v in rows) + '</tbody></table>'


def kit(files, up, dirs):
    """The production files, closed by default, with copy buttons."""
    out = []
    for name, path in files:
        text = re.sub(r'\A# .*\n', '', read(path))
        out.append(f'<details><summary>{name}</summary><div class="doc">{render(text, linker(path, up, dirs), 1)}</div></details>')
    return '<section class="kit"><h2>बनाने की पूरी सामग्री</h2><p>स्क्रिप्ट, गीत और चित्रों के प्रॉम्प्ट, शीर्षक, टैग और स्रोत। हर प्रॉम्प्ट के ऊपर कॉपी का बटन है।</p>' + ''.join(out) + '</section>'


def related(topic, topics, up):
    same = [t for t in topics if t['theme']['slug'] == topic['theme']['slug'] and t['dir'] != topic['dir']]
    at = next((i for i, t in enumerate(same) if t['id'] > topic['id']), 0)
    pick = (same[at:] + same[:at])[:6]
    return '<section><h2>इसी तरह के और सवाल</h2><ul class="rows">' + ''.join(row(t, up) for t in pick) + '</ul></section>'


def row(t, up):
    return f'<li data-t="{esc(t["theme"]["slug"])}" data-k="{esc(t["kw"] + " " + t["intro"] + " " + t["honor"])}"><a href="{up}topics/{t["dir"]}/"><strong>{esc(t["problem"])}</strong><span>{esc(t["story"])} · {esc(t["mantra"])}</span></a></li>'


def verses(t):
    group = lambda lines: '<p>' + '<br>'.join(esc(x) for x in lines) + '</p>'
    return '<section class="lyrics"><h2>भजन के बोल</h2>' + group([t['mantra'], t['mantra'], t['plea']]) + group(t['v1']) + group(t['v2']) + group(t['v4']) + group([t['mantra'], t['mantra'], t['thanks']]) + '</section>'


STATUS = {
    'scripture': 'यह कथा {src} के नाम से दर्ज है। हमने अनुवाद में शब्द खोजकर जगह देखी है। हर बारीकी का मिलान अभी बाक़ी है।',
    'tradition': 'यह कथा परंपरा में सुनाई जाती है ({src})। हमने इसका लिखित स्रोत अभी पक्का नहीं किया है।',
    'folk': 'यह लोककथा है ({src})। इसके अलग-अलग रूप मिलते हैं, और लिखित स्रोत पक्का नहीं है।',
}


def draft_story(t):
    care = t['care'] or DEFAULT_CARE
    return f'''<section><h2>{esc(t["hook"])}</h2><p>{esc(t["turn"])}</p><p><em>{esc(t["rehook"])}</em></p><p>{esc(t["payoff"])}</p></section>
<section><h2>यह कथा आज हमारे किस काम की?</h2><p>{esc(t["meaning"])} यह हमारी अपनी समझ है, शास्त्र का वचन नहीं।</p><p>{esc(t["change"])}</p><p>{esc(care)}</p></section>
{verses(t)}'''


def topic_page(t, topics, dirs):
    up, path = '../../', f'topics/{t["dir"]}/index.html'
    answer = f'ऐसे समय में अनेक भक्त {t["honor"]} को याद करते हैं। इस विषय के लिए हमने {t["mantra"]} चुना है। इसके साथ की कथा है: {t["story"]}।'
    source = t['source_note']
    faq = [('इस समय कौन सा मंत्र जपें?', f'इस विषय के लिए हमारा सुझाव है {t["mantra"]}। यह सुझाव है, शास्त्र का नियम नहीं।'), ('इस मंत्र का अर्थ क्या है?', t['meaning_text']), ('यह कथा कहाँ से है?', source), ('क्या मंत्र से समस्या पक्की हल हो जाएगी?', 'नहीं, हम किसी परिणाम की गारंटी नहीं देते। प्रार्थना मन को सहारा दे सकती है। ज़रूरी मदद और सलाह साथ में लीजिए।')]
    faq_html, faq_ld = faq_block(faq)
    status = 'पूरी स्क्रिप्ट तैयार, वीडियो अभी नहीं बना' if t['full'] else 'पहला मसौदा, वीडियो अभी नहीं बना'
    table = facts([('मंत्र', f'<span class="mantra">{esc(t["mantra"])}</span>'), ('अर्थ', esc(t['meaning_text'])), ('कथा', esc(t['story'])), ('स्रोत', esc(t['src_text'])), ('स्थिति', status)])
    middle = t['middle']
    body = f'''<div class="head"><div class="wrap"><p class="path"><a href="{up}index.html">विषय</a> / <a href="{up}themes/{t["theme"]["slug"]}/">{esc(t["theme"]["hi"])}</a></p><h1>{esc(t["problem"])}</h1><p class="mantra big">{esc(t["mantra"])}</p></div></div>
<article class="wrap"><p class="lead">{esc(t["intro"])}</p><p>{esc(answer)}</p>{table}{middle}{faq_html}{kit(t["files"], up, dirs)}{related(t, topics, up)}</article>'''
    url = BASE + f'topics/{t["dir"]}/'
    schema = ld({'@context': 'https://schema.org', '@type': 'Article', 'headline': t['problem'], 'about': [t['mantra'], t['story']], 'inLanguage': 'hi', 'datePublished': TODAY, 'dateModified': TODAY, 'mainEntityOfPage': url, 'image': BASE + 'assets/social.png', 'author': {'@type': 'Organization', 'name': 'Sankat Nivaran'}, 'publisher': {'@type': 'Organization', 'name': 'Sankat Nivaran'}}) + faq_ld + crumbs([('संकट निवारण', ''), (t['theme']['hi'], f'themes/{t["theme"]["slug"]}/'), (t['problem'], f'topics/{t["dir"]}/')])
    return page(path, f'{t["problem"]} {t["story"]} | संकट निवारण', f'{t["problem"]} {t["mantra"]} का अर्थ, और {t["story"]} की कथा, स्रोत के साथ।', body, schema)


def normal_topics():
    with open(os.path.join(BRAND, 'website/content/topics.json'), encoding='utf-8') as handle:
        raw = json.load(handle)
    names = [('कथा की स्क्रिप्ट', 'story/story-script.md'), ('गीत का प्रॉम्प्ट और बोल', 'music/song-single.md'), ('भजन वीडियो के दृश्य', 'video/song-scene-prompts.md'), ('कथा वीडियो के दृश्य', 'video/shot-prompts.md'), ('थंबनेल', 'thumbnail/thumbnail.md'), ('शीर्षक, विवरण, टैग और कैप्शन', 'seo/upload-details.md'), ('स्रोत और जाँच', 'references.md')]
    out = []
    for t in raw:
        src = t['src']
        flat = {**t, 'mantra': t['deity']['mantra'], 'meaning_text': t['deity']['meaning'] + '।', 'src_text': src['hi'], 'source_note': STATUS[src['kind']].format(src=src['hi']), 'intro': t['person'], 'full': False}
        link = f'<p class="source"><a href="{esc(src["url"])}">स्रोत का अंग्रेज़ी अनुवाद देखिए</a></p>' if src['url'] else ''
        out.append({**flat, 'middle': draft_story(flat) + link, 'files': [(n, f'sankat-nivaran/projects/{t["dir"]}/{f}') for n, f in names]})
    return out


FILE_NAMES = {'script.md': 'पूरी स्क्रिप्ट', 'story-script.md': 'कथा की स्क्रिप्ट', 'song-single.md': 'गीत का प्रॉम्प्ट और बोल', 'song-scene-prompts.md': 'भजन वीडियो के दृश्य', 'scene-prompts.md': 'वीडियो के दृश्य', 'shot-prompts.md': 'कथा वीडियो के दृश्य', 'episode.md': 'पूरा एपिसोड', 'mantra-script.md': 'लंबी मंत्र स्क्रिप्ट', 'upload-details.md': 'शीर्षक, विवरण, थंबनेल, टैग और कैप्शन'}


def full_topics():
    out = []
    for t in FIRST_SEVEN:
        folder = f'sankat-nivaran/videos/{t["dir"]}/'
        files = [(n, folder + f) for f, n in FILE_NAMES.items() if os.path.exists(os.path.join(REPO, folder + f))]
        middle = f'<section><h2>{esc(t["hook"])}</h2><p>इसका पूरा उत्तर नीचे की स्क्रिप्ट में है, समय और दृश्यों के साथ।</p></section><p class="source"><a href="../../references/">इस विषय के सभी स्रोत देखिए</a></p>'
        out.append({**t, 'theme': FULL, 'kw': t['problem'], 'meaning_text': t['meaning'], 'src_text': t['src'], 'source_note': f'स्रोत: {t["src"]}। पूरी सूची और जाँच की स्थिति स्रोत पृष्ठ पर है।', 'intro': t['text'], 'full': True, 'next': False, 'middle': middle, 'files': files})
    return out


def theme_groups(topics):
    groups = {}
    for t in topics:
        groups.setdefault(t['theme']['slug'], []).append(t)
    return groups


def home(topics):
    groups = theme_groups(topics)
    chips = '<button type="button" class="chip" data-f="" aria-pressed="true">सब</button>' + ''.join(f'<button type="button" class="chip" data-f="{s}" aria-pressed="false">{esc(g[0]["theme"]["hi"])}</button>' for s, g in groups.items())
    listing = ''.join(f'<section class="group" data-g="{s}"><h3><a href="themes/{s}/">{esc(g[0]["theme"]["hi"])}</a> <small>{len(g)}</small></h3><ul class="rows">{"".join(row(t, "") for t in g)}</ul></section>' for s, g in groups.items())
    upcoming = ''.join(row(t, '') for t in topics if t['next'])
    faq = [('यहाँ क्या मिलेगा?', f'{len(topics)} जीवन के सवाल। हर सवाल के साथ एक मंत्र, उसका अर्थ, एक कथा और उसका स्रोत।'), ('क्या वीडियो बन चुके हैं?', 'अभी नहीं। स्क्रिप्ट, गीत के बोल और चित्रों के प्रॉम्प्ट तैयार हैं। वीडियो एक-एक करके बनेंगे।'), ('क्या सभी कथाएँ शास्त्र से हैं?', 'नहीं। कुछ शास्त्र से हैं, कुछ परंपरा से, और कुछ लोककथाएँ हैं। हर पृष्ठ पर यह साफ़ लिखा है।'), ('क्या मंत्र से समस्या पक्की हल होगी?', 'हम कोई गारंटी नहीं देते। बीमारी में डॉक्टर, और ख़तरे में मदद, पहले लीजिए।')]
    faq_html, faq_ld = faq_block(faq)
    body = f'''<div class="hero"><div class="scene" aria-hidden="true"><img src="assets/symbol.svg" alt="" width="420" height="420"></div><div class="wrap"><h1>संकट <b>निवारण</b></h1><p class="tag">{TAGLINE}</p><p>आज मन में क्या है? अपना सवाल खोजिए। हर सवाल के साथ एक मंत्र, और उसके पीछे की कथा।</p><form role="search" class="find" action="#topics"><label for="q">अपना सवाल लिखिए</label><input id="q" type="search" placeholder="जैसे डर, नौकरी, माँ, हनुमान" autocomplete="off"></form></div></div>
<section class="wrap" id="topics"><h2>{len(topics)} सवाल, {len(topics)} कथाएँ</h2><div class="chips" role="group" aria-label="विषय चुनिए">{chips}</div><p id="count" role="status"></p>{listing}</section>
<section class="band"><div class="wrap"><h2>आगे कौन से वीडियो बनेंगे?</h2><p>हर विषय-समूह से एक।</p><ul class="rows">{upcoming}</ul></div></section>
<section class="wrap"><h2>हर विषय कैसे बनता है?</h2><ol class="steps"><li><b>सवाल</b> एक आम इंसान की असली उलझन से शुरुआत।</li><li><b>मंत्र</b> एक सरल नाम-मंत्र, अर्थ और उच्चारण के साथ।</li><li><b>कथा</b> शास्त्र, परंपरा या लोककथा, अपने नाम के साथ।</li><li><b>छोटा कदम</b> आज करने लायक एक काम।</li></ol></section>
<div class="wrap">{faq_html}</div>'''
    site = ld(ORG) + ld({'@context': 'https://schema.org', '@type': 'WebSite', 'name': 'Sankat Nivaran', 'url': BASE, 'inLanguage': 'hi'}) + faq_ld
    return page('index.html', 'संकट निवारण | हर संकट के लिए मंत्र और कथा', f'{len(topics)} जीवन के सवाल, हर एक के साथ मंत्र, अर्थ और कथा। स्रोत साफ़ लिखे हैं।', body, site)


def theme_page(slug, group):
    th = group[0]['theme']
    body = f'<div class="head"><div class="wrap"><p class="path"><a href="../../index.html">विषय</a></p><h1>{esc(th["hi"])}</h1></div></div><div class="wrap"><p class="lead">इस समूह में {len(group)} सवाल हैं। हर एक के साथ एक मंत्र, उसका अर्थ और एक कथा है।</p><ul class="rows">{"".join(row(t, "../../") for t in group)}</ul></div>'
    return page(f'themes/{slug}/index.html', f'{th["hi"]}: मंत्र और कथाएँ | संकट निवारण', f'{th["hi"]} से जुड़े {len(group)} सवाल, हर एक के साथ मंत्र और कथा।', body, crumbs([('संकट निवारण', ''), (th['hi'], f'themes/{slug}/')]))


def doc_page(slug, src, name, about, dirs):
    text = re.sub(r'\A# .*\n', '', read(src))
    body = f'<div class="head"><div class="wrap"><p class="path"><a href="../index.html">Home</a></p><h1>{esc(name)}</h1></div></div><article class="wrap doc"><p class="lead">{esc(about)}</p>{render(text, linker(src, "../", dirs))}</article>'
    return page(f'{slug}/index.html', f'{name} | Sankat Nivaran', about, body, crumbs([('Sankat Nivaran', ''), (name, f'{slug}/')]), 'en')


def extras(urls, topics):
    write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>\n' for u in urls) + '</urlset>\n')
    write('robots.txt', f'User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n')
    write('.nojekyll', '')
    write('llms.txt', f'# Sankat Nivaran\n\n> Hindi devotional project: {len(topics)} everyday problems, each with a suggested mantra, a story and its source. No result is promised.\n\n' + ''.join(f'- [{n}]({BASE}{s}/): {a}\n' for s, _, n, a in DOCS) + '\n## Topics\n\n' + ''.join(f'- [{t["problem"]}]({BASE}topics/{t["dir"]}/): {t["story"]}\n' for t in topics))
    page('404.html', 'पृष्ठ नहीं मिला | संकट निवारण', 'यह पृष्ठ नहीं मिला।', f'<div class="wrap missing"><h1>यह पृष्ठ नहीं मिला</h1><p><a href="{BASE}">मुख्य पृष्ठ पर जाइए</a></p></div>')
    page_404 = os.path.join(OUT, '404.html')
    with open(page_404, encoding='utf-8') as handle:
        text = handle.read()
    text = re.sub(r'(href|src)="(?!https?:|#)', rf'\1="{BASE}', text)
    with open(page_404, 'w', encoding='utf-8', newline='\n') as handle:
        handle.write(text)


def assets():
    os.makedirs(os.path.join(OUT, 'assets'), exist_ok=True)
    for name in ('site.css', 'site.js'):
        shutil.copy(os.path.join(HERE, name), os.path.join(OUT, 'assets', name))
    for src, name in (('symbol.svg', 'symbol.svg'), ('profile.png', 'profile.png'), ('banner.png', 'social.png')):
        shutil.copy(os.path.join(BRAND, 'logo', src), os.path.join(OUT, 'assets', name))


def main():
    topics = full_topics() + normal_topics()
    dirs = {t['dir'] for t in topics}
    assets()
    urls = [home(topics)]
    urls += [theme_page(slug, group) for slug, group in theme_groups(topics).items()]
    urls += [doc_page(*doc, dirs) for doc in DOCS]
    urls += [topic_page(t, topics, dirs) for t in topics]
    extras(urls, topics)
    print(len(urls), 'pages written to', OUT)


if __name__ == '__main__':
    main()
