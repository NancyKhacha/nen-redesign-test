#!/usr/bin/env python3
"""Готовит иконки соцсетей, маскота, фото автора и обложки проектов.

Запуск: python3 tools/prepare_assets.py <папка с исходниками>
"""
import json, os, re, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SP = sys.argv[1]
os.makedirs(os.path.join(ROOT, 'assets', 'img'), exist_ok=True)

s = open(os.path.join(SP, 'soc1.svg'), encoding='utf-8').read()
out = {}
for m in re.finditer(r'<symbol([^>]*)>([\s\S]*?)</symbol>', s):
    key = re.search(r'id="soc-([^"]+)"', m.group(1)).group(1)
    vb = re.search(r'viewBox="([^"]+)"', m.group(1)).group(1)
    body = re.sub(r'\s+', ' ', m.group(2)).strip()
    body = re.sub(r'fill="#[0-9A-Fa-f]{6}"', 'fill="currentColor"', body)
    body = re.sub(r' id="[^"]*"', '', body)
    out[key] = [vb, body]
json.dump(out, open(os.path.join(ROOT, 'data', 'socials.json'), 'w'), ensure_ascii=False)
print('соцсети:', list(out))

pics = [('op/hero.webp', 'mama-run.png'), ('op/car.webp', 'mama-car.png'), ('op/mama-athens.webp', 'mama-heart.png'),
        ('op/forgot.png', 'mama-forgot.png'), ('op/confused.png', 'mama-confused.png')]
for src, dst in pics:
    im = Image.open(os.path.join(SP, src)).convert('RGBA')
    im.save(os.path.join(ROOT, 'assets', 'img', dst), optimize=True)
    print(dst, im.size)

Image.open(os.path.join(SP, 'up', 'photo.jpg')).convert('RGB').save(os.path.join(ROOT, 'assets', 'img', 'anastasia.jpg'), quality=88)
for k in ['podcast', 'game', 'kino', 'nasilie']:
    Image.open(os.path.join(SP, 'sp', k + '.img')).convert('RGB').save(os.path.join(ROOT, 'assets', 'img', 'p-' + k + '.jpg'), quality=86)
print('готово')
