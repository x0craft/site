import type { APIRoute } from 'astro';
import { getCollection } from 'astro:content';
import { projects } from '@data/projects';
import { formatDate } from '@lib/utils';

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

export const GET: APIRoute = async () => {
  const posts = await getCollection('blog', ({ data }) => !data.draft);
  const docs = await getCollection('docs');
  const statuses = await getCollection('statuses');

  const items = [
    ...posts.map((post) => ({
      id: `blog-${post.slug}`,
      type: 'blog' as const,
      title: post.data.title,
      description: stripMarkdown(post.data.description),
      url: `/blog/${post.slug}`,
      tags: post.data.tags,
      category: post.data.category ?? 'Blog',
      pubDate: formatDate(post.data.pubDate, 'short'),
      body: stripMarkdown(post.body).slice(0, 1200),
    })),
    ...docs.map((doc) => ({
      id: `docs-${doc.slug}`,
      type: 'docs' as const,
      title: doc.data.title,
      description: stripMarkdown(doc.data.description),
      url: `/docs/${doc.slug}`,
      tags: doc.data.tags,
      category: doc.data.category,
      pubDate: formatDate(doc.data.updatedDate ?? doc.data.pubDate, 'short'),
      body: stripMarkdown(doc.body).slice(0, 1200),
    })),
    ...statuses.map((status) => {
      const clean = stripMarkdown(status.body);
      return {
        id: `status-${status.data.shortId}`,
        type: 'status' as const,
        title: `Status /s/${status.data.shortId}`,
        description: clean.length > 200 ? `${clean.slice(0, 197)}...` : clean,
        url: `/s/${status.data.shortId}`,
        tags: status.data.tags,
        category: 'Status',
        pubDate: formatDate(status.data.pubDate, 'short'),
        body: clean,
      };
    }),
    ...projects.map((project) => ({
      id: `project-${project.slug}`,
      type: 'project' as const,
      title: `${project.name} — ${project.tagline}`,
      description: project.description,
      url: `/projects#${project.slug}`,
      tags: project.stack,
      category: project.category,
      body: `${project.metrics.join(' ')} ${project.architecture.join(' ')}`,
    })),
  ];

  return new Response(JSON.stringify(items), {
    status: 200,
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': 'public, max-age=3600',
    },
  });
};
