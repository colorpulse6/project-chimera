import { readdirSync } from 'node:fs';
import { join } from 'node:path';

export function files(directory) {
  return readdirSync(directory, { withFileTypes: true }).flatMap((entry) => {
    const path = join(directory, entry.name);
    return entry.isDirectory() ? files(path) : [path];
  });
}

export function elements(node, name) {
  return [
    ...(node.tagName === name ? [node] : []),
    ...(node.childNodes ?? []).flatMap((child) => elements(child, name)),
  ];
}

export function attr(node, name) {
  return node.attrs.find((attribute) => attribute.name === name)?.value;
}

export function text(node) {
  return node.value ?? (node.childNodes ?? []).map(text).join('');
}
