"""A small Markdown to HTML converter for this project's own files."""
import html
import re


def inline(text, link):
    codes = []

    def keep(match):
        codes.append('<code>' + html.escape(match.group(1)) + '</code>')
        return f'\x00{len(codes) - 1}\x00'

    text = re.sub(r'`([^`]+)`', keep, text)
    text = html.escape(text, quote=False).replace('&lt;br&gt;', '<br>')
    text = re.sub(r'!\[([^\]]*)\]\([^)]+\)', r'\1', text)
    text = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', lambda m: f'<a href="{html.escape(link(html.unescape(m.group(2))))}">{m.group(1)}</a>', text)
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'(?<!\*)\*([^*\n]+)\*(?!\*)', r'<em>\1</em>', text)
    return re.sub(r'\x00(\d+)\x00', lambda m: codes[int(m.group(1))], text)


def cells(row):
    return [c.strip() for c in row.strip().strip('|').split('|')]


def table(rows, link):
    head = ''.join(f'<th scope="col">{inline(c, link)}</th>' for c in cells(rows[0]))
    body = ''.join('<tr>' + ''.join(f'<td>{inline(c, link)}</td>' for c in cells(r)) + '</tr>' for r in rows[2:])
    return f'<div class="scroll" tabindex="0"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def fence(lines, start):
    end = start + 1
    while end < len(lines) and not lines[end].startswith('```'):
        end += 1
    return copy_box('\n'.join(lines[start + 1:end])), end + 1


def copy_box(text):
    return f'<div class="copybox"><button type="button" class="copy">कॉपी करें</button><pre>{html.escape(text)}</pre></div>'


def item(text, link):
    box = re.match(r'\[([ xX])\] (.*)', text, re.S)
    return ('☐ ' if box.group(1) == ' ' else '☑ ') + inline(box.group(2), link) if box else inline(text, link)


def render(source, link=lambda url: url, shift=0):
    """Convert text; `shift` lowers every heading by that many levels."""
    lines, out, i = source.split('\n'), [], 0
    while i < len(lines):
        line = lines[i]
        heading = re.match(r'(#{1,6}) (.*)', line)
        if not line.strip():
            i += 1
        elif line.startswith('```'):
            block, i = fence(lines, i)
            out.append(block)
        elif heading:
            level = min(6, len(heading.group(1)) + shift)
            out.append(f'<h{level}>{inline(heading.group(2), link)}</h{level}>')
            i += 1
        elif line.startswith('|') and i + 1 < len(lines) and re.match(r'\|[\s:|-]+$', lines[i + 1]):
            end = i
            while end < len(lines) and lines[end].startswith('|'):
                end += 1
            out.append(table(lines[i:end], link))
            i = end
        elif re.match(r'\s*([-*]|\d+\.) ', line):
            tag, items = ('ol' if re.match(r'\s*\d', line) else 'ul'), []
            while i < len(lines) and (re.match(r'\s*([-*]|\d+\.) ', lines[i]) or (lines[i].startswith('  ') and lines[i].strip())):
                if re.match(r'\s*([-*]|\d+\.) ', lines[i]):
                    items.append(re.sub(r'^\s*([-*]|\d+\.) ', '', lines[i]))
                else:
                    items[-1] += ' ' + lines[i].strip()
                i += 1
            out.append(f'<{tag}>' + ''.join(f'<li>{item(x, link)}</li>' for x in items) + f'</{tag}>')
        elif line.startswith('>'):
            out.append(f'<blockquote>{inline(line.lstrip("> "), link)}</blockquote>')
            i += 1
        else:
            end = i
            while end < len(lines) and lines[end].strip() and not re.match(r'(#{1,6} |```|\||>|\s*([-*]|\d+\.) )', lines[end]):
                end += 1
            end = max(end, i + 1)
            out.append('<p>' + inline(' '.join(lines[i:end]), link) + '</p>')
            i = end
    return '\n'.join(out)
