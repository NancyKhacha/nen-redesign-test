#!/usr/bin/env python3
"""Собирает тестовый сайт редизайна НЭН из data/site.json.

Запуск: python3 tools/build.py
Страницы пишутся в корень папки сайта.
"""
import hashlib, html, json, os, re
from bs4 import BeautifulSoup

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(ROOT, 'data', 'site.json'), encoding='utf-8'))
E = html.escape


def ver(path):
    # Метка версии в адресе стилей и скрипта: первые восемь знаков хеша файла. GitHub Pages разрешает браузеру
    # десять минут держать старый файл; с меткой новая страница всегда берет новые стили, а не старые из кеша.
    return hashlib.md5(open(os.path.join(ROOT, path), 'rb').read()).hexdigest()[:8]


CSS_V, JS_V = ver('assets/site.css'), ver('assets/site.js')
# Страницы экспертов (08.12): тексты и материалы готовит nen-archive-tags/tools/export_experts_prototype.py,
# обложки материалов качает tools/fetch_expert_covers.py.
P = {e['slug']: e for e in json.load(open(os.path.join(ROOT, 'data', 'experts_pages.json'), encoding='utf-8'))}
COVERS = json.load(open(os.path.join(ROOT, 'data', 'expert_covers.json'), encoding='utf-8'))
REAL = 'https://n-e-n.ru'


def expert_href(slug):
    return f'eksperty/{slug}/' if slug in P else 'eksperty.html'

THEMES = ['Беременность', 'Роды', 'Малыши', 'Дети и школа', 'Подростки', 'Психология', 'Отношения', 'Тело и секс', 'Истории', 'Книги и кино', 'Тесты']
AGES = ['0–6 мес', '7–12 мес', '1–2 года', '2–3 года', '3–6 лет', '7–10 лет', 'Подростки']
PRODUCTS = ['Школа', 'Приложение', 'Клуб']
PROJECTS_MENU = ['Подкаст «Не для детей!»', 'Генератор имен', 'Помоги маме', 'Игра для родителей', 'Нытошная', 'Раскраски', 'Хватит бить детей']
SCHOOL = 'https://n-e-n.ru/school/'
APP = 'https://n-e-n.ru/parentsapp/'
CLUB = 'https://club.n-e-n.ru/'
QUIZ = 'https://n-e-n.ru/quizes/'
EXT = ' target="_blank" rel="noopener"'
PRODUCT_URL = {'Школа': SCHOOL, 'Приложение': APP, 'Клуб': CLUB}
PROMO_URL = {'': SCHOOL, 'lilac': 'https://n-e-n.ru/imena/', 'deep': APP}
MONTHS = ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня', 'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря']

# ---------- иконки ----------
def svg(body, vb='0 0 24 24', cls='icon'):
    return f'<svg class="{cls}" viewBox="{vb}" fill="none" aria-hidden="true">{body}</svg>'

S = 'stroke="currentColor" stroke-width="1.5"'
SR = S + ' stroke-linecap="round" stroke-linejoin="round"'
ICON = {
    'search': svg(f'<circle cx="11.5" cy="11.5" r="9.5" {S}/><path d="M18.5 18.5L22 22" {SR}/>'),
    'burger': svg(f'<path d="M20 7H4M20 12H4M20 17H4" {SR}/>', cls='icon i-burger'),
    'close': svg(f'<path d="M6 6L18 18M18 6L6 18" {SR}/>', cls='icon i-close'),
    'user': svg(f'<circle cx="12" cy="9" r="3" {S}/><circle cx="12" cy="12" r="10" {S}/><path d="M17.96 20C17.81 17.1 16.92 15 11.99 15C7.07 15 6.18 17.1 6.03 20" {SR}/>'),
    'school': svg(f'<path d="M3.09 10.36L9.78 13.5C11.2 14.16 12.79 14.16 14.21 13.5L20.9 10.36C22.36 9.68 22.36 7.31 20.9 6.63L14.21 3.49C12.79 2.83 11.2 2.83 9.78 3.49L3.09 6.63C1.63 7.31 1.63 9.68 3.09 10.36Z" {S}/><path d="M2 8.5V14" {SR}/><path d="M19 11.5V16.62C19 17.63 18.49 18.57 17.61 19.06C16.14 19.87 13.79 21 12 21C10.2 21 7.85 19.87 6.38 19.06C5.5 18.57 5 17.63 5 16.62V11.5" {SR}/>'),
    'home': svg(f'<path d="M7.88 3.86L5.88 5.1C3.98 6.28 3.03 6.87 2.51 7.82C2 8.77 2 9.91 2 12.2V13.72C2 17.62 2 19.57 3.17 20.78C4.34 22 6.22 22 10 22H14C17.77 22 19.65 22 20.82 20.78C22 19.57 22 17.62 22 13.72V12.2C22 9.91 22 8.77 21.48 7.82C20.96 6.87 20.01 6.28 18.11 5.1L16.11 3.86C14.11 2.62 13.1 2 12 2C10.89 2 9.88 2.62 7.88 3.86Z" {S}/><path d="M9 16C9.85 16.63 10.88 17 12 17C13.11 17 14.14 16.63 15 16" {SR}/>', cls='icon line'),
    'home_bold': svg('<path fill-rule="evenodd" clip-rule="evenodd" d="M2.51 7.82C2 8.77 2 9.91 2 12.2V13.72C2 17.62 2 19.57 3.17 20.78C4.34 22 6.22 22 10 22H14C17.77 22 19.65 22 20.82 20.78C22 19.57 22 17.62 22 13.72V12.2C22 9.91 22 8.77 21.48 7.82C20.96 6.87 20.01 6.28 18.11 5.1L16.11 3.86C14.11 2.62 13.1 2 12 2C10.89 2 9.88 2.62 7.88 3.86L5.88 5.1C3.98 6.28 3.03 6.87 2.51 7.82ZM9.44 15.39C9.11 15.15 8.64 15.22 8.39 15.55C8.15 15.88 8.22 16.35 8.55 16.6C9.52 17.32 10.71 17.75 12 17.75C13.28 17.75 14.47 17.32 15.44 16.6C15.77 16.35 15.84 15.88 15.6 15.55C15.35 15.22 14.88 15.15 14.55 15.39C13.82 15.93 12.94 16.25 12 16.25C11.05 16.25 10.17 15.93 9.44 15.39Z" fill="currentColor"/>', cls='icon bold'),
    'game': svg(f'<path d="M10.66 5.13L10.16 4.77C9.44 4.27 8.59 4 7.71 4H7.1C6.69 4 6.29 4.02 5.9 4.16C3.52 5 1.88 8.09 2 15.1C2.02 16.51 2.36 18.07 3.63 18.68C4.03 18.87 4.49 19 5.02 19C5.66 19 6.16 18.81 6.55 18.56C7.47 17.96 8.14 16.96 9.11 16.46C9.69 16.15 10.34 16 11 16H12.99C13.65 16 14.3 16.15 14.88 16.46C15.85 16.96 16.52 17.96 17.44 18.56C17.83 18.81 18.33 19 18.97 19C19.5 19 19.96 18.87 20.36 18.68C21.63 18.07 21.97 16.51 21.99 15.1C22.11 8.09 20.47 5 18.09 4.16C17.7 4.02 17.3 4 16.89 4H16.28C15.4 4 14.55 4.27 13.83 4.77L13.33 5.13C12.94 5.41 12.47 5.55 12 5.55C11.52 5.55 11.05 5.41 10.66 5.13Z" {SR}/><path d="M7.5 9V12M6 10.5H9" {SR}/><circle cx="18.25" cy="10.25" r=".75" fill="currentColor"/><circle cx="15.25" cy="10.25" r=".75" fill="currentColor"/><circle cx="16.75" cy="8.75" r=".75" fill="currentColor"/><circle cx="16.75" cy="11.75" r=".75" fill="currentColor"/>'),
    'masks': svg(f'<path d="M7.34717 8.26489L8.08675 5.37926C8.52731 3.66038 8.7476 2.80094 9.32284 2.36888C9.51569 2.22403 9.73185 2.11656 9.96103 2.05159C10.6447 1.85777 11.4216 2.22163 12.9756 2.94934C14.1263 3.48822 14.7017 3.75765 15.3021 3.94822C15.5108 4.01448 15.7216 4.07352 15.934 4.12524C16.5451 4.27402 17.1722 4.34142 18.4265 4.47622C20.1204 4.65827 20.9673 4.74929 21.4666 5.27447C21.634 5.45054 21.7698 5.6566 21.8675 5.88284C22.1591 6.55769 21.9388 7.41713 21.4982 9.13602L20.6531 12.4334C19.9789 15.0638 18.2409 16.4706 16.4998 17.221C16.4848 17.2262 16.4698 17.2327 16.4541 17.2381" {SR}/><path d="M5.25882 13.2955C5.31893 12.6763 5.77997 12.1206 6.44889 11.9414C7.11781 11.7621 7.79491 12.0128 8.1566 12.5191" {SR}/><path d="M19.1797 8.93565C19.1195 8.3164 18.6585 7.76073 17.9896 7.5815C17.3207 7.40226 16.6436 7.65296 16.2819 8.1592" {SR}/><path d="M11.0547 11.7423C11.1148 11.123 11.5759 10.5674 12.2448 10.3881C12.9137 10.2089 13.5908 10.4596 13.9525 10.9658" {SR}/><path d="M12.6518 6.22758C12.5139 6.14101 12.3601 6.07298 12.1935 6.02832C11.5246 5.84909 10.8475 6.09979 10.4858 6.60602" {SR}/><path d="M13.2007 16.231C13.2007 16.231 12.1758 15.4703 10.3884 15.9492C8.60094 16.4282 8.09372 17.5994 8.09372 17.5994" {SR}/><path d="M16.7582 12.6766L15.9131 9.37926C15.4725 7.66038 15.2522 6.80094 14.677 6.36888C14.4841 6.22403 14.268 6.11656 14.0388 6.05159C13.3551 5.85777 12.5782 6.22163 11.0242 6.94934C9.87347 7.48822 9.29811 7.75765 8.69774 7.94822C8.48901 8.01448 8.27824 8.07352 8.06578 8.12524C7.4547 8.27402 6.82756 8.34142 5.57328 8.47622C3.87945 8.65827 3.03253 8.74929 2.53319 9.27447C2.36579 9.45054 2.22999 9.6566 2.13226 9.88284C1.84073 10.5577 2.06102 11.4171 2.50159 13.136L3.34673 16.4334C4.34019 20.3093 7.64328 21.5286 9.86292 21.9058C10.5401 22.0208 10.8787 22.0784 11.907 21.7903C12.9353 21.5023 13.201 21.2755 13.7324 20.8219C15.4742 19.335 17.7517 16.5526 16.7582 12.6766Z" {SR}/>'),  # Solar Masks Linear: театральные маски для «Игр» (01.12)
    'widget': svg(f'<rect x="13.5" y="11.5" width="8" height="10" rx="2.5" {S}/><rect x="2" y="2.5" width="8" height="10" rx="2.5" {S}/><rect x="13.5" y="2.5" width="8" height="6" rx="2.5" {S}/><rect x="2" y="15.5" width="8" height="6" rx="2.5" {S}/>'),
    'chev': svg(f'<path d="M5 8l7 8 7-8" {SR}/>'),
    # круглая, как иконки соцсетей: ссылка-цепочка светлым по темному кругу
    'link_round': '<svg viewBox="0 0 25 24" fill="none" aria-hidden="true"><circle cx="12.5" cy="12" r="12" fill="currentColor"/><path d="M11.4 13.6a3 3 0 0 0 4.24 0l2.12-2.12a3 3 0 0 0-4.24-4.24l-.7.7M13.6 10.4a3 3 0 0 0-4.24 0l-2.12 2.12a3 3 0 0 0 4.24 4.24l.7-.7" style="stroke:var(--bg)" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    'arrow_left': svg(f'<path d="M20 12H4M4 12L10 6M4 12L10 18" {SR}/>'),
    'arrow_right': svg(f'<path d="M4 12H20M20 12L14 6M20 12L14 18" {SR}/>'),
    'play': '<svg width="28" height="28" viewBox="0 0 28 28" aria-hidden="true"><path d="M8 4l16 10L8 24z" fill="currentColor"/></svg>',
}
TAIL = '<svg class="tail" viewBox="0 0 1000 12" preserveAspectRatio="none" aria-hidden="true"><path d="M0 2H950 l7 8 l7 -8 H1000" fill="none" stroke="currentColor" stroke-width="1.5" vector-effect="non-scaling-stroke" stroke-linecap="round" stroke-linejoin="round"/></svg>'
# хвостик не должен растягиваться: рисуем линию фоном и уголок отдельным svg
TAIL = '<span class="tail" aria-hidden="true"></span>'

LOGO = open(os.path.join(ROOT, 'assets', 'logo-nen.svg'), encoding='utf-8').read()
LOGO = re.sub(r'fill="#[0-9A-Fa-f]{6}"', 'fill="currentColor"', LOGO)
LOGO = re.sub(r'<svg ', '<svg aria-hidden="true" ', LOGO, count=1)

SOC_PATHS = json.load(open(os.path.join(ROOT, 'data', 'socials.json'), encoding='utf-8'))
SOC = [('tg', 'Telegram', 'https://t.me/net_etonorm'), ('vk', 'ВКонтакте', 'https://vk.com/net_eto_normalno'), ('ok', 'Одноклассники', 'https://ok.ru/netetonorm'),
       ('zen', 'Дзен', 'https://dzen.ru/nenru'), ('youtube', 'YouTube', 'https://www.youtube.com/@netetonorm'), ('pinterest', 'Pinterest', 'https://www.pinterest.com/net_eto_normalno/')]


SOC_MORE = [('tiktok', 'TikTok', 'https://www.tiktok.com/@net_eto_normalno'), ('podcast', 'Apple Podcasts', 'https://podcasts.apple.com/ru/podcast/id1517870154'), ('ya-music', 'Яндекс Музыка', 'https://music.yandex.ru/album/11410033')]


def share(label=True, cls='', text='Поделиться'):
    """«Поделиться» иконками (02.12): Telegram, ВКонтакте, скопировать ссылку. В конце статьи с подписью, в начале без нее."""
    ic = lambda key: '<svg viewBox="{}" fill="none" aria-hidden="true">{}</svg>'.format(*SOC_PATHS[key])
    return (f'<div class="share{" " + cls if cls else ""}">' + (f'<span class="caps">{text}</span>' if label else '')
            + f'<a href="#" data-stub aria-label="Поделиться в Telegram">{ic("tg")}</a>'
            + f'<a href="#" data-stub aria-label="Поделиться во ВКонтакте">{ic("vk")}</a>'
            + f'<a href="#" data-copy aria-label="Скопировать ссылку">{ICON["link_round"]}</a></div>')


def socials(cls='', full=False, only=None):
    out = []
    for key, name, url in (SOC[:4] + SOC_MORE[:1] + SOC[4:] + SOC_MORE[1:] if full else SOC):
        if only and key not in only:
            continue
        vb, body = SOC_PATHS[key]
        out.append(f'<a href="{url}" target="_blank" rel="noopener" aria-label="{name}"><svg viewBox="{vb}" fill="none" aria-hidden="true">{body}</svg></a>')
    return f'<div class="socials {cls}">' + ''.join(out) + '</div>'


def date_ru(iso):
    m = re.match(r'(\d{4})-(\d\d)-(\d\d)', iso or '')
    return f'{int(m.group(3))} {MONTHS[int(m.group(2)) - 1]} {m.group(1)}' if m else ''


def plural(n, forms):
    a, b = n % 10, n % 100
    return forms[0] if a == 1 and b != 11 else forms[1] if 2 <= a <= 4 and not 12 <= b <= 14 else forms[2]


# ---------- общие части ----------
def themes_links():
    out = []
    for t in THEMES:
        href = 'tema.html' if t != 'Тесты' else QUIZ
        stub = '' if t != 'Тесты' else EXT
        out.append(f'<a href="{href}"{stub}>{t}</a>')
    return ''.join(out)


def header(active=''):
    return f'''
<div class="proto-note">Тестовая версия редизайна. Материалы настоящие, но карточки материалов ведут на одну статью-образец. Школа, приложение, клуб, тесты и проекты открывают настоящие страницы. <a href="elementy.html">Элементы статьи</a> · <a href="test.html">Тест</a> · <button type="button" class="palette-switch" data-palette-switch>Показать прежнюю палитру</button></div>
<div class="ad ad-top"><span class="caps">Реклама · верхняя перетяжка · 100% × 200</span><small>Все страницы, над меню</small></div>
<header class="header" id="header">
  <div class="wrap header-row">
    <div class="header-left">
      <a class="logo" href="index.html" aria-label="НЭН, на главную">{LOGO}</a>
      <span class="tagline">Легендарное медиа<br>для родителей с 2016</span>
    </div>
    <div class="header-right">
      {socials('in-header', only=('tg', 'vk'))}
      <div class="header-buttons">
        <a class="btn" href="https://n-e-n.ru/school/" target="_blank" rel="noopener">{ICON['school']}Школа НЭН</a>
        <a class="btn pink" href="#" data-stub>Спецпроект с брендом</a>
      </div>
      <div class="header-icons">
        <a class="icon-btn search" href="poisk.html" aria-label="Поиск">{ICON['search']}</a>
        <a class="icon-btn cabinet" href="#" data-stub aria-label="Личный кабинет">{ICON['user']}</a>
        <button class="icon-btn burger" type="button" aria-label="Меню" aria-expanded="false" aria-controls="menu">{ICON['burger']}{ICON['close']}</button>
      </div>
    </div>
  </div>
  <div class="wrap header-mobile-buttons">
    <a class="btn" href="https://n-e-n.ru/school/" target="_blank" rel="noopener">{ICON['school']}Школа НЭН</a>
    <a class="btn pink" href="#" data-stub>Спецпроект</a>
  </div>
  <nav class="wrap themes" aria-label="Темы">{themes_links()}</nav>
  <div class="header-line"></div>
  <div class="wrap header-tail"><span class="tail"></span></div>
</header>
{menu()}'''


def menu():
    themes = ''.join(f'<a href="{"tema.html" if t != "Тесты" else QUIZ}"{"" if t != "Тесты" else EXT}>{t}</a>' for t in THEMES)
    themes_m = ''.join(f'<a href="tema.html">{t}</a>' for t in THEMES[:-1])
    ages = ''.join(f'<a href="tema.html">{a}</a>' for a in AGES)
    prod = ''.join(f'<a href="{PRODUCT_URL[p]}"{EXT}>{p}</a>' for p in PRODUCTS)
    proj = ''.join(f'<a href="proekty.html">{p}</a>' for p in PROJECTS_MENU)
    return f'''
<div class="menu-shade" data-close-menu></div>
<div class="menu" id="menu">
  <div class="wrap menu-grid">
    <div class="menu-block"><span class="caps">Темы</span><div class="menu-list two">{themes}</div></div>
    <div class="menu-block"><span class="caps">Возраст ребенка</span><div class="menu-list">{ages}</div></div>
    <div class="menu-block"><span class="caps">Продукты НЭН</span><div class="menu-list big products">{prod}</div></div>
    <div class="menu-block"><span class="caps">Проекты НЭН</span><div class="menu-list two">{proj}</div></div>
  </div>
  <div class="menu-mobile">
    <form class="field" action="poisk.html" role="search">{ICON['search']}<input type="search" name="q" placeholder="Поиск по НЭН" aria-label="Поиск по НЭН"></form>
    <div class="acc">
      <details><summary>Темы{ICON['chev']}</summary><div class="menu-list two">{themes_m}</div></details>
      <details><summary>Возраст ребенка{ICON['chev']}</summary><div class="menu-list two">{ages}</div></details>
      <details><summary>Проекты НЭН{ICON['chev']}</summary><div class="menu-list">{proj}</div></details>
      <a href="{QUIZ}"{EXT}>Тесты</a>
    </div>
    <div class="menu-block"><span class="caps">Продукты НЭН</span><div class="menu-list big products">{prod}</div></div>
    <div class="menu-mobile-buttons"><a class="btn" href="https://n-e-n.ru/school/" target="_blank" rel="noopener">{ICON['school']}Школа НЭН</a><a class="btn pink" href="#" data-stub>Спецпроект</a></div>
    {socials()}
  </div>
</div>'''


FOOT = [
    ('Рубрики', ['Новости', 'Лайфхаки', 'Ликбез', 'Беременность и роды', 'После родов', 'Для женщин', 'Мнения', 'Подборки', 'Интервью', 'Тесты', 'Партнеры']),
    ('Темы', ['Энциклопедия для родителей', 'Отцовство', '35+', 'Бабушки и дедушки', 'Деньги', 'Здоровье', 'Психология', 'Образование', 'Кино и мультфильмы', 'Что посмотреть с детьми', 'Звезды', 'Классики', 'Энциклопедия для девочек', 'Хватит бить детей', 'Генератор имен', 'Развитие ребенка', 'Что почитать с детьми']),
    ('Возраст', ['0–6 мес', '7–12 мес', '1–2 года', '2–3 года', '3–6 лет', '7–10 лет', 'Подростки']),
    ('Главное', ['О нас', 'Эксперты НЭН', 'Реклама в НЭН', 'Спецпроекты', 'Работа в НЭН', 'Контакты', 'Соглашение', 'Согласие', 'Политика']),
]


FOOT_URL = {
    'Эксперты НЭН': 'eksperty.html', 'Тесты': QUIZ, 'О нас': 'o-nas.html', 'Реклама в НЭН': 'https://n-e-n.ru/reklama/',
    'Спецпроекты': 'https://n-e-n.ru/reklama/specs.html', 'Работа в НЭН': 'https://n-e-n.ru/recruiting/', 'Контакты': 'https://n-e-n.ru/contacts/',
    'Соглашение': 'https://n-e-n.ru/user-agreement/', 'Согласие': 'https://n-e-n.ru/personal-data/', 'Политика': 'https://n-e-n.ru/confidentiality/',
    'Деньги': 'https://gde-dengi.n-e-n.ru/', 'Энциклопедия для девочек': 'https://wikigirls.ru/', 'Хватит бить детей': 'https://n-e-n.ru/nasilie/',
    'Генератор имен': 'https://n-e-n.ru/imena/', 'Развитие ребенка': 'https://n-e-n.ru/razvitie/', 'Что почитать с детьми': 'https://n-e-n.ru/knigi/',
    'Что посмотреть с детьми': 'https://n-e-n.ru/kino/', 'Партнеры': 'https://n-e-n.ru/category/x/',
}


def footer(tab=''):
    cols = ''
    for title, links in FOOT:
        lis = ''
        for l in links:
            href = FOOT_URL.get(l, 'tema.html')
            lis += f'<li><a href="{href}"{EXT if href.startswith("http") else ""}>{l}</a></li>'
        cols += f'<div><span class="caps">{title}</span><ul>{lis}</ul></div>'
    # таб-бар телефона (v9; 01.12 поиск и меню поменяны местами: Поиск · Школа · Проекты · Приложение · Меню; 07.12 «Игры» переименованы в «Проекты», иконка пока прежняя — театральные маски)
    tabs = [('poisk.html', 'Поиск', ICON['search'], 'search'), (SCHOOL, 'Школа', ICON['school'], 'school'),
            ('proekty.html', 'Проекты', ICON['masks'], 'games'), (APP, 'Приложение', ICON['widget'], 'app')]
    burger = '<button class="burger" type="button" aria-label="Меню" aria-expanded="false" aria-controls="menu">' + ICON['burger'] + ICON['close'] + 'Меню</button>'
    cur = ' aria-current="page"'  # вне f-строки: обратный слеш внутри нее не работает в Python 3.9 на лаптопе
    tb = ''.join(f'<a href="{h}"{" data-stub" if h == "#" else EXT if h.startswith("http") else ""}{cur if k == tab else ""}>{ic}{n}</a>' for h, n, ic, k in tabs) + burger
    return f'''
<footer class="footer">
  <div class="wrap">
    <div class="footer-brand"><a class="logo" href="index.html" aria-label="НЭН, на главную">{LOGO}</a><p class="footer-tagline">Легендарное медиа<br>для родителей с 2016</p></div>
    <div class="footer-sub">
      <div><h2>Подпишитесь на нашу рассылку</h2></div>
      <div>
        <form class="footer-form" data-stub-form><label class="field"><input type="email" placeholder="Ваш e-mail" aria-label="Ваш e-mail"></label><button class="btn" type="submit">Подписаться</button></form>
        <small>Хочу получать дайджест НЭН и даю согласие на обработку моих персональных данных на условиях политики конфиденциальности</small>
      </div>
    </div>
    <hr>
    <div class="footer-cols">{cols}</div>
    <div class="footer-soc"><span class="caps">Мы в соцсетях</span>{socials(full=True)}</div>
    <hr>
    <div class="footer-legal">
      <strong class="age" aria-label="Возрастное ограничение 18+">18+</strong>
      <p>Использование и перепечатка материалов сайта n-e-n.ru возможны только с письменного разрешения Администрации сайта и при наличии активной ссылки на сайт n-e-n.ru</p>
      <p class="links"><a href="https://n-e-n.ru/user-agreement/"{EXT}>Пользовательское соглашение</a><a href="https://n-e-n.ru/personal-data/"{EXT}>Согласие на обработку данных</a><a href="https://n-e-n.ru/confidentiality/"{EXT}>Политика конфиденциальности</a><a href="https://n-e-n.ru/partneram/"{EXT}>Партнерам</a></p>
      <p>© 2016–2026 Нет, это нормально. На информационном ресурсе применяются рекомендательные технологии</p>
    </div>
  </div>
</footer>
<div class="catfish"><div class="ad"><span class="caps">Реклама · CatFish 320 × 100</span><button type="button" aria-label="Закрыть рекламу" data-close-catfish>{ICON['close'].replace('icon i-close', 'icon')}</button></div></div>
<nav class="tabbar" aria-label="Разделы">{tb}</nav>
<div class="toast" id="toast" role="status" hidden>В тестовой версии этой страницы нет</div>
<script src="assets/site.js?v={JS_V}"></script>'''


NBSP = '\u00a0'
SHORT = r'(?:[а-яё]{1,2}|без|для|изо|над|обо|ото|под|при|про|что|как|или|раз|все|еще|уже)'
RE_SHORT = re.compile(r'(?<![\w\-])(?!(?:же|ли|бы|ль)(?!\w))(' + SHORT + r') (?=\S)', re.I)
RE_DASH = re.compile(r' (—|–)')
RE_NUM = re.compile(r'(\d) (?=[а-яёa-z%‰])', re.I)
RE_PART = re.compile(r' (же|ли|бы|ль)(?=[\s.,!?…:;»)]|$)', re.I)
RE_RANGE = re.compile(r'(?<=\d)-(?=\d)')


def tg(s):
    """Типограф для одной строки: висячие предлоги, тире, число с единицей, частицы, диапазон чисел через тире."""
    n = RE_SHORT.sub(lambda m: m.group(1) + NBSP, s)
    n = RE_SHORT.sub(lambda m: m.group(1) + NBSP, n)  # второй проход: «и в доме», «а не»
    n = RE_DASH.sub(NBSP + r'\1', n)
    n = RE_NUM.sub(r'\1' + NBSP, n)
    n = RE_PART.sub(NBSP + r'\1', n)
    return RE_RANGE.sub('–', n)


def typograf(doc):
    """Висячие предлоги (02.12, просьба сотрудницы НЭН): короткое слово приклеивается к следующему,
    тире — к предыдущему слову, число — к единице, частицы же/ли/бы — к предыдущему слову. Только текст, не код."""
    soup = BeautifulSoup(doc, 'html.parser')
    body = soup.body or soup
    for node in body.find_all(string=True):
        if node.parent.name in ('script', 'style', 'code', 'pre', 'textarea') or not node.strip():
            continue
        s = str(node)
        n = tg(s)
        if n != s:
            node.replace_with(n)
    return str(soup)


def page(name, title, body, tab='', cls='', catfish=True, raw_title=False, head='', up=''):
    # raw_title — title как есть, без хвоста прототипа (у страниц экспертов он свой, поисковый);
    # head — добавки в <head>; up — путь к корню сайта для страниц во вложенных папках ('../../').
    doc = f'''<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{E(title)}{'' if raw_title else ' · НЭН, тест редизайна'}</title>
{head}<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fira+Sans:ital,wght@0,400;0,500;0,600;0,700;0,800;1,500&family=Onest:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/site.css?v={CSS_V}">
<script>try{{var p=new URLSearchParams(location.search).get('palette');if(p)localStorage.setItem('nen-palette',p);if(localStorage.getItem('nen-palette')==='old')document.documentElement.dataset.palette='old'}}catch(e){{}}</script>
</head>
<body class="{cls}{' has-catfish' if catfish else ''}">
{header()}
<main>
{body}
</main>
{footer(tab)}
</body>
</html>
'''
    doc = typograf(doc)
    if up:  # ссылки внутри сайта относительные: во вложенной папке им нужен путь к корню
        doc = re.sub(r'\b(href|src|action)="(?!https?:|//|/|#|mailto:|tel:|data:)', lambda m: f'{m.group(1)}="{up}', doc)
    path = os.path.join(ROOT, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8').write(doc)
    if not up:
        print(name, len(doc) // 1024, 'КБ')


# ---------- карточки ----------
ART = 'statya.html'


def card(m, fmt='32', extra='', lead=True, mob='n', rule=True):
    # mob — вид карточки на телефоне (плитка Анастасии, 07.12): 'n' — узкая картинка 3:2 над тегом и заголовком;
    # 's' — тег и заголовок на всю ширину, под ними подводка и квадрат справа.
    # rule — разделитель-реплика над карточкой, виден только на телефоне. Ставится между двумя соседними
    # материалами; у первой карточки после шапки страницы, баннера или ленты его нет.
    # m['href'] — адрес настоящего материала (страницы экспертов); без него карточка ведет на статью-образец.
    href = m.get('href') or ART
    ext = EXT if href.startswith('http') else ''
    tag = f'<a class="tag" href="tema.html">#{E(m["tag"])}</a>' if m.get('tag') else ''
    tail = '<span class="tail card-tail" aria-hidden="true"></span>' if rule else ''
    return f'''<article class="card f-{fmt} m-{mob} {extra}">
  {tail}<a class="card-img" href="{href}"{ext} tabindex="-1" aria-hidden="true"><img src="{m['img']}" alt="" loading="lazy"></a>
  {tag}
  <h3><a href="{href}"{ext}>{E(m['title'])}</a></h3>
  {f'<p class="lead">{E(m["lead"])}</p>' if lead and m['lead'] else ''}
</article>'''


PATTERNS = [
    [['32', '11', '34'], ['34', '32', '11'], ['11', '32', '34']],
    [['11', '34', '32'], ['32', '11', '32'], ['34', '32', '11']],
    [['32', '34', '11'], ['11', '32', '32'], ['32', '11', '34']],
]
# Телефон: одна карточка с узкой картинкой, за ней три с квадратом, и снова (07.12). На телефоне карточки идут
# по колонкам сверху вниз, поэтому порядок здесь — порядок на экране.
MOBILE = ['n', 's', 's', 's', 'n', 's', 's', 's', 'n']


def tile(items, pattern=0, cls='', even=False):
    # even — если материалов меньше девяти, раскладывать их по колонкам поровну (страницы экспертов:
    # у большинства один-три материала). Без него колонки заполняются по три, как на остальных страницах.
    pat = PATTERNS[pattern % 3]
    n = min(len(items), 9)
    sizes = [n // 3 + (1 if c < n % 3 else 0) for c in range(3)] if even else [min(3, max(0, n - 3 * c)) for c in range(3)]
    cols, i = '', 0
    for c in range(3):
        cs = ''
        for r in range(sizes[c]):
            cs += card(items[i], pat[c][r], mob=MOBILE[i], rule=i > 0)
            i += 1
        cols += f'<div class="tile-col">{cs}</div>'
    return f'<section class="wrap tile {cls}">{cols}</section>'


def promo(kind, label, title, text, btn, pic):
    return f'''<section class="promo {kind}">
  <div class="wrap">
    <div class="promo-pic"><img src="{pic}" alt="" loading="lazy"></div>
    <div class="promo-text"><span class="caps">{label}</span><h2>{title}</h2><p>{text}</p><a class="btn{' dark' if kind == 'lilac' else ''}" href="{PROMO_URL[kind]}"{EXT}>{btn}</a></div>
  </div>
</section>'''


# ---------- спецпроекты на главной (02.12) ----------
# Лента карточек 2:3 вместо баннера под первым экраном: 10 спецпроектов. Первыми — те, что сейчас
# добирают KPI (список Анастасии 02.12), дальше последние со страницы n-e-n.ru/reklama/specs.html.
# На телефоне свайп (виден край следующей карточки), на десктопе стрелки. Обложки обрезаны до 2:3 в assets/img/spec/.
SPECS_URL = 'https://n-e-n.ru/reklama/specs.html'
SPECS = [
    ('nakazarium', 'Наказариум: как правильно наказывать детей', 'https://n-e-n.ru/nakazarium/'),
    ('vk-o-vazhnom', '«Так Бруно и Вики Шоу сказали!»: как блогеры учат детей хорошему в VK Видео', 'https://n-e-n.ru/vk-o-vazhnom/'),
    ('vtb-teatr', '«Каждый год 31 декабря…»', 'https://n-e-n.ru/vtb-teatr/'),
    ('musey-detstva', 'Музей детства', 'https://n-e-n.ru/musey-detstva/'),
    ('zabotnik', 'Заботник: помоги маме прийти в себя', 'https://n-e-n.ru/zabotnik/'),
    ('sam-reshu', 'Мам, я сам решу', 'https://n-e-n.ru/sam-reshu/'),
    ('blogery', 'Почему дети часами смотрят блогеров', 'https://n-e-n.ru/blogery/'),
    ('kto-ukral-prazdnik', 'Кто украл праздник?', 'https://kto-ukral-prazdnik.n-e-n.ru/'),
    ('pravila-novogo-goda', 'Правила Нового года с младенцем', 'https://pravila-novogo-goda.n-e-n.ru/'),
    ('chem-kormili-detey', 'История детского питания: с древних времен и до наших дней', 'https://chem-kormili-detey.n-e-n.ru/'),
]


# ---------- проекты НЭН на главной (07.12) ----------
# Такая же лента, как у спецпроектов. Стоит через две перебивки своими продуктами после нее.
# Сначала это были только игры; Анастасия решила играми ленту не называть: в ней все проекты под маркой НЭН
# (игры, имена, книги, кино, подкаст и остальное с витрины). Первые три карточки отвечают заголовку.
# Рекламных проектов здесь нет: «Помоги маме прийти в себя» стоит только в ленте спецпроектов (решение Анастасии 07.12).
# Обложки 2:3 лежат в assets/img/proj/: «Хватит бить детей» — коллаж со страницы проекта, «НЭН 10 лет» — машина времени
# из картинки проекта. Имена, «Индекс первоклассника», книги и «Нытошная» — иллюстрации НЭН из материалов архива
# (Анастасия 07.12: искать картинки в архиве, а не рисовать генератором), достроенные до вертикали тем же фоном:
# имена — n-e-n.ru/kak-ima-rebenka-mozhet-isportit-otnoshenia-v-semie-realnye-istorii, первоклассник — /kak-vybrat-shkolu,
# книги — /detskie-knigi-o-zhizni-na-dache, «Нытошная» — /chto-nas-besit-v-detah-i-pochemu-eto-pro-nas-samih.
# Раскраски — обложка от генератора (Codex), Анастасии она нравится. У «Родительства», кино и подкаста обрезана
# картинка опенграфа (pos — какую часть показать). Подписи в голосе НЭН; «стена родительского ора» — формулировка Анастасии.
# Если у проекта нет картинки, rail() ставит плашку с названием (четвертое поле записи).
# Запись: (подпись под карточкой, ссылка, картинка или None, название на плашке, object-position).
PROJECTS_URL = 'proekty.html'
PROJECTS_RAIL = [
    ('Игра «Родительство. Пробная версия»', 'https://n-e-n.ru/parenting-game/', 'assets/img/p-game.jpg', None, '86% 50%'),
    ('Как назвать ребенка: 1592 имени', 'https://n-e-n.ru/imena/', 'assets/img/proj/imena.jpg', None, None),
    ('Что посмотреть с детьми', 'https://n-e-n.ru/kino/', 'assets/img/p-kino.jpg', None, None),
    ('Игра «Индекс первоклассника». Спойлер: дорого', 'https://n-e-n.ru/pervoklassnik/', 'assets/img/proj/pervoklassnik.jpg', None, None),
    ('Тру-крайм-подкаст «Нет, это ненормально»', 'https://n-e-n.ru/net-eto-nenorm-truecrime-podcast/', 'assets/img/p-podcast.jpg', None, '100% 50%'),
    ('Что почитать с детьми', 'https://n-e-n.ru/knigi/', 'assets/img/proj/knigi.jpg', None, None),
    ('Хватит бить детей', 'https://n-e-n.ru/nasilie/', 'assets/img/proj/nasilie.jpg', None, None),
    ('Раскраски: акварель, которую не надо отмывать', 'https://n-e-n.ru/aquarelle/', 'assets/img/proj/raskraski.jpg', None, None),
    ('Нытошная: стена родительского ора', 'https://n-e-n.ru/cry/', 'assets/img/proj/nytoshnaya.jpg', None, None),
    ('НЭН 10 лет: вы нас еще не представляете', 'https://n-e-n.ru/10-years/', 'assets/img/proj/10-let.jpg', None, None),
]


def rail(rid, caps, title, items, btn, what):
    # Лента карточек 2:3: на телефоне свайп, на десктопе стрелки (скрыты, если все карточки помещаются в ширину).
    # items: (подпись, ссылка, картинка или None[, название на плашке, object-position]); what — слово для подписей стрелок.
    cards = ''
    for t, u, pic, *rest in items:
        plate, pos = (rest + [None, None])[:2]
        style = f' style="object-position:{pos}"' if pos else ''
        cover = f'<img src="{pic}" alt="" loading="lazy" width="600" height="900"{style}>' if pic else f'<span class="spec-text" lang="ru">{E(plate or t)}</span>'
        cards += f'<li class="spec"><a href="{u}"{EXT} title="{E(t)}"><span class="spec-img">{cover}</span><h3>{E(t)}</h3></a></li>'
    arrows = (f'<button class="spec-arrow" type="button" data-dir="-1" aria-label="Предыдущие {what}" disabled>{ICON["arrow_left"]}</button>'
              f'<button class="spec-arrow" type="button" data-dir="1" aria-label="Следующие {what}">{ICON["arrow_right"]}</button>')
    return f'''<section class="specs" aria-labelledby="{rid}-h">
  <div class="wrap specs-head">
    <div><span class="caps">{caps}</span><h2 id="{rid}-h">{title}</h2></div>
    <div class="specs-nav">{arrows}</div>
  </div>
  <ul class="specs-track" data-specs>{cards}</ul>
  <div class="wrap specs-foot">{btn}</div>
</section>'''


def specs_block():
    items = [(t, u, f'assets/img/spec/{s}.jpg') for s, t, u in SPECS]
    return rail('specs', 'Спецпроекты НЭН', 'Не только читать', items, f'<a class="btn" href="{SPECS_URL}"{EXT}>Все спецпроекты</a>', 'спецпроекты')


def projects_block():
    return rail('projects', 'Проекты НЭН', 'Поиграть, выбрать имя, найти кино', PROJECTS_RAIL, f'<a class="btn" href="{PROJECTS_URL}">Все проекты</a>', 'проекты')


# ---------- пагинация (07.12) ----------
# На страницах темы, автора и эксперта вместо «Показать еще». На главной ее нет: главная длинная.
# Каждая страница списка — отдельный адрес (tema.html, tema-2.html…), номера — обычные ссылки.
def pager_seq(cur, total, slots):
    # slots — сколько номеров и многоточий помещается в строку: 7 на десктопе, 5 на телефоне. 0 — многоточие.
    if total <= slots:
        return list(range(1, total + 1))
    edge, near = slots - 2, (slots - 5) // 2
    if cur <= edge - near:
        return list(range(1, edge + 1)) + [0, total]
    if cur >= total - edge + 1 + near:
        return [1, 0] + list(range(total - edge + 1, total + 1))
    return [1, 0] + list(range(cur - near, cur + near + 1)) + [0, total]


def pager(base, cur, total, real=None, link=None):
    # real — сколько страниц собрано в прототипе; остальные номера — заглушки.
    # link — своя функция адреса страницы (у экспертов страницы лежат в папках: eksperty/<адрес>/2/).
    if total < 2:
        return '<div class="feed-end"></div>'
    real = real or total

    def href(p):
        if link:
            return f'href="{link(p)}"'
        if p > real:
            return 'href="#" data-stub'
        return f'href="{base}.html"' if p == 1 else f'href="{base}-{p}.html"'

    def num(p):
        if p == 0:
            return '<li class="pg-gap" aria-hidden="true">…</li>'
        if p == cur:
            return f'<li><span class="pg-num is-current" aria-current="page"><span class="vh">Страница </span>{p}</span></li>'
        return f'<li><a class="pg-num" {href(p)}><span class="vh">Страница </span>{p}</a></li>'

    def arrow(p, icon, label, rel):
        if p < 1 or p > total:
            return f'<li><span class="pg-arrow is-off" aria-hidden="true">{ICON[icon]}</span></li>'
        return f'<li><a class="pg-arrow" {href(p)} rel="{rel}" aria-label="{label}">{ICON[icon]}</a></li>'

    def row(slots, cls):
        nums = ''.join(num(p) for p in pager_seq(cur, total, slots))
        return f'<ul class="pg {cls}">{arrow(cur - 1, "arrow_left", "Предыдущая страница", "prev")}{nums}{arrow(cur + 1, "arrow_right", "Следующая страница", "next")}</ul>'

    return f'<nav class="wrap pager" aria-label="Страницы">{row(7, "pg-wide")}{row(5, "pg-narrow")}</nav>'


def page_name(base, p):
    return f'{base}.html' if p == 1 else f'{base}-{p}.html'


# ---------- страницы ----------
def build_home():
    h = D['home']
    # телефон: под главным материалом — узкая карточка и три с квадратом, между всеми разделитель
    first = f'''<section class="wrap first">
  {card(h[0], '11', 'hero', rule=False)}
  <div class="first-col">{card(h[1], '32', 'text-first', mob='n')}{card(h[2], '11', 'text-first', mob='s')}</div>
  <div class="first-col">{card(h[3], '11', 'text-first', mob='s')}{card(h[4], '32', 'text-first', mob='s')}</div>
</section>'''
    body = '<h1 class="vh">НЭН — легендарное медиа для родителей</h1>'
    body += '<div class="ad ad-mobile-top"><span class="caps">Реклама · Mobile Top · 300 × 250</span><small>Между меню и первым материалом</small></div>'
    body += first
    body += specs_block()  # 02.12: место большого баннера под первым экраном отдано спецпроектам
    body += tile(h[5:14], 0)
    body += promo('lilac', 'Спецпроект НЭН', 'Имена для ребенка: каталог со значениями и подбором', '1592 имени для мальчиков и девочек.', 'Подобрать имя', 'assets/img/mama-heart.png')
    body += tile(h[14:23], 1)
    body += promo('deep', 'Приложение НЭН', 'Приложение для родителей', 'Одна строка о том, что получит родитель.', 'Скачать приложение', 'assets/img/mama-car.png')
    body += tile(h[23:32], 2)
    body += projects_block()  # 07.12: через две перебивки своими продуктами после спецпроектов
    body += tile(D['tag'][:9], 0)
    # 07.12: третья перебивка своим продуктом и еще девять материалов — на главной три перебивки (имена, приложение, школа)
    body += promo('', 'Школа НЭН', 'Курс «Вместо „Перестань немедленно“»', 'Одна строка о том, что получит родитель.', 'Посмотреть программу', 'assets/img/mama-run.png')
    body += tile(D['tag'][9:18], 1)
    body += '<div class="feed-end"></div>'  # 07.12: «Показать еще» и пагинации на главной нет, она длинная
    page('index.html', 'Главная', body, tab='home')


def build_tag():
    # 18 материалов на странице: девять, перебивка своим продуктом, еще девять, пагинация.
    # В прототипе собраны три страницы из 24, остальные номера — заглушки.
    pool = D['tag'] + D['home'][5:32] + D['tag'][:9]
    total, real = 24, 3
    head = '''<div class="wrap"><div class="page-head"><span class="caps">Тема</span><h1>Подростки</h1>
<p class="desc">Как разговаривать с подростком, что происходит с его телом и головой и где заканчивается наша ответственность. Описание темы редакция задает в админке.</p></div></div>'''
    for p in range(1, real + 1):
        t = pool[(p - 1) * 18:p * 18]
        body = head + tile(t[:9], p - 1, 'after-head')
        body += promo('', 'Школа НЭН', 'Курс про подростковые ссоры', 'Одна строка о том, что получит родитель.', 'Посмотреть программу', 'assets/img/mama-run.png')
        body += tile(t[9:18], p)
        body += pager('tema', p, total, real)
        page(page_name('tema', p), 'Подростки' if p == 1 else f'Подростки, страница {p}', body)


def person(label, name, role, bio, count, photo, badges=''):
    return f'''<div class="wrap"><div class="person">
  <img class="person-photo" src="{photo}" alt="{E(name)}">
  <div class="person-text">{f'<span class="caps">{label}</span>' if label else ''}<h1>{E(name)}</h1>{f'<p class="role">{E(role)}</p>' if role else ''}<p class="desc">{E(bio)}</p>{badges}{f'<p class="count">{count}</p>' if count else ''}</div>
</div><div class="divider-wrap"><span class="tail"></span></div></div>'''


def build_author():
    # девять материалов на странице, дальше пагинация
    a = D['author']
    head = person('Автор', 'Анастасия Хачатурова', '', 'Издатель НЭН. Берет интервью, пишет колонки и большие истории: от портретов Долли Партон и Яёи Кусамы до расследований о том, как взрослые подводят детей.', '', 'assets/img/anastasia.jpg')
    total = (len(a) + 8) // 9
    for p in range(1, total + 1):
        body = head + tile(a[(p - 1) * 9:p * 9], p - 1, 'after-head') + pager('avtor', p, total)
        page(page_name('avtor', p), 'Анастасия Хачатурова' if p == 1 else f'Анастасия Хачатурова, страница {p}', body)


def badges(e):
    b = '<span class="badge">Эксперт НЭН</span>' if e.get('nen') else ''
    b += '<span class="badge club">Эксперт Клуба</span>' if e.get('club') else ''
    return f'<div class="badges">{b}</div>' if b else ''


def count_text(n):
    return f'Не дает нам ошибиться в {n} {"теме" if n % 10 == 1 and n % 100 != 11 else "темах"}' if n else ''


def build_experts():
    cards = ''
    n = 0
    for e in D['experts']:
        p = P.get(e['slug'])
        if not p:  # дубль страницы: слит с основной
            continue
        n += 1
        href = expert_href(e['slug'])
        count = len(p['items'])
        initials = ''.join(w[0] for w in p['name'].split()[:2])
        photo = f'<a class="expert-photo" href="{href}" tabindex="-1" aria-hidden="true"><img src="{e["img"]}" alt="" loading="lazy"></a>' if e['img'] else f'<a class="expert-photo empty" href="{href}" tabindex="-1" aria-hidden="true">{E(initials)}</a>'
        # 08.12: вместо строки «Не дает нам ошибиться в N темах» кнопка второго порядка: без нее не видно, что карточку
        # можно открыть (и на телефоне, и на десктопе). На телефоне между экспертами еще разделитель-реплика, как в плитке.
        go = 'Читать материалы' if count else 'Об эксперте'
        cards += f'''<article class="expert" data-name="{E(p['name'].lower())} {E(p['role'].lower())}" data-nen="{int(p['nen'])}" data-club="{int(p['club'])}">
  <span class="tail card-tail" aria-hidden="true"></span>{photo}
  <div class="expert-text"><h3><a href="{href}">{E(p['name'])}</a></h3><p class="role">{E(p['role'])}</p>{badges(p)}<a class="btn outline expert-go" href="{href}" aria-label="{go}: {E(p['name'])}">{go}</a></div>
</article>'''
    body = f'''<div class="wrap">
<div class="page-head"><h1>Эксперты НЭН</h1><p class="desc">Врачи, психологи, юристы, педагоги и другие специалисты, которые комментируют материалы НЭН. Здесь можно найти эксперта и открыть все публикации с его участием.</p></div>
<div class="controls">
  <div class="controls-left">
    <label class="field">{ICON['search']}<input type="search" id="expert-q" placeholder="Найти эксперта" aria-label="Найти эксперта"></label>
    <div class="switch" role="group" aria-label="Тип эксперта"><button type="button" data-filter="all" aria-pressed="true">Все</button><button type="button" data-filter="nen" aria-pressed="false">Эксперты НЭН</button><button type="button" data-filter="club" aria-pressed="false">Эксперты Клуба</button></div>
  </div>
  <div class="counter" id="expert-count">{n} {plural(n, ['эксперт', 'эксперта', 'экспертов'])}</div>
</div>
<div class="experts" id="experts">{cards}</div>
<p class="empty-note" id="experts-empty" hidden>Никого не нашли. Проверьте, нет ли опечатки в имени.</p>
</div>'''
    page('eksperty.html', 'Эксперты НЭН', body)


def expert_pages(p, sample=False):
    """Страницы одного эксперта: eksperty/<адрес>/, с десятого материала — eksperty/<адрес>/2/ и дальше.
    Title и description у страницы свои (в title нет «НЭН»: ставить название рядом с именем эксперта нельзя),
    в <head> разметка schema.org ProfilePage. sample — та же первая страница по старому адресу ekspert.html."""
    img = f'img/e/{p["slug"]}.jpg'
    items = []
    for m in p['items']:
        c = COVERS.get(m['url'], {})
        if c.get('img'):
            items.append({'href': m['url'], 'title': m['title'], 'lead': m['lead'] or c.get('lead', ''), 'tag': m['tag'], 'img': c['img']})
    base = f'eksperty/{p["slug"]}/'
    url = f'{REAL}/{base}'
    top = person('<a href="eksperty.html">Эксперты НЭН</a>', p['name'], p['role'], p['bio'], count_text(len(items)), img, badges(p))
    ld = {'@context': 'https://schema.org', '@type': 'ProfilePage', 'url': url,
          'mainEntity': {'@type': 'Person', '@id': url + '#person', 'name': p['name'], 'jobTitle': p['role'],
                         'description': p['description'], 'image': p['photo'], 'url': url}}
    head = f'''<meta name="description" content="{E(p['description'])}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="profile">
<meta property="og:title" content="{E(p['title'])}">
<meta property="og:description" content="{E(p['description'])}">
<meta property="og:image" content="{p['photo']}">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
'''
    total = max(1, (len(items) + 8) // 9)

    def link(n):
        return base if n == 1 else f'{base}{n}/'

    for n in range(1, total + 1):
        body = top
        if items:
            body += tile(items[(n - 1) * 9:n * 9], n, 'after-head', even=True)
        body += pager('', n, total, link=link)
        title = p['title'] if n == 1 else f'{p["title"]}, страница {n}'
        if sample:
            page('ekspert.html', title, body, raw_title=True, head=head)
            return
        page(link(n) + 'index.html', title, body, raw_title=True, head=head, up='../../' if n == 1 else '../../../')


def build_expert():
    for p in P.values():
        expert_pages(p)
    print('eksperty/<адрес>/:', len(P), 'экспертов')
    expert_pages(P[D['expert']['slug']], sample=True)


PROJ = [
    ('#подкаст', 'Нет, это ненормально — тру-крайм-подкаст НЭН', 'Страшные истории про родителей и детей. Включайте, когда дети уснут.', 'https://n-e-n.ru/net-eto-nenorm-truecrime-podcast/', 'assets/img/p-podcast.jpg'),
    ('#каталог', 'Имена для ребёнка: каталог со значениями и подбором', 'Каталог НЭН: 1592 имени для мальчиков и девочек — значение, происхождение, формы, популярность. Фильтры, подборки и парный свайп-подбор имени.', 'https://n-e-n.ru/imena/', None),
    ('#игра', 'Помоги маме прийти в себя — игра НЭН', 'Игра НЭН: в каждой комнате выберите одну вещь, которая поможет маме прийти в себя. Передумать не получится.', 'https://n-e-n.ru/zabotnik/', None),
    ('#игра', 'Родительство. Пробная версия', 'Попробуйте сохранить сон, деньги или кукуху в интерактивной игре НЭН', 'https://n-e-n.ru/parenting-game/', 'assets/img/p-game.jpg'),
    ('#игра', 'Индекс первоклассника — игра НЭН', 'Соберите ребёнка в школу на один бюджет в любом году с 2016 по 2026. Спойлер: с каждым годом это всё труднее.', 'https://n-e-n.ru/pervoklassnik/', None),
    ('#спецпроект', 'Нытошная', 'Анонимная стена НЭН, где родители за десять секунд выговариваются о своём дне — и видят, что это происходит не только у них.', 'https://n-e-n.ru/cry/', None),
    ('#раскраски', 'НЭН Раскраски — акварельная раскраска онлайн', 'Выберите иллюстрацию НЭН и раскрасьте её живыми виртуальными пигментами.', 'https://n-e-n.ru/aquarelle/', None),
    ('#подборка', 'Что почитать с детьми — рекомендации НЭН', 'Подборка НЭН: книги для детей по возрасту, интересам и настроению ребёнка.', 'https://n-e-n.ru/knigi/', None),
    ('#подборка', 'Что посмотреть с детьми: фильмы и мультфильмы по возрасту', 'Мультфильмы, фильмы и сериалы для детей и подростков с советами редакции НЭН: с какого возраста смотреть, что важно знать родителям, о чем поговорить.', 'https://n-e-n.ru/kino/', 'assets/img/p-kino.jpg'),
    ('#спецпроект', 'Хватит бить детей', 'Проект о том, что шлепки, подзатыльники и порка — это не воспитательные методы, а настоящее насилие. О том, как перестать себя оправдывать и все изменить.', 'https://n-e-n.ru/nasilie/', 'assets/img/p-nasilie.jpg'),
    ('#спецпроект', 'НЭН 10 лет: вы нас ещё не представляете', 'Машина времени к десятилетию НЭН: 14 глав о том, как менялось родительство, игры, подарки и праздничный эфир 10 декабря в 20:00 по Москве.', 'https://n-e-n.ru/10-years/', None),
]


def build_projects():
    cards = ''
    for tag, title, desc, url, pic in PROJ:
        cover = f'<img src="{pic}" alt="" loading="lazy">' if pic else f'<span class="cover-text">{E(title.split(" — ")[0].split(":")[0])}</span>'
        cards += f'''<article class="card project">
  <a class="card-img" href="{url}" target="_blank" rel="noopener" tabindex="-1" aria-hidden="true">{cover}</a>
  <span class="tag">{tag}</span>
  <h3><a href="{url}" target="_blank" rel="noopener">{E(title)}</a></h3>
  <p class="lead">{E(desc)}</p>
</article>'''
    body = f'''<div class="wrap"><div class="page-head"><h1>Проекты НЭН</h1><p class="desc">Игры, подкаст, каталоги и спецпроекты редакции. Карточки ведут на настоящие страницы проектов.</p></div>
<div class="projects">{cards}</div></div>'''
    page('proekty.html', 'Проекты НЭН', body, tab='games')


def build_search():
    idx, seen = [], set()
    for m in D['home'] + D['tag'] + D['author'] + D['expert']['items']:
        if m['slug'] in seen:
            continue
        seen.add(m['slug'])
        idx.append({'t': tg(m['title']), 'l': tg(m['lead']), 'g': tg(m['tag']), 'i': m['img'], 'd': tg(date_ru(m['date']))})
    themes = ''.join(f'<a class="link" href="tema.html">{t}</a>' for t in THEMES[:-1])
    body = f'''<div class="wrap">
<div class="search-head"><h1>Поиск</h1>
  <form class="search-form" action="poisk.html" role="search"><label class="field">{ICON['search']}<input type="search" name="q" id="q" placeholder="Поиск по НЭН" aria-label="Поиск по НЭН" autocomplete="off"></label><button class="btn" type="submit">Найти</button></form>
  <p class="search-count" id="search-count">Введите слово, например «подростки» или «школа». В тестовой версии поиск идет по {len(idx)} материалам.</p>
</div>
<div class="results" id="results"></div>
<div class="more" id="results-more" hidden style="padding-top:0"><button class="link" type="button">Показать еще</button></div>
<div class="nothing" id="nothing" hidden><img src="assets/img/mama-confused.png" alt=""><h2>Ничего не нашлось</h2><p>Проверьте, нет ли опечатки, или попробуйте другое слово. А можно зайти через темы:</p><div class="nothing-themes">{themes}</div></div>
</div>
<script>window.SEARCH_INDEX = {json.dumps(idx, ensure_ascii=False)};</script>'''
    # телефон (01.12): поле поиска закреплено внизу над таб-баром; на поиске нет CatFish и блока рассылки
    page('poisk.html', 'Поиск', body, tab='search', cls='page-search', catfish=False)


def build_404():
    body = f'''<div class="wrap notfound">
  <div class="notfound-text"><div class="num">404</div><h1>Забыла, куда шла</h1><p>Такой страницы у нас нет: ее удалили, переименовали или в ссылку закралась опечатка. Попробуйте поиск или начните с главной.</p>
    <form class="search-form" action="poisk.html" role="search"><label class="field">{ICON['search']}<input type="search" name="q" placeholder="Поиск по НЭН" aria-label="Поиск по НЭН"></label><button class="btn" type="submit">Найти</button></form>
    <a class="btn light" href="index.html">На главную</a></div>
  <div class="notfound-pic"><img src="assets/img/mama-forgot.png" alt="Мама-опоссум чешет затылок"></div>
</div>'''
    page('404.html', 'Страница не найдена', body, catfish=False)


def clean_inline(node):
    """Оставляет в абзаце только текст, ссылки, выделения."""
    for t in node.find_all(True):
        if t.name == 'a':
            href = t.get('href', '#')
            if href.startswith('/'):
                href = 'https://n-e-n.ru' + href
            t.attrs = {'href': href, 'target': '_blank', 'rel': 'noopener'}
        elif t.name in ('b', 'strong', 'i', 'em', 'br'):
            t.attrs = {}
        else:
            t.unwrap()
    return node.decode_contents().strip()


RULE = '<div class="block rule"><span class="tail"></span></div>'


def more_read(titles):
    """Блок админки «Еще почитать по теме»: надзаголовок и ссылки на материалы через линию."""
    return ('<div class="block moreread"><span class="caps">Еще почитать по теме</span>'
            + ''.join(f'<a href="{ART}">{E(t)}</a>' for t in titles) + '</div>')


def article_body(a):
    soup = BeautifulSoup(a['html'], 'html.parser')
    root = soup
    out, plate = [], []
    experts = {e['slug']: e for e in D['experts']}

    def flush():
        if plate:
            out.append('<div class="block keyphrase"><span class="tail"></span>' + ''.join(f'<p>{x}</p>' for x in plate) + '</div>')
            plate.clear()

    def walk(node):
        for el in node.children:
            if not getattr(el, 'name', None):
                continue
            cls = el.get('class') or []
            if el.name == 'p' and 'white' in cls:
                plate.append(clean_inline(el))
                continue
            flush()
            if el.name == 'p':
                txt = clean_inline(el)
                if txt:
                    gap = next((c[7:] for c in cls if c in ('margin_m', 'margin_l', 'margin_xl')), '')
                    pc = ' '.join(x for x in ('big' if 'large' in cls else '', 'm-' + gap if gap else '') if x)
                    out.append(f'<p class="{pc}">{txt}</p>'.replace(' class=""', ''))
            elif el.name in ('h2', 'h3', 'h4'):
                out.append(f'<{el.name}>{clean_inline(el)}</{el.name}>')
            elif el.name in ('ul', 'ol'):
                lis = ''.join(f'<li>{clean_inline(li)}</li>' for li in el.find_all('li', recursive=False))
                out.append(f'<{el.name}>{lis}</{el.name}>')
            elif el.name == 'div' and 'expert' in cls:
                link = el.find('a', class_='expert-link')
                name = link.get_text(strip=True) if link else ''
                role_el = el.find('p', class_='title')
                role = role_el.get_text(' ', strip=True) if role_el else ''
                role = re.sub(r'\s+', ' ', role)
                role = re.sub(r'\s+([,.»])', r'\1', role).replace('« ', '«').rstrip(' .') 
                slug = (link.get('href', '').strip('/').split('/')[-1]) if link else ''
                pic = experts.get(slug, {}).get('img') or 'assets/img/anastasia.jpg'
                out.append(f'<div class="block expert-inline"><span class="tail"></span><div class="quote-who"><img src="{pic}" alt=""><div><a href="{expert_href(slug)}"><strong>{E(name)}</strong></a><span class="role">{E(role)}</span></div></div></div>')
            elif el.name == 'a' and 'suggested-material' in cls:
                t = el.find(class_='title')
                im = el.find('img')
                rel = D['tag'][0]
                out.append(f'<a class="block related" href="{ART}"><img src="{rel["img"]}" alt=""><div><span class="caps">По теме</span><h4>{E(t.get_text(strip=True) if t else rel["title"])}</h4><p class="lead">{E(rel["lead"])}</p></div></a>')
            elif el.name == 'hr':
                out.append(RULE)
            elif el.name == 'div' and 'more-read' in cls:
                links = [(a.get_text(' ', strip=True)) for a in el.find_all('a')]
                if links:
                    out.append(more_read(links))
            elif el.name == 'div' and 'blockquote' in cls:
                bq = el.find('blockquote')
                txt = bq.get_text(' ', strip=True) if bq else ''
                txt = re.sub(r'([a-zа-яё?.,»])([А-ЯЁ])', r'\1<br>\2', txt)
                out.append(f'<div class="block quote"><blockquote>{txt}</blockquote></div>')
            elif el.name == 'div':
                walk(el)

    walk(root)
    flush()
    # разделитель не ставится парой: если следом идет врезка со своим разделителем, линию редактора пропускаем
    out = [b for i, b in enumerate(out) if not (b == RULE and (i + 1 == len(out) or 'class="tail"' in out[i + 1][:90] or out[i + 1] == RULE))]
    return out


def build_article():
    a = D['article']
    blocks = article_body(a)
    # 02.12: «Так, стоп…» — цитата эксперта нового вида (01.12: без фото и плашки, зеркальный разделитель),
    # как в макете статьи; редакция разметила этот абзац плашкой, в образце показываем на нем новую цитату
    for i, b in enumerate(blocks):
        if 'block keyphrase' in b and 'Так, стоп' in b:
            q = b.replace('<div class="block keyphrase"><span class="tail"></span>', '', 1)[:-len('</div>')]
            blocks[i] = ('<div class="block equote" id="citata-eksperta"><blockquote>' + q + '</blockquote><span class="tail"></span>'
                         '<div class="quote-who"><a href="ekspert.html"><strong>Анна Мельникова</strong></a>'
                         '<span class="role">педагог-психолог, создатель приложения Midmoon</span></div></div>')
    # вставки своих элементов в текст, чтобы показать их в живой статье
    promo_i = max(4, len(blocks) // 2)
    blocks.insert(promo_i, '''<div class="block factoid"><div><div class="num">40</div><div class="unit">минут</div></div><p>Столько, по словам автора, спал днем ее сын. Пример фактоида: цифра, единица под ней и пояснение.</p></div>''')
    # 02.12: в образце показаны все элементы статьи, даже те, под которые в боевом тексте нет материала
    # (просьба Анастасии). Тексты этих врезок придуманы для образца.
    def at(pred, start=0):
        return next(i for i, b in enumerate(blocks) if i >= start and pred(b))
    hm = D['home']
    # таблица — в разделе про режим сна, после ключевой фразы
    i = at(lambda b: b.startswith('<h2>Робот'))
    blocks.insert(i + 4, '''<div class="block"><table class="table"><thead><tr><th>Возраст</th><th>Сон ночью</th><th>Сон днем</th></tr></thead><tbody><tr><td>0–3 месяца</td><td>8–9 часов</td><td>7–9 часов</td></tr><tr><td>4–12 месяцев</td><td>9–10 часов</td><td>4–5 часов</td></tr><tr><td>1–2 года</td><td>11 часов</td><td>2–3 часа</td></tr></tbody></table><p class="caption">Сколько в среднем спят дети в первые два года*</p></div>''')
    # пост из соцсетей — в разделе про одиночество
    i = at(lambda b: b.startswith('<h2>Вакуум'))
    blocks.insert(i + 3, '''<div class="block post"><div class="post-who"><img src="assets/img/mama-heart.png" alt=""><span><strong>Нет, это нормально</strong>Telegram · 12 ноября</span></div><p>Спросили подписчиц, что они делают в три часа ночи, пока кормят. Самый частый ответ: «Читаю НЭН и понимаю, что я не одна». Второй по частоте: «Плачу». Оба ответа нормальные.</p><a class="link" href="#" data-stub>Открыть в Telegram</a></div>''')
    # врезка теста — в конце раздела о темных мыслях
    i = at(lambda b: b.startswith('<h2>Физика'))
    blocks.insert(i, f'''<div class="block quiz"><div class="quiz-text"><span class="caps">Тест</span><h4>Какой вы родитель в три часа ночи?</h4><p>Семь вопросов, две минуты.</p><a class="btn" href="test.html">Пройти тест</a></div><img src="assets/img/mama-confused.png" alt=""></div>''')
    # картинка с подписью, H3 и H4 — в разделе «Физика боли и „мама для мамы“»
    i = at(lambda b: b.startswith('<h2>Физика'))
    blocks.insert(i + 2, f'''<figure class="block"><img src="{hm[24]['img']}" alt=""><figcaption class="caption">Недосып в первые месяцы копится неделями, и днем от него не спасают ни кофе, ни сериалы. Фото: архив НЭН</figcaption></figure>''')
    blocks.insert(i + 3, '<h3>Мама для мамы</h3>')
    blocks.insert(i + 5, '<h4>Что можно попросить у близких</h4>')
    blocks.insert(i + 6, '<p>Не «помогите чем-нибудь», а конкретное дело: забрать ребенка на час утром, приготовить ужин на два дня, посидеть рядом, пока вы кормите. На конкретную просьбу легче согласиться.</p>')
    # нумерованный список и видео — в разделе про внутреннюю опору
    i = at(lambda b: b.startswith('<h2>Твой личный'))
    blocks.insert(i + 3, '<p>Начать можно с трех простых шагов.</p>')
    blocks.insert(i + 4, '<ol><li>Назвать, что происходит: «Я злюсь, потому что не сплю третью ночь».</li><li>Сделать что-то для тела: выпить воды, опустить плечи, медленно выдохнуть.</li><li>Сказать себе то, что вы сказали бы подруге в такой же ночи.</li></ol>')
    j = at(lambda b: b.startswith('<h2>Счастье'))
    blocks.insert(j, f'''<div class="block"><div class="video"><button type="button" aria-label="Смотреть видео" data-stub>{ICON['play']}</button></div><p class="caption">Анна Мельникова о том, что говорить себе ночью, когда сил не осталось. Видео: НЭН</p></div>''')
    # галерея — в разделе про счастье в мелочах, после списка
    i = at(lambda b: b.startswith('<ul>'), at(lambda b: b.startswith('<h2>Счастье')))
    blocks.insert(i + 1, f'''<div class="block"><div class="gallery">{''.join(f'<img src="{hm[k]["img"]}" alt="">' for k in (24, 11, 17, 26))}</div><p class="caption">Микродозы счастья из писем читательниц. Фото: архив НЭН · 1 из 4</p></div>''')
    # в конце: частые вопросы, источники, примечания
    faq = [
        ('Нормально ли злиться на ребенка, который не спит?',
         'Да. Злость от недосыпа — частая реакция уставшего человека, она не делает вас плохой матерью. Важно не действовать на ее пике: положить ребенка в безопасное место, выйти на пару минут и подышать. Если злость пугает вас или не проходит, поговорите с психологом.'),
        ('Когда ночные пробуждения — повод идти к врачу?',
         'Частые пробуждения у младенцев обычны. Но если ребенок резко стал просыпаться чаще, плачет так, будто ему больно, плохо ест или у него температура, покажите его педиатру.'),
        ('Как понять, что усталость перешла в депрессию?',
         'Если плохое настроение держится больше двух недель, вы перестали радоваться всему, а не только ночам, или появились мысли, что ребенку будет лучше без вас, обратитесь к врачу или психологу сразу. Послеродовая депрессия лечится, и просить помощи нормально.'),
    ]
    qa = ''.join(f'''<details itemscope itemprop="mainEntity" itemtype="https://schema.org/Question"><summary><span itemprop="name">{E(q)}</span>{ICON['chev']}</summary><div class="answer" itemscope itemprop="acceptedAnswer" itemtype="https://schema.org/Answer"><p itemprop="text">{E(ans)}</p></div></details>''' for q, ans in faq)
    blocks.append(more_read([m['title'] for m in D['tag'][3:6]]))
    blocks.append('<h2 id="h-faq">Частые вопросы</h2>')
    blocks.append(f'<div class="block faq" itemscope itemtype="https://schema.org/FAQPage">{qa}</div>')
    blocks.append(f'''<details class="block sources"><summary>Источники · 3{ICON['chev']}</summary><ul><li><a href="#" data-stub>Название исследования о сне младенцев, журнал, год</a></li><li><a href="#" data-stub>Рекомендации о послеродовой депрессии, организация, год</a></li><li><a href="#" data-stub>Книга о материнской усталости, автор, год</a></li></ul></details>''')
    blocks.append('<div class="notes"><p>* Цифры в таблице условные, для образца. Ориентиры по сну именно вашего ребенка подскажет педиатр.</p><p>Материал впервые опубликован 22 апреля 2026 года и обновлен 2 декабря 2026 года.</p></div>')
    # оглавление: ссылки на все H2, сразу после карточки эксперта
    toc, n = [], 0
    for k, b in enumerate(blocks):
        if b.startswith('<h2>'):
            n += 1
            blocks[k] = b.replace('<h2>', f'<h2 id="h-{n}">', 1)
            toc.append((f'h-{n}', BeautifulSoup(b, 'html.parser').get_text()))
    toc.append(('h-faq', 'Частые вопросы'))
    items = ''.join(f'<li><a href="#{h}">{E(x)}</a></li>' for h, x in toc)
    blocks.insert(at(lambda b: 'block expert-inline' in b) + 1, f'<details class="block toc" open><summary>Содержание{ICON["chev"]}</summary><ol>{items}</ol></details>')
    tags = ''.join(f'<a class="tag" href="tema.html">#{E(t)}</a>' for t in a['tags'])
    nxt = D['tag'][1]
    side = f'''<aside class="a-side" aria-label="Баннеры">
  <a class="side-banner" href="{SCHOOL}"{EXT}><img src="assets/img/mama-run.png" alt=""><span class="caps">Школа НЭН</span><h4>Курс «Первый год»</h4><p>Одна строка о том, что получит родитель.</p><span class="btn">Посмотреть программу</span></a>
  <div class="ad ad-side"><span class="caps">Реклама · 300 × 600</span><small>Боковой баннер из прайс-листа. Нет рекламы — стоит свой продукт.</small></div>
  <a class="side-banner" href="{APP}"{EXT}><img src="assets/img/mama-car.png" alt=""><span class="caps">Приложение НЭН</span><h4>Приложение для родителей</h4><p>Одна строка о том, что получит родитель.</p><span class="btn">Скачать</span></a>
</aside>'''
    body = f'''<div class="ad ad-mobile-top"><span class="caps">Реклама · Mobile Top · 300 × 250</span><small>Между меню и заголовком</small></div>
<article>
<div class="wrap a-first">
  <figure class="a-cover"><img src="{a['cover']}" alt=""><figcaption>Иллюстрация: НЭН</figcaption></figure>
  <div class="a-title">
    <div class="a-title-top"><div class="a-tags">{tags}</div><h1>{E(a['title'])}</h1><p class="a-lead">{E(a['lead'])}</p></div>
    <div class="a-meta">
      <a class="a-author" href="avtor.html"><span><strong>{E(a['author'] or 'Редакция')}</strong>{date_ru(a['date'])} · обновлено 2 декабря 2026 · читать 9 минут</span></a>
      {share(False, 'top')}
    </div>
  </div>
</div>
<div class="wrap a-cols">
  {side}
  <div class="prose">
    {''.join(blocks)}
    <div class="a-end">
      <div class="a-tags">{tags}</div>
      {share()}
      <div><span class="tail"></span><a class="author-card" href="avtor.html" style="margin-top:24px"><img src="assets/img/anastasia.jpg" alt=""><div><strong>Анастасия Хачатурова</strong><p>Образец карточки автора: имя ведет на страницу со всеми материалами. У этой колонки на сайте автор указан как «Редакция».</p></div></a></div>
    </div>
  </div>
</div>
</article>
{promo('deep', 'Приложение НЭН', 'Хотите еще?', 'Одна строка о продукте: приложение для родителей.', 'Скачать приложение', 'assets/img/mama-car.png').replace('class="promo deep"', 'class="promo deep after"')}
<section class="wrap feed-next"><span class="tail"></span><span class="caps">Читайте дальше · лента подгружает материалы по тому же тегу</span>
  <a class="a-first" href="{ART}">
    <figure class="a-cover"><img src="{nxt['img']}" alt=""></figure>
    <div class="a-title"><div class="a-title-top"><div class="a-tags"><span class="tag">#{E(nxt['tag'])}</span></div><h2>{E(nxt['title'])}</h2><p class="a-lead">{E(nxt['lead'])}</p></div></div>
  </a>
</section>'''
    page('statya.html', a['title'], body)


def build_elements():
    ex = next(x for x in D['experts'] if x['img'] and x['count'] >= 5)
    g = [m['img'] for m in D['home'][5:9]]
    body = f'''<div class="wrap"><div class="demo prose">
<h1 class="vh">Элементы статьи</h1>
<p class="admark"><span class="caps" style="color:var(--accent)">Партнерский материал</span><br>Реклама. ООО «Название рекламодателя», ИНН 0000000000. erid: XXXXXXXXXXXX</p>
<p class="big">Крупный абзац. Им набирают лид в начале статьи и вступление к разделу: два-три предложения, которые читатель должен увидеть первыми.</p>
<p>Обычный абзац статьи со <a href="#" data-stub>ссылкой внутри текста</a>. На этой странице собраны все элементы, из которых редактор собирает материал. Наведите курсор на ссылки, кнопки и карточки: они реагируют.</p>
<details class="block toc" open><summary>Содержание{ICON['chev']}</summary><ol><li><a href="#h-2">Заголовок второго уровня</a></li><li><a href="#h-faq">Частые вопросы</a></li><li><a href="#h-native">Нативный материал</a></li></ol></details>
<h2 id="h-2">Заголовок второго уровня</h2>
<p class="m-l">Обычный абзац после заголовка второго уровня. После него редактор поставил большой отступ (L): расстояние до следующего абзаца больше обычного.</p>
<p>Отступ после абзаца редактор выбирает в админке: S — обычный, M, L и XL — больше.</p>
<h3>Заголовок третьего уровня</h3>
<p>Абзац стоит ближе к своему заголовку, чем к предыдущему тексту.</p>
<h4>Заголовок четвертого уровня</h4>
<p>Короткая подтема внутри раздела.</p>
<div class="block keyphrase"><span class="tail"></span><p>Ключевая фраза: главная мысль раздела, набранная крупно. Над ней стоит наш разделитель с уголком. В админке это параграф с подложкой.</p></div>
<p class="block tint" style="--tint:#D3EEFF">Абзац с цветной подложкой: цвет в админке выбрал редактор. Текст остается обычным, скругление 10.</p>
<p class="block tint" style="--tint-border:#E44B99">Абзац с цветной обводкой: то же самое, только контуром.</p>
<ul><li>Маркированный список: первый пункт.</li><li>Второй пункт, чуть длиннее, чтобы было видно перенос строки внутри пункта списка.</li><li>Третий пункт.</li></ul>
<ol><li>Нумерованный список: первый шаг.</li><li>Второй шаг.</li><li>Третий шаг.</li></ol>
<ul class="check"><li class="done">Чеклист: выполненный пункт.</li><li class="done">Второй пункт, длиннее, чтобы было видно перенос строки внутри пункта чеклиста.</li><li>Пункт без галочки.</li></ul>
<div class="block factoid"><div><div class="num">85%</div></div><p>Фактоид: крупно только цифра, рядом пояснение.</p></div>
<div class="block factoid"><div><div class="num">2,5</div><div class="unit">млн</div></div><p>Если у цифры есть единица или сокращение, они стоят отдельной строкой под цифрой.</p></div>
<div class="block equote" id="citata-eksperta"><blockquote>Цитата эксперта набрана акцентным шрифтом, без плашки, без фотографии и без кавычек-значков. Под текстом стоит наш разделитель в зеркальном виде: уголок слева ведет к имени и подписи.</blockquote><span class="tail"></span><div class="quote-who"><a href="{expert_href(ex['slug'])}"><strong>{E(ex['name'])}</strong></a><span class="role">{E(ex['role'])}</span></div></div>
<div class="block quote"><blockquote>Цитата без автора: прямая речь героя или фраза из письма читательницы. Она стоит на светлой плашке.</blockquote></div>
<div class="block expert-inline"><span class="tail"></span><div class="quote-who"><img src="{ex['img']}" alt=""><div><a href="{expert_href(ex['slug'])}"><strong>{E(ex['name'])}</strong></a><span class="role">{E(ex['role'])}. Карточка эксперта: над ней разделитель, имя ведет на страницу эксперта.</span></div></div></div>
<a class="block related" href="{ART}"><img src="{D['tag'][2]['img']}" alt=""><div><span class="caps">По теме</span><h4>{E(D['tag'][2]['title'])}</h4><p class="lead">{E(D['tag'][2]['lead'])}</p></div></a>
{more_read([m['title'] for m in D['tag'][3:6]])}
<p>Абзац перед разделителем. Редактор ставит разделитель между частями текста, когда заголовок не нужен.</p>
{RULE}
<p>Абзац после разделителя: это та же наша линия с уголком реплики.</p>
<figure class="block"><img src="{D['home'][6]['img']}" alt=""><figcaption class="caption">Подпись к картинке: что на ней и кто автор. Фото: имя фотографа / источник</figcaption></figure>
<div class="block"><div class="gallery">{''.join(f'<img src="{i}" alt="">' for i in g)}</div><p class="caption">Галерея листается вбок. Подпись к кадру и счетчик: 1 из 4</p></div>
<div class="block"><div class="video"><button type="button" aria-label="Смотреть видео" data-stub>{ICON['play']}</button></div><p class="caption">Подпись к видео: что в нем и откуда оно.</p></div>
<div class="block post"><div class="post-who"><img src="{D['home'][7]['img']}" alt=""><span><strong>Название канала</strong>Telegram · 12 ноября</span></div><p>Текст поста в несколько строк. Встроенный пост выглядит одинаково для любой соцсети: автор, дата, текст и ссылка на оригинал.</p><a class="link" href="#" data-stub>Открыть в Telegram</a></div>
<div class="block"><table class="table"><thead><tr><th>Возраст</th><th>Сон ночью</th><th>Сон днем</th></tr></thead><tbody><tr><td>0–3 месяца</td><td>8–9 часов</td><td>7–9 часов</td></tr><tr><td>4–12 месяцев</td><td>9–10 часов</td><td>4–5 часов</td></tr><tr><td>1–2 года</td><td>11 часов</td><td>2–3 часа</td></tr></tbody></table><p class="caption">Цифры в таблице условные.</p></div>
<div class="block quiz"><div class="quiz-text"><span class="caps">Тест</span><h4>Какой вы родитель в три часа ночи?</h4><p>Семь вопросов, две минуты.</p><a class="btn" href="test.html">Пройти тест</a></div><img src="assets/img/mama-confused.png" alt=""></div>
<h2 id="h-faq">Частые вопросы</h2>
<div class="block faq" itemscope itemtype="https://schema.org/FAQPage"><details itemscope itemprop="mainEntity" itemtype="https://schema.org/Question"><summary><span itemprop="name">Вопрос читателя, на который статья отвечает коротко?</span>{ICON['chev']}</summary><div class="answer" itemscope itemprop="acceptedAnswer" itemtype="https://schema.org/Answer"><p itemprop="text">Ответ набран обычным текстом статьи. Вопросы закрыты, пока читатель не нажмет: так длинный блок не раздвигает материал.</p></div></details><details itemscope itemprop="mainEntity" itemtype="https://schema.org/Question"><summary><span itemprop="name">Длинный вопрос в две строки, потому что редакция формулирует вопросы так, как их задают в поиске?</span>{ICON['chev']}</summary><div class="answer" itemscope itemprop="acceptedAnswer" itemtype="https://schema.org/Answer"><p itemprop="text">Заголовок вопроса переносится на вторую строку и не обрезается, стрелка остается справа у первой строки.</p></div></details><details itemscope itemprop="mainEntity" itemtype="https://schema.org/Question"><summary><span itemprop="name">Сколько вопросов может быть в блоке?</span>{ICON['chev']}</summary><div class="answer" itemscope itemprop="acceptedAnswer" itemtype="https://schema.org/Answer"><p itemprop="text">Сколько нужно редакции. В ответе могут стоять ссылки, списки и несколько абзацев.</p></div></details></div>
<details class="block sources"><summary>Источники · 3{ICON['chev']}</summary><ul><li><a href="#" data-stub>Название исследования или статьи, издание, год</a></li><li><a href="#" data-stub>Название второго источника, организация, год</a></li><li><a href="#" data-stub>Название третьего источника, автор, год</a></li></ul></details>
<h2 class="demo-title" id="h-native">Нативный материал</h2>
<p>Нативный материал собирается из тех же элементов. Меняются только цвета плашек и кнопок под брендбук клиента.</p>
<div class="block partner"><span class="caps">Плашка партнера · наши цвета</span><h4>Заголовок плашки партнера</h4><p>Текст плашки в две-три строки о продукте клиента.</p><a class="btn" href="#" data-stub>Кнопка</a></div>
<div class="block partner" style="--brand-plate:#E8F1FF;--brand-text:#0E1B3D;--brand-btn:#1F5BFF;--brand-btn-text:#fff"><span class="caps" style="color:inherit">Бренд А</span><h4>Те же элементы в цветах бренда</h4><p>Текст плашки в две-три строки о продукте клиента.</p><a class="btn" href="#" data-stub>Кнопка в цвете бренда</a></div>
<div class="block partner" style="--brand-plate:#FFF1D6;--brand-text:#3B2400;--brand-btn:#FF7A00;--brand-btn-text:#1E1838"><span class="caps" style="color:inherit">Бренд Б</span><h4>И еще один бренд</h4><p>Текст плашки в две-три строки о продукте клиента.</p><a class="btn" href="#" data-stub>Кнопка в цвете бренда</a></div>
<div class="notes"><p>* Принадлежит компании Meta, которая признана экстремистской организацией и запрещена в России.</p><p>** Организация признана нежелательной, ее деятельность в России запрещена.</p><p>Материал впервые опубликован 14 марта 2023 года и обновлен 30 ноября 2026 года.</p></div>
</div></div>'''
    page('elementy.html', 'Элементы статьи', body)


# ---------- тест (02.12) ----------
# Проба 208:720 (страница «Пробы» старого файла Фигмы), одобрена 02.12. Данные — тест «Какой вы пионер?» из архива
# (data/quiz.json). Все вопросы, пояснения и результаты собираются в HTML сразу (типограф, без мигания),
# а site.js показывает их по одному.
def plural_q(n):
    if n % 10 == 1 and n % 100 != 11:
        return 'вопрос'
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return 'вопроса'
    return 'вопросов'


def build_test():
    q = json.load(open(os.path.join(ROOT, 'data', 'quiz.json'), encoding='utf-8'))
    n = len(q['questions'])
    check = svg('<path d="M5 12.5l4.5 4.5L19 7.5" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>', cls='icon i-ok')
    cross = svg('<path d="M6.5 6.5l11 11M17.5 6.5l-11 11" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>', cls='icon i-no')
    qs = ''
    for k, qq in enumerate(q['questions']):
        opts = ''.join(f'<button class="qz-opt" type="button" data-correct="{int(o["correct"])}" data-i="{j}"><span>{E(o["text"])}</span>{check}{cross}</button>'
                       for j, o in enumerate(qq['options']))
        resp = ''.join(f'<p class="qz-response" data-for="{j}" hidden>{E(o["response"])}</p>' for j, o in enumerate(qq['options']) if o['response'])
        nxt = 'Узнать результат' if k == n - 1 else 'Следующий вопрос'
        qs += (f'<section class="qz-q" data-q="{k}" hidden><h2 class="qz-question" tabindex="-1">{E(qq["text"])}</h2>'
               f'<div class="qz-options">{opts}</div>{resp}<button class="btn qz-next" type="button" hidden>{nxt}</button></section>')
    res = ''
    for r in q['results']:
        res += (f'<div class="qz-res" data-min="{r["min"]}" data-max="{r["max"]}" hidden><img src="{r["img"]}" alt="">'
                f'<div class="qz-res-text"><h2>{E(r["title"])}</h2><p>{E(r["text"])}</p>{share(True, "", "Поделиться результатом")}'
                '<button class="btn light" type="button" data-quiz-retry>Пройти еще раз</button></div></div>')
    others = ''
    for o in q['others']:
        others += (f'<div class="tile-col"><article class="card f-32">'
                   f'<a class="card-img" href="{o["url"]}"{EXT} tabindex="-1" aria-hidden="true"><img src="{o["img"]}" alt="" loading="lazy"></a>'
                   f'<a class="tag" href="test.html">#тесты</a><h3><a href="{o["url"]}"{EXT}>{E(o["title"])}</a></h3>'
                   f'<p class="lead">{o["n"]} {plural_q(o["n"])}</p></article></div>')
    side = (f'<aside class="a-side" aria-label="Баннеры"><a class="side-banner" href="{SCHOOL}"{EXT}><img src="assets/img/mama-run.png" alt="">'
            '<span class="caps">Школа НЭН</span><h4>Курс «Первый год»</h4><p>Одна строка о том, что получит родитель.</p>'
            '<span class="btn">Посмотреть программу</span></a></aside>')
    body = f"""<article class="qz-page">
<div class="wrap a-first qz-start">
  <figure class="a-cover"><img src="{q['cover']}" alt="" style="object-position:28% 50%"><figcaption>Иллюстрация: НЭН</figcaption></figure>
  <div class="a-title">
    <div class="a-title-top"><div class="a-tags"><a class="tag" href="test.html">#тесты</a></div><h1>{E(q['title'])}</h1><p class="a-lead">{E(q['intro'])}</p></div>
    <div class="qz-go">
      <button class="btn" type="button" data-quiz-start>Начать тест</button>
      {share()}
    </div>
  </div>
</div>
<div class="wrap a-cols" id="quiz-wrap" hidden>
  {side}
  <div class="qz" id="quiz">
    <p class="vh" id="qz-live" aria-live="polite"></p>
    <div class="qz-progress"><span class="qz-num">Вопрос <b>1</b> из {n}</span><span class="qz-bar"><i></i></span></div>
    {qs}
    <section class="qz-result" hidden>
      <span class="caps" id="qz-result-h" tabindex="-1">Ваш результат</span>
      <div class="qz-score"><b>0</b> из {n}</div>
      {res}
    </section>
  </div>
</div>
</article>
<section class="wrap qz-more"><h2>Другие тесты</h2></section>
<section class="wrap tile qz-tile">{others}</section>"""
    page('test.html', q['title'], body, catfish=False)


# ---------- О нас (10.12) ----------
# Отдельная страница вместо n-e-n.ru/about/. Текст собран из юбилейного письма и блока цифр (док «НЭН 10 лет —
# тексты лендинга», «Вкладка 1»). Цифры: материалы и прочтения — архив на 16.11.2026 (счетчик CMS, опубликованные),
# читатели за год — Метрика 30.11.2025–29.11.2026, эксперты — число страниц экспертов в прототипе.
ABOUT_Q = [
    'Папа сам меняет подгузники. Это подвиг?',
    'Кормлю ребенка грудью в кафе. Это неприлично?',
    'Закрылась от детей в ванной и сижу. Я плохая мать?',
    'Ребенок третий месяц ест одни макароны. Я все испортила?',
    'Подросток отвечает только «норм» и «отстань». Мы его потеряли?',
    'В сорок лет хочу сменить профессию. Я сошла с ума?',
]
ABOUT_FACTS = [
    ('10', 'лет', 'не спим вместе с вами'),
    ('12 600', 'материалов', 'от первого зуба у ребенка до первого седого волоса у мамы'),
    ('81', 'млн прочтений', 'подозреваем, что половина случилась в три часа ночи'),
    ('4,6', 'млн читателей за год', 'мамы, папы, бабушки, дедушки и просто сочувствующие'),
    (None, 'экспертов', 'отвечали на наши странные и неудобные вопросы'),
    ('2 700', 'колонок и личных историй', 'трогательных, смешных и душераздирающих. Все — в самое сердечко!'),
]
ABOUT_THEN = [
    ('«Кормить грудью в общественном месте? Дичь!»', 'Дичь — стыдить за это женщину. Мы за то, чтобы мест для кормления было больше. Но если ребенок голоден прямо сейчас, пусть ест где угодно.'),
    ('«Папа помогает».', 'Помогает соседка, когда поливает цветы. Папа — такой же родитель.'),
    ('«Сами рожали? Грудью кормите?»', '*Хохоча, убежали в закат.'),
]
ABOUT_YEARS = [
    ('2016', '5 декабря выходит первый текст НЭН. Спать с тех пор не ложились.'),
    ('2017', 'НЭН закрывается. И… чудесным образом получает второй шанс! Да‑да, мы как тот самый младенец, который уснул и тут же открыл глаза: так просто не сдадимся.'),
    ('2018', 'Даешь включенных отцов! Заводим большую дискуссию о том, что папа не «помогает маме», а точно так же, как и она, занимается воспитанием ребенка.'),
    ('2019', 'Хотим знать все: исследуем правила воспитания в других странах, изучаем роды в Средневековье, влюбляемся в доказательную медицину.'),
    ('2020', 'Вместе проживаем пандемию и поддерживаем друг друга изо всех сил. Стараемся найти посреди этого хаоса что-то хорошее.'),
    ('2021', 'Скандалим на весь интернет! Кормить грудью в ресторане? Да! Лететь с младенцем на другой конец света? Легко! Носить ребенка в слинге? Почему бы и нет!'),
    ('2022', 'Держимся и ищем новые смыслы.'),
    ('2023', 'Пишем про все, что нам (и вам!) интересно, и чем сложнее тема, тем лучше.'),
    ('2024', 'Помним, что родители — тоже люди. Рассказываем, как уложить ребенка спать, а заодно — как заработать деньги и сменить специальность.'),
    ('2025', 'Учимся жить в новой реальности, в которой дети чуть ли не рождаются с телефоном в руках, а навайбкодить приложение может даже бабушка.'),
    ('2026', 'Нам десять! За эти годы мы с читателями стали семьей: сначала поругались, потом поплакали, потом помирились и признались друг другу в любви.'),
]
ABOUT_LIST = [
    ('Школа', SCHOOL, 'Онлайн-курсы для родителей: про беременность, первый год с младенцем, подростков и о том, как перестать кричать на детей.'),
    ('Клуб', CLUB, 'Сообщество, где мамы и папы разговаривают друг с другом и с экспертами.'),
    ('Приложение', APP, 'Дневник, который помнит о ребенке все, даже когда вы забыли.'),
    ('Подкаст', 'https://n-e-n.ru/net-eto-nenorm-truecrime-podcast/', 'Тру-крайм «Нет, это ненормально»: страшные истории про родителей и детей. Включайте, когда дети уснут.'),
    ('Игры и каталоги', 'proekty.html', 'Каталог на 1592 имени, «Нытошная», где можно анонимно выговориться за десять секунд, раскраски и проект «Хватит бить детей».'),
]
# цвета логотипов в перебивке, по строкам: светлые и насыщенные чередуются, соседние по вертикали не совпадают.
# На телефоне видны первые четыре маленьких и первые два больших.
_PAPER, _PINK, _LAV, _INDIGO, _SKY, _VIOLET = '#F9F7F1', '#E44B99', '#CDB7EB', '#6A70D7', '#D3EEFF', '#8052CD'
ABOUT_LOGO_ROWS = [
    ('small', [_PAPER, _PINK, _LAV, _INDIGO, _SKY, _VIOLET, _PAPER, _PINK]),
    ('large', [_SKY, _VIOLET, _PINK, _PAPER]),
    ('small', [_LAV, _INDIGO, _PAPER, _PINK, _VIOLET, _SKY, _LAV, _INDIGO]),
]


def build_about():
    on = ' class="on"'  # вне f-строки: обратный слеш внутри нее не работает в Python 3.9 на лаптопе
    qs = ''.join(f'<p{on if i == 0 else ""}>«{E(q)}»</p>' for i, q in enumerate(ABOUT_Q))
    facts = ''
    for num, unit, text in ABOUT_FACTS:
        facts += f'<div class="ab-fact"><div class="num">{num or len(P)}</div><div class="unit">{unit}</div><p>{text}</p></div>'
    then = ''.join(f'<div class="ab-pair"><p class="was"><span class="caps">Тогда</span>{E(a)}</p><p class="now"><span class="caps">Сейчас</span>{E(b)}</p></div>' for a, b in ABOUT_THEN)
    years = ''.join(f'<li><span class="y">{y}</span><p>{E(t)}</p></li>' for y, t in ABOUT_YEARS)
    lst = ''
    for name, url, text in ABOUT_LIST:
        ext = EXT if url.startswith('http') else ''
        lst += f'<li><h3><a href="{url}"{ext}>{name}</a></h3><p>{E(text)}</p></li>'
    # логотип описан один раз (symbol), в перебивке на него ссылаются: страница не тяжелеет от двадцати копий
    band = '<svg width="0" height="0" style="position:absolute"><symbol id="ab-logo" viewBox="0 0 89 40">' + re.sub(r'^<svg[^>]*>|</svg>\s*$', '', LOGO.strip()) + '</symbol></svg>'
    for cls, colors in ABOUT_LOGO_ROWS:
        band += f'<div class="ab-logos-row {cls}">' + ''.join(f'<span style="color:{c}"><svg viewBox="0 0 89 40"><use href="#ab-logo"/></svg></span>' for c in colors) + '</div>'
    n_exp = len(P)
    body = f"""<div class="about">
<section class="wrap ab-hero">
  <div class="ab-hero-text">
    <h1 class="caps">О нас. НЭН — медиа для родителей</h1>
    <div class="ab-q" data-rotate>{qs}</div>
    <p class="ab-answer">Нет, это нормально</p>
    <p class="ab-lead">Так мы отвечаем родителям с 2016 года. НЭН — медиа о том, как растить детей и не потерять при этом себя: от первой мысли «а не завести ли нам ребенка?» до подросткового бунта. Пишем без занудства и осуждения, сверяем советы с врачами и психологами и шутим так, как шутят люди, которые давно не высыпаются.</p>
  </div>
  <div class="ab-hero-pic"><img src="assets/img/mama-run.png" alt="Мама-опоссум бежит с карманными часами в руке, на ней едут трое детей"></div>
</section>

<section class="wrap ab-nums">
  <h2 class="caps">НЭН в цифрах</h2>
  <p class="ab-display">Тысячи текстов, миллионы прочтений и несколько поколений детей, которые выросли у нас на глазах (а у вас — на руках)</p>
  <div class="ab-facts">{facts}</div>
</section>

<section class="wrap ab-sec">
  <h2 class="caps ab-label">Что такое НЭН</h2>
  <div class="ab-body">
    <p class="ab-display">Сначала были колики. Потом нас было уже не остановить</p>
    <div class="prose">
      <p class="big">НЭН расшифровывается как «Нет, это нормально». В 2016 году мы запустились как первое в России медиа в поддержку родителей и вместе с читателями проходили бессонные ночи, зубы, первый прикорм и другие уровни этого увлекательного квеста.</p>
      <p>Мы не боялись задавать вопросы, на которые ни у кого не было ответов. Что значит быть хорошим родителем? И каково это — чувствовать себя родителем «так себе»? Где пандусы? Можно ли кормить грудью в ресторане? (Да!) Должны ли отцы менять подгузники? (Конечно!) Нам говорили: «Вот в наше время такого не писали, совсем распоясались!» — а мы продолжали делать то, что считали нужным.</p>
      <p>Потом младенцы наших читателей пошли в школу, и нас стали спрашивать о другом: вместо прикорма и прививок — как не беситься, когда подросток хлопает дверью, и что делать с кризисом среднего возраста. Поэтому сегодня мы пишем еще и о том, как заработать, найти друзей после тридцати, сменить профессию и решиться на то, о чем всегда мечталось.</p>
      <p>А еще мы десять лет наблюдаем, как растут дети Натальи Водяновой и что происходит в семье Тепляковых, выясняем, какими отцами были знаменитые актеры, писатели и режиссеры, и беремся за то, о чем принято молчать: домашние роды, суррогатное материнство, родильный туризм. Если тема сложная, нам туда надо.</p>
    </div>
  </div>
</section>

<section class="wrap ab-sec">
  <h2 class="caps ab-label">Как менялось родительство</h2>
  <div class="ab-body">
    <p class="ab-display">Помните, о чем спорили десять лет назад?</p>
    <div class="ab-then">{then}</div>
    <p class="ab-after">Одно за это время не изменилось: маме и папе по-прежнему нужно знать, что они не одни.</p>
  </div>
</section>

<section class="ab-logos" aria-hidden="true"><div class="wrap">{band}</div></section>

<section class="wrap ab-sec">
  <h2 class="caps ab-label">НЭН — 10 лет</h2>
  <div class="ab-body">
    <p class="ab-display">Развиваемся как по книжке</p>
    <div class="prose">
      <p class="big">В декабре 2026 года нам исполнилось десять. Про детей этого возраста обычно пишут так:</p>
      <div class="block quote"><blockquote>Растет самостоятельность: со многим ребенок уже способен справиться сам, но ваша поддержка ему по-прежнему необходима. Лобные доли еще созревают. Они отвечают за самоконтроль и планирование, поэтому эмоции могут захлестывать.</blockquote></div>
      <p>Что ж, надо признать: все сходится. Мы чувствовали себя то слишком взрослыми, то совсем неопытными, бурно реагировали на критику, сравнивали себя с другими и иногда стеснялись собственных старых текстов («ну мааам, удали!»).</p>
      <p>Вместе с вами мы осваивали соцсети, наблюдали за трендами и пытались их повторять, поддерживали друг друга во время самоизоляции и в другие непростые времена. Дружили, ругались, мирились, разочаровывались, учились говорить «нет» и «не знаю».</p>
    </div>
    <h3 class="ab-h3">Как мы росли</h3>
    <ol class="ab-years">{years}</ol>
  </div>
</section>

<section class="promo lilac ab-promo">
  <div class="wrap">
    <div class="promo-pic"><img src="assets/img/mama-car.png" alt="" loading="lazy"></div>
    <div class="promo-text"><span class="caps">Юбилейный проект</span><h2>Машина времени</h2><p>14 глав о том, как менялось родительство с 2016 года, и игры, ради которых стоит уложить детей пораньше.</p><a class="btn dark" href="https://n-e-n.ru/10-years/"{EXT}>Прокатиться</a></div>
  </div>
</section>

<section class="wrap ab-sec">
  <h2 class="caps ab-label">Проекты НЭН</h2>
  <div class="ab-body">
    <p class="ab-display">Одними текстами дело не обошлось</p>
    <ul class="ab-list">{lst}</ul>
  </div>
</section>

<section class="wrap ab-sec">
  <h2 class="caps ab-label">Редакция</h2>
  <div class="ab-body">
    <p class="ab-display">Кто все это пишет</p>
    <div class="prose">
      <p>НЭН делает команда под руководством издателя и главного редактора <a href="avtor.html">Анастасии Хачатуровой</a>. Не ошибиться нам помогают {n_exp} {plural(n_exp, ['эксперт', 'эксперта', 'экспертов'])}: врачи, психологи, юристы и педагоги.</p>
    </div>
    <p class="ab-links"><a class="link" href="eksperty.html">Эксперты</a><a class="link" href="https://n-e-n.ru/reklama/"{EXT}>Реклама</a><a class="link" href="https://n-e-n.ru/recruiting/"{EXT}>Работа в НЭН</a><a class="link" href="https://n-e-n.ru/contacts/"{EXT}>Контакты</a></p>
    <div class="ab-bye"><span class="tail"></span><p>Мечтаем встретить вместе с вами наше совершеннолетие, пережить все кризисы и увидеть внуков.</p><p class="ab-sign" aria-label="Ваш НЭН">Ваш {LOGO}</p></div>
  </div>
</section>
</div>"""
    desc = 'НЭН («Нет, это нормально») — медиа для родителей с 2016 года. Кто мы, о чем пишем, сколько нас читают и что у нас есть кроме текстов.'
    page('o-nas.html', 'О нас', body, cls='page-about', head=f'<meta name="description" content="{E(desc)}">\n')



if __name__ == '__main__':
    build_home(); build_tag(); build_author(); build_experts(); build_expert(); build_projects(); build_search(); build_404(); build_article(); build_elements(); build_test(); build_about()
