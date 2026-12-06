type MetaTag = { content: string; name: string } | { content: string; property: string };

type SocialMeta = {
  title: string;
  description: string;
  type: 'article' | 'website';
  canonical: string;
  image: string;
  imageAlt: string;
  imageWidth: number;
  imageHeight: number;
  siteName: string;
};

export const copyrightNoticeMeta = {
  title: 'Copyright and licensing | Chimera',
  description: 'Copyright, reuse permissions, existing licences and third-party rights for Chimera.',
} as const;

export function socialMeta(meta: SocialMeta): MetaTag[] {
  return [
    { property: 'og:title', content: meta.title },
    { property: 'og:description', content: meta.description },
    { property: 'og:type', content: meta.type },
    { property: 'og:site_name', content: meta.siteName },
    { property: 'og:url', content: meta.canonical },
    { property: 'og:image', content: meta.image },
    { property: 'og:image:type', content: 'image/jpeg' },
    { property: 'og:image:alt', content: meta.imageAlt },
    { property: 'og:image:width', content: String(meta.imageWidth) },
    { property: 'og:image:height', content: String(meta.imageHeight) },
    { name: 'twitter:card', content: 'summary_large_image' },
    { name: 'twitter:title', content: meta.title },
    { name: 'twitter:description', content: meta.description },
    { name: 'twitter:image', content: meta.image },
    { name: 'twitter:image:alt', content: meta.imageAlt },
  ];
}
