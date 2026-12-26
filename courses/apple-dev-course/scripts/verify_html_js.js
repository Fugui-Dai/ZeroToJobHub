const fs = require('fs');
const vm = require('vm');
const path = require('path');

const htmlPath = path.join('C:\\Users\\11154\\.gemini\\antigravity\\scratch\\apple-dev-course', 'apple_dev_course.html');
const html = fs.readFileSync(htmlPath, 'utf8');

// Extract JSON data & main script
const dataMatch = html.match(/<script id="course-data" type="application\/json">([\s\S]*?)<\/script>/);
if (!dataMatch) throw new Error('Missing course-data script');
const rawMd = JSON.parse(dataMatch[1].replace(/<\\\//g, '</'));

const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)];
if (scripts.length !== 1) throw new Error('Expected 1 inline script, found ' + scripts.length);
const js = scripts[0][1];

// 1. Check JS parses cleanly
new vm.Script(js, { filename: 'apple_dev_course.inline.js' });
console.log('JS syntax check: OK');

// 2. Stub minimal DOM and actually run parseCourse + renderMd on EVERY lesson!
const stubEl = () => ({
  textContent: '',
  innerHTML: '',
  style: { setProperty() {} },
  value: '',
  classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } },
  addEventListener() {},
  getAttribute() { return ''; },
  setAttribute() {},
  querySelector() { return null; },
  querySelectorAll() { return []; },
  focus() {},
  blur() {},
  click() {}
});
const elements = {};
const ctx = {
  console,
  Math,
  Date,
  Object,
  Array,
  String,
  Number,
  Boolean,
  RegExp,
  JSON,
  setTimeout: () => 0,
  clearTimeout: () => {},
  window: { innerWidth: 1200, scrollTo() {}, print() {} },
  localStorage: { getItem: () => null, setItem() {} },
  document: {
    documentElement: stubEl(),
    body: stubEl(),
    getElementById(id) {
      if (id === 'course-data') return { textContent: dataMatch[1] };
      if (!elements[id]) elements[id] = stubEl();
      return elements[id];
    },
    querySelectorAll() { return []; },
    createElement() { return stubEl(); },
    addEventListener() {},
    execCommand() {}
  },
  navigator: {},
  Blob: function () {},
  URL: { createObjectURL: () => '', revokeObjectURL() {} },
  FileReader: function () {},
  alert() {},
  confirm: () => false
};

vm.createContext(ctx);
vm.runInContext(js, ctx);

// Switch into "all" view so renderMd runs over EVERY SINGLE lesson, milestone, and glossary!
const allBtn = elements['tab-all'];
// Capture click listeners by wrapping briefly:
// Even simpler: evaluate exposed functions by appending a tiny hook in a second test run.
const hookedJs = js.replace(/\/\/ Init!\r?\n\s*renderHome\(\);/, 'globalThis.__TEST__ = { COURSE, renderMd, highlightCode, renderHome, renderAll, renderGlossary }; renderHome(); renderAll(); renderGlossary();');
const ctx2 = Object.assign({}, ctx, {
  document: {
    documentElement: stubEl(),
    body: stubEl(),
    getElementById(id) {
      if (id === 'course-data') return { textContent: dataMatch[1] };
      if (!elements[id]) elements[id] = stubEl();
      return elements[id];
    },
    querySelectorAll() { return []; },
    createElement() { return stubEl(); },
    addEventListener() {},
    execCommand() {}
  }
});
vm.createContext(ctx2);
vm.runInContext(hookedJs, ctx2);

const { COURSE, renderMd } = ctx2.__TEST__;
console.log('Parsed stages:', COURSE.stages.length);
console.log('Parsed lessons:', COURSE.lessons.length);
console.log('Milestones:', COURSE.stages.filter(s => s.milestone).map(s => '阶段 ' + s.num));
console.log('Appendices:', COURSE.appendices.map(a => a.code + ': ' + a.title));

// Check EVERY rendered lesson for leaked control placeholders or broken tags!
let leaked = 0;
let codeBlocksTotal = 0;
let answerBoxesTotal = 0;
for (const l of COURSE.lessons) {
  const rendered = renderMd(l.raw);
  if (/[\u0000\u0001]/.test(rendered)) {
    console.error(`LEAKED PLACEHOLDER in lesson ${l.num}!`);
    leaked++;
  }
  codeBlocksTotal += (rendered.match(/class="code-wrap"/g) || []).length;
  answerBoxesTotal += (rendered.match(/class="answer-box"/g) || []).length;
}
// Check milestone + intro + ALL appendices too
for (const s of COURSE.stages) {
  if (s.milestone && /[\u0000\u0001]/.test(renderMd(s.milestone))) { console.error('LEAKED in milestone', s.num); leaked++; }
}
if (/[\u0000\u0001]/.test(renderMd(COURSE.intro))) { console.error('LEAKED in intro'); leaked++; }
for (const ap of COURSE.appendices) {
  const apHtml = renderMd(ap.raw);
  if (/[\u0000\u0001]/.test(apHtml)) { console.error('LEAKED in appendix', ap.code); leaked++; }
  codeBlocksTotal += (apHtml.match(/class="code-wrap"/g) || []).length;
}

// Verify Appendix B checklist rendering works cleanly
const apB = COURSE.appendices.find(a => a.code === 'B');
ctx2.__TEST__.renderGlossary('B');
const renderedApB = elements['content'].innerHTML;
const apBCheckboxes = (renderedApB.match(/data-ap-check="/g) || []).length;
const apBSpanOpen = (renderedApB.match(/<label[^>]*><input type="checkbox" data-ap-check="[^>]*><span>/g) || []).length;
const apBSpanClose = (renderedApB.match(/<\/span><\/label><\/li>/g) || []).length;
console.log('Appendix B interactive checkboxes:', apBCheckboxes, 'open/close match:', apBSpanOpen === apBSpanClose);
if (apBCheckboxes === 0 || apBSpanOpen !== apBSpanClose) throw new Error('Appendix B checkbox HTML mismatch');

// Verify Appendix D & E render cleanly
ctx2.__TEST__.renderGlossary('D');
console.log('Appendix D rendered bytes:', elements['content'].innerHTML.length);
ctx2.__TEST__.renderGlossary('E');
console.log('Appendix E rendered code blocks:', (elements['content'].innerHTML.match(/class="code-wrap"/g) || []).length);

// Spot check a Swift snippet containing @State, strings, comments, numbers, and keywords
const sample = ctx2.__TEST__.highlightCode('@State var cups = 0 // 记忆盒\nlet msg = "已喝 \\(cups) 杯"\nlet url = "https://example.com"', 'swift');
console.log('Sample highlighted Swift:', sample);
if (/[\u0000\u0001]/.test(sample)) throw new Error('Leaked placeholder in sample!');
if (sample.includes('<span class="tok-num">0</span>\u0000')) throw new Error('Placeholder corruption!');

console.log('Leaked placeholder count:', leaked);
console.log('Total code blocks rendered (lessons + appendices):', codeBlocksTotal);
console.log('Total answer boxes rendered:', answerBoxesTotal);
console.log('Final HTML size (bytes):', Buffer.byteLength(html, 'utf8'));

if (COURSE.stages.length !== 8) throw new Error('Stage count mismatch');
if (COURSE.lessons.length !== 66) throw new Error('Lesson count mismatch');
if (COURSE.appendices.length !== 6) throw new Error('Appendix count mismatch');
if (answerBoxesTotal !== 66) throw new Error('Expected 66 answer boxes, got ' + answerBoxesTotal);
if (leaked !== 0) throw new Error('Found leaked placeholders');
console.log('NODE RUNTIME E2E VERIFICATION PASSED!');
