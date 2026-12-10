// Тестовая версия редизайна НЭН: меню, раскрывашки, ленты на главной, тест, поиск, фильтр экспертов.
(function () {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  // плавная прокрутка только если в системе не включено «уменьшить движение»
  const smooth = window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth';

  // ---- примерка палитры (03.12): новая по умолчанию, прежняя для сравнения; выбор запоминается
  $$('[data-palette-switch]').forEach(b => {
    const root = document.documentElement;
    const label = () => { b.textContent = root.dataset.palette === 'old' ? 'Показать новую палитру' : 'Показать прежнюю палитру'; };
    label();
    b.addEventListener('click', () => {
      const old = root.dataset.palette === 'old';
      if (old) delete root.dataset.palette; else root.dataset.palette = 'old';
      try { localStorage.setItem('nen-palette', old ? 'new' : 'old'); } catch (e) {}
      label();
    });
  });

  // ---- оглавление: на телефоне свернуто, на десктопе раскрыто
  if (window.matchMedia('(max-width: 767px)').matches) document.querySelectorAll('.toc').forEach(d => { d.open = false; });

  // ---- меню
  // бургер два: в шапке (десктоп) и в таб-баре (телефон)
  const header = $('#header'), menu = $('#menu'), burgers = $$('.burger');
  const placeMenu = () => {
    const bottom = header.getBoundingClientRect().bottom;
    menu.style.top = bottom + 'px';
    menu.style.maxHeight = 'calc(100vh - ' + bottom + 'px)';
  };
  let lastBurger = null;
  const setMenu = (open) => {
    const was = document.body.classList.contains('menu-open');
    document.body.classList.toggle('menu-open', open);
    document.body.classList.toggle('locked', open);
    burgers.forEach(b => {
      b.setAttribute('aria-expanded', open);
      b.setAttribute('aria-label', open ? 'Закрыть меню' : 'Меню');
    });
    $$('main, .footer').forEach(el => { el.inert = open; });
    if (open) {
      placeMenu();
      const first = $$('a, input, summary', menu).find(el => el.offsetParent);
      if (first) first.focus({ preventScroll: true });
    } else if (was && lastBurger) lastBurger.focus({ preventScroll: true });
  };
  burgers.forEach(b => b.addEventListener('click', () => { lastBurger = b; setMenu(!document.body.classList.contains('menu-open')); }));
  $$('[data-close-menu]').forEach(el => el.addEventListener('click', () => setMenu(false)));
  document.addEventListener('keydown', e => { if (e.key === 'Escape') setMenu(false); });
  window.addEventListener('resize', () => { if (document.body.classList.contains('menu-open')) placeMenu(); });

  // ---- заглушки: страниц, которых нет в тесте
  const toast = $('#toast');
  let timer;
  const say = (text) => {
    toast.textContent = text;
    toast.hidden = false;
    clearTimeout(timer);
    timer = setTimeout(() => { toast.hidden = true; }, 2200);
  };
  document.addEventListener('click', e => {
    const stub = e.target.closest('[data-stub]');
    if (stub) { e.preventDefault(); say('В тестовой версии этой страницы нет'); return; }
    const copy = e.target.closest('[data-copy]');
    if (copy) {
      e.preventDefault();
      if (navigator.clipboard) navigator.clipboard.writeText(location.href);
      say('Ссылка скопирована');
    }
  });
  $$('[data-stub-form]').forEach(f => f.addEventListener('submit', e => { e.preventDefault(); say('В тестовой версии подписка не работает'); }));

  // ---- нижняя реклама на телефоне
  $$('[data-close-catfish]').forEach(b => b.addEventListener('click', () => document.body.classList.remove('has-catfish')));

  // ---- ленты на главной (спецпроекты, проекты НЭН): стрелки листают на ширину видимых карточек, на краях гаснут;
  // если все карточки помещаются в ширину, стрелок нет
  $$('.specs').forEach(sec => {
    const track = $('[data-specs]', sec), arrows = $$('.spec-arrow', sec), nav = $('.specs-nav', sec);
    const card = track && $('.spec', track);
    if (!card) return;
    const step = () => {
      const cs = getComputedStyle(track), gap = parseFloat(cs.columnGap) || 0, w = card.offsetWidth + gap;
      return Math.max(1, Math.floor((track.clientWidth - 2 * parseFloat(cs.paddingLeft) + gap) / w)) * w;
    };
    const sync = () => {
      const max = track.scrollWidth - track.clientWidth - 2;
      if (nav) nav.hidden = max <= 0;
      arrows.forEach(b => { b.disabled = b.dataset.dir < 0 ? track.scrollLeft <= 2 : track.scrollLeft >= max; });
    };
    arrows.forEach(b => b.addEventListener('click', () => track.scrollBy({ left: b.dataset.dir * step(), behavior: smooth })));
    track.addEventListener('scroll', sync, { passive: true });
    window.addEventListener('resize', sync);
    sync();
  });

  // ---- тест: вопросы по одному, после ответа — верно/неверно и пояснение, в конце результат по числу верных
  const quiz = $('#quiz'), quizWrap = $('#quiz-wrap');
  if (quiz && quizWrap) {
    const qs = $$('.qz-q', quiz), total = qs.length, prog = $('.qz-progress', quiz), num = $('.qz-num b', quiz), bar = $('.qz-bar i', quiz), result = $('.qz-result', quiz);
    let score = 0;
    const top = () => quizWrap.scrollIntoView({ behavior: smooth, block: 'start' });
    const live = $('#qz-live', quiz);
    const reset = () => { score = 0; qs.forEach(q => { q.classList.remove('answered'); $$('.qz-opt', q).forEach(o => { o.classList.remove('is-correct', 'is-wrong'); o.removeAttribute('aria-disabled'); }); $$('.qz-response', q).forEach(r => { r.hidden = true; }); $('.qz-next', q).hidden = true; }); };
    const show = k => { qs.forEach((q, j) => { q.hidden = j !== k; }); prog.hidden = false; result.hidden = true; num.textContent = k + 1; bar.style.width = ((k + 1) / total * 100) + '%'; live.textContent = ''; $('.qz-question', qs[k]).focus({ preventScroll: true }); };
    const finish = () => { qs.forEach(q => { q.hidden = true; }); prog.hidden = true; result.hidden = false; $('.qz-score b', result).textContent = score; $$('.qz-res', result).forEach(r => { r.hidden = !(score >= +r.dataset.min && score <= +r.dataset.max); }); $('#qz-result-h', result).focus({ preventScroll: true }); top(); };
    const start = () => { quizWrap.hidden = false; reset(); show(0); top(); };
    const txt = el => el ? el.textContent.trim() : '';
    $$('[data-quiz-start], [data-quiz-retry]').forEach(b => b.addEventListener('click', start));
    qs.forEach((q, k) => {
      const opts = $$('.qz-opt', q);
      opts.forEach(o => o.addEventListener('click', () => {
        if (q.classList.contains('answered')) return;
        q.classList.add('answered');
        const ok = o.dataset.correct === '1';
        if (ok) score++;
        o.classList.add(ok ? 'is-correct' : 'is-wrong');
        opts.forEach(x => { if (x.dataset.correct === '1') x.classList.add('is-correct'); x.setAttribute('aria-disabled', 'true'); });
        const r = $(`.qz-response[data-for="${o.dataset.i}"]`, q); if (r) r.hidden = false;
        // верно или неверно — не только цветом: текст для экранных дикторов
        const right = opts.find(x => x.dataset.correct === '1');
        live.textContent = (ok ? 'Верно. ' : 'Неверно. Правильный ответ: ' + txt(right) + '. ') + txt(r);
        const next = $('.qz-next', q); next.hidden = false;
      }));
      $('.qz-next', q).addEventListener('click', () => { if (k + 1 < total) { show(k + 1); top(); } else finish(); });
    });
  }

  const plural = (n, f) => { const a = n % 10, b = n % 100; return a === 1 && b !== 11 ? f[0] : (a >= 2 && a <= 4 && (b < 12 || b > 14)) ? f[1] : f[2]; };

  // ---- эксперты: поиск и переключатель
  const grid = $('#experts');
  if (grid) {
    const cards = $$('.expert', grid), q = $('#expert-q'), count = $('#expert-count'), empty = $('#experts-empty');
    let filter = 'all';
    const apply = () => {
      const s = q.value.trim().toLowerCase();
      let n = 0;
      cards.forEach(c => {
        const ok = (filter === 'all' || c.dataset[filter] === '1') && (!s || c.dataset.name.includes(s));
        c.hidden = !ok;
        if (ok) n++;
      });
      count.textContent = n + ' ' + plural(n, ['эксперт', 'эксперта', 'экспертов']);
      empty.hidden = n > 0;
    };
    q.addEventListener('input', apply);
    $$('.switch button').forEach(b => b.addEventListener('click', () => {
      filter = b.dataset.filter;
      $$('.switch button').forEach(x => x.setAttribute('aria-pressed', x === b));
      apply();
    }));
  }

  // ---- поиск по материалам
  const results = $('#results');
  if (results && window.SEARCH_INDEX) {
    const input = $('#q'), count = $('#search-count'), nothing = $('#nothing');
    const hint = count.textContent;
    const esc = s => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    const more = $('#results-more');
    const norm = t => t.replace(/\u00a0/g, ' ').toLowerCase();
    const card = m => `<article class="result">
  <span class="tail card-tail" aria-hidden="true"></span><a class="card-img" href="statya.html" tabindex="-1" aria-hidden="true"><img src="${m.i}" alt="" loading="lazy"></a>
  <div class="result-text"><a class="tag" href="tema.html">#${esc(m.g)}</a><h3><a href="statya.html">${esc(m.t)}</a></h3><p class="lead">${esc(m.l)}</p>${m.d ? `<p class="date">${m.d}</p>` : ''}</div>
</article>`;
    let found = [], shown = 0;
    const page = () => {
      results.insertAdjacentHTML('beforeend', found.slice(shown, shown + 20).map(card).join(''));
      shown = Math.min(found.length, shown + 20);
      more.hidden = shown >= found.length;
    };
    more.querySelector('button').addEventListener('click', page);
    const run = (text) => {
      const s = norm(text.trim());
      results.innerHTML = '';
      nothing.hidden = true; more.hidden = true; found = []; shown = 0;
      if (!s) { count.textContent = hint; return; }
      const stem = s.length > 4 ? s.slice(0, -2) : s;
      found = window.SEARCH_INDEX.filter(m => norm(m.t + ' ' + m.l + ' ' + m.g).includes(stem));
      if (!found.length) { count.textContent = ''; nothing.hidden = false; return; }
      count.textContent = (found.length === 1 ? 'Нашелся ' : 'Нашлось ') + found.length + ' ' + plural(found.length, ['материал', 'материала', 'материалов']);
      page();
    };
    const q0 = new URLSearchParams(location.search).get('q') || '';
    input.value = q0;
    run(q0);
    input.addEventListener('input', () => run(input.value));
  }
  // ---- О нас: вопросы в первом экране сменяют друг друга; перебивка из логотипов сдвигается при прокрутке
  const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const rot = $('[data-rotate]');
  if (rot && !still && rot.children.length > 1) {
    const items = [...rot.children];
    let i = 0;
    setInterval(() => {
      if (document.hidden) return;
      items[i].classList.remove('on');
      i = (i + 1) % items.length;
      items[i].classList.add('on');
    }, 3600);
  }
  const band = $('.ab-logos');
  if (band && !still) {
    let wait = false;
    const place = () => {
      wait = false;
      const r = band.getBoundingClientRect(), vh = window.innerHeight;
      const p = ((r.top + r.height / 2) - vh / 2) / (vh / 2 + r.height / 2);
      band.style.setProperty('--p', Math.max(-1, Math.min(1, p)).toFixed(3));
    };
    window.addEventListener('scroll', () => { if (!wait) { wait = true; requestAnimationFrame(place); } }, { passive: true });
    window.addEventListener('resize', place);
    place();
  }
})();
