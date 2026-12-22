import MarkdownIt from 'markdown-it'

// Raw HTML stays off, because the text comes from the AI. Images are off too,
// since an image address in an answer could send data to another site.
const md = new MarkdownIt({ html: false, linkify: true, breaks: true }).disable('image')

md.renderer.rules.link_open = (tokens, index, options, env, self) => {
  tokens[index].attrSet('target', '_blank')
  tokens[index].attrSet('rel', 'noopener noreferrer')
  return self.renderToken(tokens, index, options)
}

export const renderMarkdown = (text) => md.render(text)
