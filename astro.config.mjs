// @ts-check
import { defineConfig } from 'astro/config';
import { visit } from 'unist-util-visit';

// The site lives at projectchimera.dev (GitHub Pages, custom domain). To host it
// under a path again, set SITE_BASE (e.g. "/project-chimera") and SITE_URL.
const base = process.env.SITE_BASE ?? '/';
const site = process.env.SITE_URL ?? 'https://projectchimera.dev';
const prefix = base.replace(/^\/+|\/+$/g, '');

// Authors link to record pages from the site root, including in older Markdown.
function mountedRecordLinks() {
  /** @param {import('hast').Root} tree */
  return (tree) => {
    visit(tree, 'element', (node) => {
      const href = node.properties.href;
      if (node.tagName === 'a' && typeof href === 'string' && href.startsWith('/') && !href.startsWith('//')) {
        node.properties.href = `/${prefix}${href}`;
      }
    });
  };
}

export default defineConfig({
  site,
  base,
  trailingSlash: 'always',
  build: { format: 'directory' },
  image: { responsiveStyles: true },
  markdown: { rehypePlugins: prefix ? [mountedRecordLinks] : [] },
});
