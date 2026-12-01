/* Shared icon set and the ResQFlood logo. Loaded at the end of <body> in every poster. */
(function () {
  /* render.sh final mode: ?band=KofN shows only strip K of N so the poster can be drawn in pieces. */
  var band = /band=(\d+)of(\d+)/.exec(location.search);
  if (band) {
    document.documentElement.style.overflow = 'hidden';
    document.querySelector('.poster').style.marginTop = (-band[1] * 3312 / band[2]) + 'px';
  }
  var icons = {
    sat: '<path d="M12 8l4 4-4 4-4-4z"/><path d="M6.5 3.5l3 3-3 3-3-3z"/><path d="M17.5 14.5l3 3-3 3-3-3z"/><path d="M8.3 8.3l1.7 1.7M14 14l1.7 1.7"/><path d="M4 15a5 5 0 0 0 5 5M4 18.5A1.5 1.5 0 0 0 5.5 20"/>',
    filter: '<path d="M4 7h9M17 7h3M4 17h3M11 17h9"/><circle cx="15" cy="7" r="2"/><circle cx="9" cy="17" r="2"/>',
    net: '<path d="M5 5v7a7 7 0 0 0 14 0V5"/><circle cx="5" cy="4" r="1.6"/><circle cx="19" cy="4" r="1.6"/><circle cx="12" cy="19" r="1.6"/><path d="M9 9h6M9 13h6"/>',
    drop: '<path d="M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.500 6-11 6-11z"/>',
    road: '<path d="M8 3L5 21M16 3l3 18M12 4v3M12 10.500v3M12 17v3"/>',
    boat: '<path d="M3 15h18l-2.500 5h-13z"/><path d="M12 15V4l6 8h-6"/>',
    chat: '<path d="M4 5h16v11H10l-5 4v-4H4z"/><path d="M8 9h8M8 12.500h5"/>',
    map: '<path d="M3 6l6-2 6 2 6-2v14l-6 2-6-2-6 2z"/><path d="M9 4v14M15 6v14"/>',
    check: '<path d="M5 12.500l4.500 4.500L19 7.500"/>',
    data: '<ellipse cx="12" cy="6" rx="7" ry="3"/><path d="M5 6v12c0 1.700 3.100 3 7 3s7-1.300 7-3V6"/><path d="M5 12c0 1.700 3.100 3 7 3s7-1.300 7-3"/>',
    cloud: '<path d="M7 18a4 4 0 0 1-.500-8A5.500 5.500 0 0 1 17 8.500a4.750 4.750 0 0 1 .500 9.500z"/>',
    users: '<circle cx="9" cy="8" r="3"/><path d="M3 20c0-3.300 2.700-6 6-6s6 2.700 6 6"/><circle cx="17.500" cy="9" r="2.400"/><path d="M17 14.200c2.500.300 4 2.600 4 5.800"/>',
    pin: '<path d="M12 21s7-6.200 7-11.500A7 7 0 0 0 5 9.500C5 14.800 12 21 12 21z"/><circle cx="12" cy="9.500" r="2.500"/>',
    flag: '<path d="M5 21V4M5 5h12l-2.500 4L17 13H5"/>',
    code: '<path d="M8 7l-5 5 5 5M16 7l5 5-5 5M13.500 5l-3 14"/>'
  };
  var sprite = '<svg xmlns="http://www.w3.org/2000/svg" style="position:absolute;width:0;height:0">';
  Object.keys(icons).forEach(function (k) {
    sprite += '<symbol id="i-' + k + '" viewBox="0 0 24 24">' + icons[k] + '</symbol>';
  });
  sprite += '</svg>';
  document.body.insertAdjacentHTML('afterbegin', sprite);

  /* Logo: radar arcs over flood waves. Colours come from CSS variables --lg-bg, --lg-a, --lg-w, --lg-d. */
  var logo = '<svg viewBox="0 0 120 120" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="ResQFlood logo">' +
    '<defs><clipPath id="lgc"><circle cx="60" cy="60" r="56"/></clipPath></defs>' +
    '<circle cx="60" cy="60" r="56" fill="var(--lg-bg,#0b1f33)"/>' +
    '<g clip-path="url(#lgc)" fill="none" stroke-linecap="round" stroke-width="7">' +
    '<path d="M18 64a42 42 0 0 1 84 0" stroke="var(--lg-a,#ffb020)" opacity=".45"/>' +
    '<path d="M32 64a28 28 0 0 1 56 0" stroke="var(--lg-a,#ffb020)" opacity=".75"/>' +
    '<path d="M46 64a14 14 0 0 1 28 0" stroke="var(--lg-a,#ffb020)"/>' +
    '<path d="M2 84q9.700-9 19.400 0t19.400 0t19.400 0t19.400 0t19.400 0t19.400 0" stroke="var(--lg-w,#38c6f4)"/>' +
    '<path d="M-8 102q9.700-9 19.400 0t19.400 0t19.400 0t19.400 0t19.400 0t19.400 0t19.400 0" stroke="var(--lg-w,#38c6f4)" opacity=".6"/>' +
    '</g><circle cx="60" cy="64" r="6.500" fill="var(--lg-d,#ffffff)"/>' +
    '<circle cx="60" cy="60" r="56" fill="none" stroke="var(--lg-ring,transparent)" stroke-width="4"/></svg>';
  /* Colour filters for the white alpha layers; colours come from --flood, --perm, --land. */
  document.body.insertAdjacentHTML('afterbegin', '<svg xmlns="http://www.w3.org/2000/svg" style="position:absolute;width:0;height:0">' +
    ['flood', 'perm', 'land'].map(function (k) {
      return '<filter id="tint-' + k + '" color-interpolation-filters="sRGB"><feFlood style="flood-color:var(--' + k + ',#2f8fff)"/><feComposite in2="SourceAlpha" operator="in"/></filter>';
    }).join('') + '</svg>');
  /* <div data-map="route|district" data-layers="sar flood perm land vec"> builds the layered map. */
  document.querySelectorAll('[data-map]').forEach(function (e) {
    var kind = e.getAttribute('data-map'), p = kind === 'route' ? 'r' : 'd';
    var L = (e.getAttribute('data-layers') || 'sar flood perm vec').split(' '), h = '';
    if (L.indexOf('sar') >= 0) h += '<img class="m-sar" src="assets/' + p + '_sar.jpg" alt="">';
    if (L.indexOf('land') >= 0) h += '<img class="m-ld" src="assets/d_land.png" alt="">';
    if (L.indexOf('flood') >= 0) h += '<img class="m-fl" src="assets/' + p + '_flood.png" alt="">';
    if (L.indexOf('perm') >= 0) h += '<img class="m-pm" src="assets/' + p + '_perm.png" alt="">';
    if (L.indexOf('vec') >= 0 && window.RQ_MAP) h += window.RQ_MAP[kind];
    e.insertAdjacentHTML('afterbegin', h);
  });
  document.querySelectorAll('[data-logo]').forEach(function (e) { e.innerHTML = logo; });
  document.querySelectorAll('i[data-i]').forEach(function (e) {
    e.outerHTML = '<svg class="ic ' + e.className + '"><use href="#i-' + e.getAttribute('data-i') + '"/></svg>';
  });
})();
