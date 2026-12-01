// Content of the final FYP-1 report, assembled from report/parts/*.js.
const { cover, front } = require('./parts/front');
const refs = require('./parts/refs');
module.exports = {
  cover,
  front,
  refs,
  body: [
    ...require('./parts/ch1_3'),
    ...require('./parts/ch4_6'),
    ...require('./parts/ch7_8'),
    ...require('./parts/ch9_11'),
    ...require('./parts/appx'),
  ],
};
