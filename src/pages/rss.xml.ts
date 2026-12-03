import rss from '@astrojs/rss';
import type { APIRoute } from 'astro';
import { getCollection } from 'astro:content';

function stripMarkdown(input: string): string {
  return input
    .replace(/^---[\s\S]*?---\s*/, '')
    .replace(/```[^\n]*\n?([\s\S]*?)```/g, '$1')
    .replace(/~~~[^\n]*\n?([\s\S]*?)~~~/g, '$1')
    .replace(/!\[([^\]]*)\]\([^)]*\)/g, '$1')
    .replace(/\[([^\]]+)\]\([^)]+\)/g, '$1')
    .replace(/\[([^\]]+)\]\[[^\]]*\]/g, '$1')
    .replace(/(^|\n)\s{0,3}#{1,6}\s+([^\n]*?)(?:\s+#+\s*)?(?=\n|$)/g, '$1$2')
    .replace(/(^|\n)\s{0,3}>\s?/g, '$1')
    .replace(/(^|\n)\s*[-*+]\s+/g, '$1')
    .replace(/\*\*(\S(?:[\s\S]*?\S)?)\*\*/g, '$1')
    .replace(/(^|[^\w])__([^_]+)__(?=[^\w]|$)/g, '$1$2')
    .replace(
      /(^|[\s([{"'—-])\*([^\s*](?:[^*]*?[^\s*])?)\*(?=[\s.,!?;:)\]}"'—-]|$)/g,
      '$1$2'
    )
    .replace(
      /(^|[\s([{"'—-])_([^\s_](?:[^_]*?[^\s_])?)_(?=[\s.,!?;:)\]}"'—-]|$)/g,
      '$1$2'
    )
    .replace(/~~([^~]+)~~/g, '$1')
    .replace(/`+/g, '')
    .replace(/\s+/g, ' ')
    .trim();
}

export const GET: APIRoute = async (context) => {
  const posts = await getCollection('blog', ({ data }) => !data.draft);
  const docs = await getCollection('docs');
  const statuses = await getCollection('statuses');

  const items = [
    ...posts.map((post) => ({
      title: post.data.title,
      pubDate: post.data.pubDate,
      description: stripMarkdown(post.data.description),
      link: `/blog/${post.slug}`,
      categories: [
        ...(post.data.category ? [post.data.category] : []),
        ...post.data.tags,
      ],
    })),
    ...docs.map((doc) => ({
      title: `[Doc] ${doc.data.title}`,
      pubDate: doc.data.updatedDate ?? doc.data.pubDate,
      description: stripMarkdown(doc.data.description),
      link: `/docs/${doc.slug}`,
      categories: [doc.data.category, ...doc.data.tags],
    })),
    ...statuses.map((status) => {
      const cleanBody = stripMarkdown(status.body);
      const shortTitle =
        cleanBody.length > 72 ? `${cleanBody.slice(0, 69)}...` : cleanBody;
      return {
        title: `[Status /s/${status.data.shortId}] ${shortTitle}`,
        pubDate: status.data.pubDate,
        description: cleanBody,
        link: `/s/${status.data.shortId}`,
        categories: status.data.tags,
      };
    }),
  ].sort((a, b) => b.pubDate.valueOf() - a.pubDate.valueOf());

  return rss({
    title: 'x0craft // 0x00 Null Craft',
    description:
      'Principal / Staff Engineering notes on Cloud Infrastructure, Security Architecture, Platform Engineering, FinOps, and Reference Docs.',
    site: context.site ?? 'https://x0craft.com',
    items,
    customData: '<language>en-us</language>',
  });
};
