"""Checks the built site: links, titles, descriptions, headings and schema."""
import html
import json
import os
import re
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
OUT = os.path.join(REPO, 'docs')
BLOB = 'https://github.com/sanamsitoula/sankat-nivaran/blob/main/'


def check_page(path, text, problems):
    folder = os.path.dirname(path)
    body = re.sub(r'(?s)<script.*?</script>', '', text)
    for url in set(re.findall(r'(?:href|src)="([^"]+)"', body)):
        url = html.unescape(url)
        if url.startswith(BLOB):
            target = os.path.join(REPO, url[len(BLOB):])
        elif re.match(r'[a-z]+:|#', url):
            continue
        else:
            target = os.path.join(folder, url.split('#')[0])
            if url.split('#')[0].endswith('/'):
                target = os.path.join(target, 'index.html')
        if not os.path.exists(target):
            problems.append((path, 'broken link', url))
    if len(re.findall('<h1', body)) != 1:
        problems.append((path, 'h1 count', ''))
    schemas = re.findall(r'(?s)<script type="application/ld\+json">(.*?)</script>', text)
    for block in schemas:
        json.loads(block)
    if '**' in re.sub(r'(?s)<pre>.*?</pre>', '', body):
        problems.append((path, 'raw markdown left', ''))
    for tag in ('details', 'table', 'ul', 'section', 'div'):
        if len(re.findall(f'<{tag}[ >]', body)) != body.count(f'</{tag}>'):
            problems.append((path, 'unbalanced', tag))


def main():
    problems, titles, descriptions, sizes = [], Counter(), Counter(), []
    for folder, _, files in os.walk(OUT):
        for name in files:
            if not name.endswith('.html'):
                continue
            path = os.path.join(folder, name)
            with open(path, encoding='utf-8') as handle:
                text = handle.read()
            check_page(path, text, problems)
            titles[re.search('<title>(.*?)</title>', text).group(1)] += 1
            descriptions[re.search('name="description" content="(.*?)"', text).group(1)] += 1
            sizes.append((len(text.encode()), path))
    for kind, counter in (('title', titles), ('description', descriptions)):
        problems += [('all', 'repeated ' + kind, k) for k, n in counter.items() if n > 1]
    for problem in problems[:40]:
        print(*problem)
    print(len(sizes), 'pages,', len(problems), 'problems, largest', max(sizes)[0] // 1024, 'KB')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
