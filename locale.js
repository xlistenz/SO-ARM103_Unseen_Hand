// A shareable link wins on first load. Later choices follow the user between open guides.
(function () {
  'use strict';
  const names = Object.freeze({
    'zh-TW':'繁體中文', en:'English', hi:'हिन्दी', es:'Español', fr:'Français',
    ar:'العربية', bn:'বাংলা', ru:'Русский', pt:'Português', id:'Bahasa Indonesia', ja:'日本語'
  });
  const key = 'so103-language';
  const valid = x => Object.prototype.hasOwnProperty.call(names, x) ? x : null;
  const stored = () => { try { return valid(localStorage.getItem(key)); } catch { return null; } };
  function remember(value) {
    try { localStorage.setItem(key, value); } catch { /* URL still carries the selection */ }
  }
  const requested = valid(new URL(location.href).searchParams.get('lang'));
  const preferred = (navigator.languages || [navigator.language]).map(tag => {
    const base = tag.split('-')[0].toLowerCase();
    return base === 'zh' ? 'zh-TW' : valid(base);
  }).find(Boolean);
  const returning = performance.getEntriesByType('navigation')[0]?.type === 'back_forward';
  let lang = (returning && stored()) || requested || stored() || preferred || 'en';
  if (returning && requested && requested !== lang) {
    try { history.replaceState(history.state, '', link(location.href)); } catch {}
  } else if (requested) remember(lang);
  function direction() {
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === 'ar' ? 'rtl' : 'ltr';
  }
  direction();
  function link(href) {
    const u = new URL(href, location.href);
    u.searchParams.set('lang', lang);
    return u.href;
  }
  // Keep identifiers, dimensions and signal direction intact in RTL prose.
  function text(s) {
    if (lang !== 'ar' || typeof s !== 'string') return s;
    return s.replace(/[+−Ø]?[A-Za-z0-9]+(?:[.,:][0-9]+)*(?:\s*(?:[×→/–+−-]|·)\s*[+−Ø]?[A-Za-z0-9]+(?:[.,:][0-9]+)*|\s+mm\b|[°%])*/g, '\u2066$&\u2069');
  }
  function mount(select, callback) {
    select.replaceChildren(...Object.entries(names).map(([code, name]) => {
      const option = new Option(name, code);
      option.lang = code;
      option.dir = code === 'ar' ? 'rtl' : 'ltr';
      return option;
    }));
    select.value = lang;
    function choose(value) {
      if (!valid(value) || value === lang) { select.value = lang; return; }
      lang = value;
      direction();
      select.value = lang;
      const url = link(location.href);
      try { history.replaceState(history.state, '', url); }
      catch { location.replace(url); return; }
      callback(lang);
    }
    select.addEventListener('change', () => { remember(select.value); choose(select.value); });
    window.addEventListener('storage', e => { if (e.key === key) choose(stored()); });
    window.addEventListener('pageshow', e => {
      select.value = lang;
      if (e.persisted) choose(stored());
    });
  }
  window.UHLocale = Object.freeze({get lang() { return lang; }, names, mount, link, text});
})();
