import rss from '@astrojs/rss';
import type { APIRoute } from 'astro';
import { getCollection } from 'astro:content';

export const GET: APIRoute = async (context) => {
  const posts = await getCollection('blog', ({ data }) => !data.draft);
  const docs = await getCollection('docs');
  const statuses = await getCollection('statuses');

  const items = [
    ...posts.map((post) => ({
      title: post.data.title,
      pubDate: post.data.pubDate,
      description: post.data.description,
      link: `/blog/${post.slug}`,
      categories: [
        ...(post.data.category ? [post.data.category] : []),
        ...post.data.tags,
      ],
    })),
    ...docs.map((doc) => ({
      title: `[Doc] ${doc.data.title}`,
      pubDate: doc.data.updatedDate ?? doc.data.pubDate,
      description: doc.data.description,
      link: `/docs/${doc.slug}`,
      categories: [doc.data.category, ...doc.data.tags],
    })),
    ...statuses.map((status) => {
      const cleanBody = status.body.trim().replace(/\s+/g, ' ');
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
    site: context.site ?? 'https://x0craft.dev',
    items,
    customData: '<language>en-us</language>',
  });
};
