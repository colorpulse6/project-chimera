import { siteName } from './seo';

type BreadcrumbItem = {
  name: string;
  url: URL;
};

export function recordBreadcrumbs(home: URL, section: BreadcrumbItem, item: BreadcrumbItem) {
  return {
    '@type': 'BreadcrumbList',
    '@id': new URL('#breadcrumbs', item.url).href,
    itemListElement: [
      { '@type': 'ListItem', position: 1, name: siteName, item: home.href },
      { '@type': 'ListItem', position: 2, name: section.name, item: section.url.href },
      { '@type': 'ListItem', position: 3, name: item.name, item: item.url.href },
    ],
  };
}
