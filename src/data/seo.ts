import { getImage } from 'astro:assets';
import type { ImageMetadata } from 'astro';

export const siteName = 'Chimera';
export const gameDescription = 'Chimera is a role-playing game in a painted hill town, with a hero drawn in ink who does not always stay drawn.';
export const recordDescription = `${gameDescription} This is the record of where it stands. The record is kept in order.`;

export const courtyardCard = {
  path: 'og.jpg',
  width: 1200,
  height: 630,
  alt: 'Kai faces five townsfolk beside the well in the painted Havenwood courtyard.',
};

export async function shareCard(source?: ImageMetadata, alt?: string) {
  if (!source || !alt?.trim()) return courtyardCard;
  const image = await getImage({ src: source, width: Math.min(1200, source.width), format: 'jpeg' });
  return { path: image.src, alt, width: Number(image.attributes.width), height: Number(image.attributes.height) };
}
