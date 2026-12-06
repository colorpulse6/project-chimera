import { getCollection } from 'astro:content';

export async function latestUpdates() {
  const updates = await getCollection('updates');
  // Entries sometimes share a publication date. Keep feed and navigation order stable on a clean build.
  return updates.sort((a, b) => b.data.date.valueOf() - a.data.date.valueOf() || a.id.localeCompare(b.id, 'en'));
}
