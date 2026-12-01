// Shorthand used by the content parts.
const h1 = (text, o = {}) => ({ t: 'h1', text, ...o });
const h2 = (text, key) => ({ t: 'h2', text, key });
const h3 = (text, key) => ({ t: 'h3', text, key });
const p = (text) => ({ t: 'p', text });
const ul = (...items) => ({ t: 'bullets', items });
const ol = (instance, ...items) => ({ t: 'bullets', numbered: true, instance, items });
const tbl = (key, caption, head, rows, widths) => ({ t: 'table', key, caption, head, rows, widths });
const fig = (key, path, caption, width, maxH) => ({ t: 'fig', key, path, caption, width, maxH });
const box = (text) => ({ t: 'box', text });
const code = (...lines) => ({ t: 'code', lines });
module.exports = { h1, h2, h3, p, ul, ol, tbl, fig, box, code };
