#!/usr/bin/env python3
"""Собирает живые данные с n-e-n.ru и из архива для тестового сайта редизайна.

Запуск: python3 tools/fetch_data.py
Результат: data/site.json и картинки в img/m, img/e.
"""
import ast, gzip, html, io, json, os, re, subprocess, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCHIVE = os.path.expanduser('~/Documents/Claude/nen-redesign/data/archive.jsonl.gz')
SITE = 'https://n-e-n.ru'
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/126 Safari/537.36'
SKIP_TAGS = {'родители', 'общество', 'она', 'база', 'реклама', 'классики'}


def get(url, binary=False):
    r = subprocess.run(['curl', '-sL', '--compressed', '-m', '25', '-A', UA, url], capture_output=True)
    return r.stdout if binary else r.stdout.decode('utf-8', 'ignore')


def meta(page, name):
    m = re.search(r'<meta[^>]*(?:property|name)="' + name + r'"[^>]*content="([^"]*)"', page) or \
        re.search(r'<meta[^>]*content="([^"]*)"[^>]*(?:property|name)="' + name + '"', page)
    return html.unescape(m.group(1)).strip() if m else None


def save_img(url, sub, name, square=False, crop_circle=False):
    """Скачивает картинку, приводит к JPEG, возвращает путь относительно сайта."""
    if url.startswith('/'):
        url = SITE + url
    out = os.path.join(ROOT, 'img', sub, name + '.jpg')
    rel = f'img/{sub}/{name}.jpg'
    if os.path.exists(out):
        return rel
    data = get(url, binary=True)
    try:
        im = Image.open(io.BytesIO(data)).convert('RGB')
    except Exception:
        return None
    if crop_circle:
        w, h = im.size
        corner = im.getpixel((2, 2))
        if min(corner) > 235:  # круг запечен в файл: берем вписанный квадрат
            s = int(min(w, h) * 0.70)
            ox, oy = (w - s) // 2, (h - s) // 2
            im = im.crop((ox, oy, ox + s, oy + s))
    if square:
        w, h = im.size
        s = min(w, h)
        im = im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s)).resize((480, 480), Image.LANCZOS)
    if im.width > 1200:
        im = im.resize((1200, int(im.height * 1200 / im.width)), Image.LANCZOS)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im.save(out, 'JPEG', quality=84, optimize=True)
    return rel


def as_list(v):
    if isinstance(v, list):
        return v
    if isinstance(v, str) and v.startswith('['):
        try:
            return ast.literal_eval(v)
        except Exception:
            return []
    return []


def clean(t):
    return html.unescape(t or '').replace('\xa0', ' ').strip()


def slug_of(url):
    return url.strip('/').split('/')[-1]


def pick_tag(tags, category):
    for t in tags or []:
        if t.lower() not in SKIP_TAGS:
            return t.lower()
    return (category or 'нэн').strip().lower()


def main():
    print('архив…')
    arch = {}
    teens = []
    article = None
    with gzip.open(ARCHIVE, 'rt', encoding='utf-8') as f:
        for line in f:
            d = json.loads(line)
            u = (d.get('url') or '').rstrip('/')
            if not u:
                continue
            d['tags'] = as_list(d.get('tags'))
            imgs = as_list(d.get('images'))
            first = imgs[0].get('url') if imgs and isinstance(imgs[0], dict) else None
            arch[slug_of(u)] = {k: d.get(k) for k in ('title', 'lead', 'tags', 'category', 'author', 'published_at')}
            arch[slug_of(u)]['first_img'] = first
            tags = d.get('tags') or []
            if any(t.lower() == 'подростки' for t in tags) and d.get('lead'):
                teens.append((d.get('published_at') or '', slug_of(u)))
            if d.get('title') and 'Материнство в три часа ночи' in clean(d['title']):
                article = d

    home_html = get(SITE + '/')
    body = home_html[home_html.find('</header>'):home_html.rfind('<footer')]
    cards = re.findall(r'<a[^>]*class="image"[^>]*href="(/[^"]+/)"[^>]*>\s*<img[^>]*src="(/images/[^"]+)"[^>]*alt="([^"]*)"', body)
    print('главная:', len(cards))

    def material(url, img, title=None):
        s = slug_of(url)
        a = arch.get(s, {})
        lead, tags, cat = a.get('lead'), a.get('tags'), a.get('category')
        date = a.get('published_at')
        if not img and a.get('first_img'):
            m0 = re.search(r'/images/(\d{4}-\d\d-\d\d)/([0-9a-f]+)_', a['first_img'])
            img = f'/images/{m0.group(1)}/{m0.group(2)}_596x400.jpg' if m0 else a['first_img']
            if get(SITE + img if img.startswith('/') else img, binary=True)[:3] != b'\xff\xd8\xff':
                img = a['first_img']
        if not lead or not title or not tags:
            page = get(SITE + '/' + s + '/')
            lead = lead or meta(page, 'og:description') or meta(page, 'description') or ''
            title = title or meta(page, 'og:title') or a.get('title') or s
            if not tags:
                art_part = page[page.find('</header>'):]
                tags = [html.unescape(t).strip() for t in re.findall(r'href="/tag/\d+/[^"]*"[^>]*>\s*([^<]{2,40})<', art_part)]
                tags = [t for t in tags if t.upper() != t]
                c = re.search(r'href="/category/[^"]*"[^>]*>\s*([А-ЯЁ][а-яё&A-Z ]{2,30}?)\s*<', art_part)
                cat = cat or (c.group(1).strip() if c else '')
            if not img:
                og = meta(page, 'og:image')
                if og:
                    m = re.search(r'/images/(\d{4}-\d\d-\d\d)/([0-9a-f]+)_', og)
                    img = og
                    if m:
                        cand = f'/images/{m.group(1)}/{m.group(2)}_596x400.jpg'
                        test = get(SITE + cand, binary=True)
                        if test[:3] == b'\xff\xd8\xff':
                            img = cand
        pic = save_img(img, 'm', s[:60]) if img else None
        return {'slug': s, 'url': SITE + '/' + s + '/', 'title': clean(title), 'lead': clean(lead),
                'tag': pick_tag(tags, cat), 'category': (cat or '').strip(), 'date': (date or '')[:10], 'img': pic}

    seen, home = set(), []
    for url, img, alt in cards:
        s = slug_of(url)
        if s in seen:
            continue
        seen.add(s)
        home.append(material(url, img, html.unescape(alt)))
    home = [m for m in home if m['img']]

    print('тема «Подростки»…')
    teens.sort(reverse=True)
    tag_items = []
    for _, s in teens[:24]:
        if s in seen:
            continue
        m = material('/' + s + '/', None, arch[s]['title'])
        if m['img']:
            m['tag'] = 'подростки'
            tag_items.append(m)
        if len(tag_items) == 18:
            break

    print('автор…')
    au = get(SITE + '/user/233-anastasia-hacaturova/')
    au_body = au[au.find('</header>'):au.rfind('<footer')]
    au_cards = re.findall(r'<a[^>]*class="image"[^>]*href="(/[^"]+/)"[^>]*>\s*<img[^>]*src="(/images/[^"]+)"[^>]*alt="([^"]*)"', au_body)
    author_items, aseen = [], set()
    for url, img, alt in au_cards:
        s = slug_of(url)
        if s in aseen:
            continue
        aseen.add(s)
        m = material(url, img, html.unescape(alt))
        if m['img']:
            author_items.append(m)
    author_items = author_items[:18]

    print('эксперты…')
    ex_html = get(SITE + '/eksperty/')
    experts = []
    for art in re.findall(r'<article class="nen-expert-card"[\s\S]*?</article>', ex_html):
        name = re.search(r'nen-expert-card__name"><a href="([^"]+)">([^<]+)</a>', art)
        role = re.search(r'nen-expert-card__role">([^<]*)<', art)
        img = re.search(r'<img src="([^"]+)"', art)
        cnt = re.search(r'Материалы НЭН</span>\s*<b>(\d+)</b>', art)
        if not name:
            continue
        s = slug_of(name.group(1))
        pic = save_img(img.group(1), 'e', s, square=True, crop_circle=True) if img else None
        experts.append({'slug': s, 'name': html.unescape(name.group(2)).strip(), 'role': html.unescape(role.group(1)).strip() if role else '',
                        'nen': 'nen-expert-badge--dark' in art, 'club': 'nen-expert-badge--blue' in art,
                        'count': int(cnt.group(1)) if cnt else 0, 'img': pic})
    print('  ', len(experts))

    print('страница эксперта…')
    ep = get(SITE + '/eksperty/anastasiya-lebedeva/')
    ep_body = ep[ep.find('</header>'):ep.rfind('<footer')]
    ep_cards = re.findall(r'<a[^>]*href="(/[a-z0-9\-]+/)"[^>]*>\s*<img[^>]*src="(/images/[^"]+)"[^>]*alt="([^"]*)"', ep_body)
    expert_items, eseen = [], set()
    for url, img, alt in ep_cards:
        s = slug_of(url)
        if s in eseen or s == 'eksperty':
            continue
        eseen.add(s)
        m = material(url, img, html.unescape(alt) or None)
        if m['img']:
            expert_items.append(m)
    if not expert_items:  # запасной вариант: ссылки без картинок
        for url in re.findall(r'<a[^>]*href="(/[a-z0-9\-]{12,}/)"', ep_body):
            s = slug_of(url)
            if s in eseen:
                continue
            eseen.add(s)
            m = material(url, None, None)
            if m['img']:
                expert_items.append(m)
            if len(expert_items) == 9:
                break
    bio = meta(ep, 'og:description') or meta(ep, 'description') or ''
    print('  материалов:', len(expert_items))

    print('статья…')
    art = None
    if article:
        s = slug_of(article['url'])
        page = get(SITE + '/' + s + '/')
        og = arch[s].get('first_img') or meta(page, 'og:image')
        cover = save_img(og, 'm', s[:60] + '-cover') if og else None
        art = {'slug': s, 'url': SITE + '/' + s + '/', 'title': clean(article['title']).strip('«»'), 'lead': clean(article.get('lead')),
               'tags': [t.lower() for t in (article.get('tags') or []) if t.lower() not in SKIP_TAGS][:3],
               'author': article.get('author') or '', 'date': (article.get('published_at') or '')[:10],
               'html': article.get('content_html') or '', 'text': article.get('text') or '', 'cover': cover}

    out = {'home': home, 'tag': tag_items, 'author': author_items, 'experts': experts,
           'expert': {'slug': 'anastasiya-lebedeva', 'bio': bio, 'items': expert_items[:9]}, 'article': art}
    os.makedirs(os.path.join(ROOT, 'data'), exist_ok=True)
    json.dump(out, open(os.path.join(ROOT, 'data', 'site.json'), 'w'), ensure_ascii=False, indent=1)
    print('готово:', {k: (len(v) if isinstance(v, list) else 'ok') for k, v in out.items()})


if __name__ == '__main__':
    main()
