#!/usr/bin/env python3
"""Скачивает обложки материалов для страниц экспертов.

Читает data/experts_pages.json (его готовит tools/export_experts_prototype.py в папке nen-archive-tags),
берет og:image со страницы каждого материала на n-e-n.ru, кладет в img/m/ и записывает
data/expert_covers.json: адрес материала → {img, lead}. Уже скачанное не трогает.

Запуск: python3 tools/fetch_expert_covers.py
"""
import io, json, os, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_data import ROOT, get, meta, slug_of

OUT = os.path.join(ROOT, 'data', 'expert_covers.json')
W = 800  # колонка плитки 400, вдвое больше для плотных экранов


def cover(url):
    s = slug_of(url)
    rel = f'img/m/{s[:60]}.jpg'
    path = os.path.join(ROOT, rel)
    page = get(url)
    lead = meta(page, 'og:description') or meta(page, 'description') or ''
    if os.path.exists(path):
        return url, {'img': rel, 'lead': lead}
    og = meta(page, 'og:image')
    if not og:
        return url, {'img': None, 'lead': lead}
    try:
        im = Image.open(io.BytesIO(get(og if og.startswith('http') else 'https://n-e-n.ru' + og, binary=True))).convert('RGB')
    except Exception:
        return url, {'img': None, 'lead': lead}
    if im.width > W:
        im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)
    im.save(path, 'JPEG', quality=80, optimize=True)
    return url, {'img': rel, 'lead': lead}


def main():
    pages = json.load(open(os.path.join(ROOT, 'data', 'experts_pages.json'), encoding='utf-8'))
    done = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {}
    urls = sorted({m['url'] for e in pages for m in e['items']} - {u for u, v in done.items() if v.get('img')})
    print('материалов без обложки:', len(urls))
    with ThreadPoolExecutor(6) as ex:
        for url, v in ex.map(cover, urls):
            done[url] = v
            if not v['img']:
                print('  нет картинки:', url)
    json.dump(done, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
    print('обложек:', sum(1 for v in done.values() if v.get('img')), 'из', len(done))


if __name__ == '__main__':
    main()
