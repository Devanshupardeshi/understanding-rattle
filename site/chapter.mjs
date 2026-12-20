import { marked } from 'marked';

const slugify = s => s.toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
const plain = s => s.replace(/\[([^\]]+)\]\([^)]+\)/g,'$1').replace(/[#`*|]/g,'').replace(/\s+/g,' ').trim();

export function renderChapter(markdown) {
  const tokens = marked.lexer(markdown);
  const sections = [], anchors = new Map();
  for (const token of tokens) {
    if (token.type === 'heading' && token.depth === 2) {
      const section = plain(token.text), anchor = slugify(section);
      anchors.set(token,anchor);
      sections.push({section,anchor,text:''});
    } else if (sections.length) {
      sections.at(-1).text += token.raw;
    }
  }
  for (const section of sections) section.text = plain(section.text);

  // Only the heading tokens that started sections get outline IDs.
  const renderer = new marked.Renderer();
  const heading = renderer.heading.bind(renderer);
  renderer.heading = token => {
    if (!anchors.has(token)) return heading(token);
    return '<h2 id="'+anchors.get(token)+'">'+renderer.parser.parseInline(token.tokens)+'</h2>\n';
  };
  return {article:marked.parser(tokens,{renderer}),sections};
}
