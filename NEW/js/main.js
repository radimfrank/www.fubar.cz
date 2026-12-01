// Header: background after scrolling, mobile menu toggle (replaces the original Next.js component)
(function () {
  var header = document.querySelector('header');
  if (!header) return;
  var button = header.querySelector('button[aria-label="Toggle menu"]');
  var menu = button && header.querySelector('nav + div');
  var bars = button ? button.querySelectorAll('span') : [];
  var solid = ['bg-fubar-navy/95', 'backdrop-blur-md', 'border-b', 'border-fubar-cyan/10', 'shadow-lg'];
  var open = false;

  function update() {
    var on = open || window.scrollY > 40;
    solid.forEach(function (c) { header.classList.toggle(c, on); });
    header.classList.toggle('bg-transparent', !on);
  }

  window.addEventListener('scroll', update, { passive: true });

  if (button && menu) {
    button.setAttribute('aria-expanded', 'false');
    button.addEventListener('click', function () {
      open = !open;
      button.setAttribute('aria-expanded', String(open));
      menu.classList.toggle('max-h-0', !open);
      menu.classList.toggle('opacity-0', !open);
      menu.classList.toggle('max-h-96', open);
      menu.classList.toggle('opacity-100', open);
      bars[0].classList.toggle('rotate-45', open);
      bars[0].classList.toggle('translate-y-2', open);
      bars[1].classList.toggle('opacity-0', open);
      bars[2].classList.toggle('-rotate-45', open);
      bars[2].classList.toggle('-translate-y-2', open);
      update();
    });
  }

  update();
})();
