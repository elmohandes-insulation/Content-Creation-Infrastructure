(function () {
  var toggle = document.getElementById('navToggle');
  var nav = document.getElementById('nav');

  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      var open = nav.classList.toggle('is-open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      toggle.setAttribute('aria-label', open ? 'إغلاق القائمة' : 'فتح القائمة');
    });
    nav.addEventListener('click', function (e) {
      if (e.target.tagName === 'A') {
        nav.classList.remove('is-open');
        toggle.setAttribute('aria-expanded', 'false');
      }
    });
  }

  var year = document.getElementById('year');
  if (year) year.textContent = new Date().getFullYear();

  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var staticMode = /(\?|&)static=1/.test(window.location.search);
  if (/(\?|&)nobar=1/.test(window.location.search)) {
    document.documentElement.classList.add('nobar');
  }
  if (reduce || staticMode || !('IntersectionObserver' in window)) return;

  var items = document.querySelectorAll('.card, .why-item, .shot, .section-head');
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (entry.isIntersecting) {
        entry.target.classList.add('in');
        io.unobserve(entry.target);
      }
    });
  }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });

  items.forEach(function (el, i) {
    el.classList.add('reveal');
    el.style.transitionDelay = (Math.min(i, 6) * 55) + 'ms';
    io.observe(el);
  });

  /* safety net: nothing stays hidden if the observer never fires */
  window.setTimeout(function () {
    items.forEach(function (el) { el.classList.add('in'); });
  }, 1800);
})();
