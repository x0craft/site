import { defineCollection, z } from 'astro:content';

const blog = defineCollection({
  type: 'content',
  schema: z.object({
    title: z.string(),
    description: z.string(),
    pubDate: z.coerce.date(),
    updatedDate: z.coerce.date().optional(),
    heroImage: z.string().optional(),
    HeroCaption: z.string().optional(),
    tags: z.array(z.string()).default([]),
    category: z.string().optional(),
    draft: z.boolean().default(false),
    featured: z.boolean().default(false),
    referencedDocs: z.array(z.string()).optional(),
    referencedStatuses: z.array(z.string()).optional(),
  }),
});

const docs = defineCollection({
  type: 'content',
  schema: z.object({
    title: z.string(),
    description: z.string(),
    category: z.string(),
    order: z.number().default(0),
    pubDate: z.coerce.date(),
    updatedDate: z.coerce.date().optional(),
    tags: z.array(z.string()).default([]),
    heroImage: z.string().optional(),
  }),
});

const statuses = defineCollection({
  type: 'content',
  schema: z.object({
    shortId: z
      .string()
      .regex(/^[a-z0-9]{6,8}$/, 'shortId must be a 6-8 character lowercase alphanumeric slug'),
    pubDate: z.coerce.date(),
    tags: z.array(z.string()).default([]),
    pinned: z.boolean().default(false),
    image: z.string().optional(),
    imageAlt: z.string().optional(),
    images: z
      .array(
        z.object({
          src: z.string(),
          alt: z.string().optional(),
        })
      )
      .optional(),
    relatedDoc: z.string().optional(),
    relatedPost: z.string().optional(),
    linkUrl: z.string().url().optional(),
    linkTitle: z.string().optional(),
    linkDomain: z.string().optional(),
  }),
});

export const collections = {
  blog,
  docs,
  statuses,
};
