{
  const all = (q, el = document) => [...el.querySelectorAll(q)];
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const top = document.querySelector('.top');
  const show = document.querySelector('.show');
  const h1 = document.querySelector('h1');
  const ask = show.querySelector('.ask');
  const again = show.querySelector('.again');

  // Split a heading into words, and words into letters. Screen readers get the plain text.
  const split = (el, cls, letters) => {
    const text = el.textContent.trim();
    let i = 0;
    el.setAttribute('aria-label', text);
    el.textContent = '';
    text.split(' ').forEach((word, n) => {
      if (n) el.append(' ');
      const w = document.createElement('span');
      w.className = cls;
      w.setAttribute('aria-hidden', 'true');
      for (const part of letters ? [...word] : [word]) {
        const s = document.createElement('i');
        s.textContent = part;
        s.style.setProperty('--i', i++);
        w.append(s);
      }
      el.append(w);
    });
    return i;
  };

  if (still) {
    h1.classList.add('cut');
  } else {
    const n = split(h1, 'w', true);
    h1.classList.add('cut');
    const rest = ms => setTimeout(() => { h1.classList.remove('wave'); h1.classList.add('still'); }, ms);
    rest(n * 26 + 750);
    h1.addEventListener('pointerover', e => {
      if (e.target.tagName !== 'I') return;
      e.target.classList.add('up');
      setTimeout(() => e.target.classList.remove('up'), 180);
    });
    ask.addEventListener('click', () => { h1.classList.remove('still'); h1.classList.add('wave'); rest(n * 22 + 650); });

    // Reveal each block the first time it comes into view.
    const seen = new IntersectionObserver(list => {
      for (const x of list) if (x.isIntersecting) { x.target.classList.add('in'); seen.unobserve(x.target); }
    }, { rootMargin: '0px 0px -8% 0px' });
    for (const h of all('main h2')) { split(h, 'm', false); seen.observe(h); }
    for (const g of all('.steps, .two ul, .safe dl, .hand ol, .faq .list')) {
      [...g.children].forEach((c, d) => { c.classList.add('rv'); c.style.setProperty('--d', d); seen.observe(c); });
    }
    for (const c of all('video, .warn')) { c.classList.add('rv'); seen.observe(c); }
  }

  // The demo: the ad and the red leave, the answer and the calm arrive.
  ask.addEventListener('click', () => {
    const a = ask.getBoundingClientRect(), b = top.getBoundingClientRect();
    top.style.setProperty('--x', a.left + a.width / 2 - b.left + 'px');
    top.style.setProperty('--y', a.top + a.height / 2 - b.top + 'px');
    show.classList.add('done');
    top.classList.add('quiet');
    again.focus({ preventScroll: true });
  });
  again.addEventListener('click', () => {
    show.classList.remove('done');
    top.classList.remove('quiet');
    ask.focus({ preventScroll: true });
  });

  // On a phone the program can't run, so offer to send the link to a computer.
  for (const b of all('.topc')) {
    b.addEventListener('click', async () => {
      const url = document.querySelector('link[rel=canonical]').href;
      const say = t => { b.querySelector('span').textContent = t; };
      try {
        if (!navigator.share) throw 0;
        await navigator.share({ title: 'PhoneQuiet', url });
      } catch (e) {
        if (e && e.name === 'AbortError') return;
        try { await navigator.clipboard.writeText(url); say(b.dataset.ok); }
        catch { say(url.replace('https://', '')); }
      }
    });
  }
}
