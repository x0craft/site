import type { CollectionEntry } from 'astro:content';
import { slugifyCategory } from '@lib/utils';

export interface DocCategoryMeta {
  name: string;
  slug: string;
  description: string;
  badgeClass: string;
  iconBgClass: string;
  iconTextClass: string;
  iconPath: string;
}

const CATEGORY_METADATA: Record<string, Omit<DocCategoryMeta, 'name' | 'slug'>> = {
  Cryptography: {
    description:
      'Authenticated encryption envelopes (AES-256-GCM, CBC+HMAC), HKDF domain separation, key rotation, and misuse-resistant cryptographic primitives.',
    badgeClass: 'border-border bg-secondary text-accent-purple',
    iconBgClass: 'border-border bg-secondary',
    iconTextClass: 'text-accent-purple',
    iconPath: 'M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z',
  },
  'Cloud & FinOps': {
    description:
      'Multi-cloud cost attribution, SQL and compute right-sizing, bounded multi-terabyte storage purges, and disaster-recovery verification runbooks.',
    badgeClass: 'border-border bg-secondary text-accent-orange',
    iconBgClass: 'border-border bg-secondary',
    iconTextClass: 'text-accent-orange',
    iconPath: 'M3 3v18h18M7 16l4-4 4 4 6-6',
  },
  'Terraform & IaC': {
    description:
      'Modular Terraform stack boundaries, YAML topological wave orchestration, state isolation, and deterministic DR teardown sequences.',
    badgeClass: 'border-border bg-secondary text-accent-pink',
    iconBgClass: 'border-border bg-secondary',
    iconTextClass: 'text-accent-pink',
    iconPath: 'M12 2 2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5',
  },
  'Agent Ergonomics': {
    description:
      'AGENTS.md repository contracts, fast offline verification gates, and --dry-run guardrails for autonomous coding agents and platform engineers.',
    badgeClass: 'border-border bg-secondary text-accent-emerald',
    iconBgClass: 'border-border bg-secondary',
    iconTextClass: 'text-accent-emerald',
    iconPath: 'M4 17l6-6-6-6M12 19h8',
  },
  'Identity & Auth': {
    description:
      'CIS-hardened Azure enclaves, SAML 2.0 and OIDC federation, reverse-proxy forward-auth verification, and continuous SOC 2 Type II evidence.',
    badgeClass: 'border-border bg-secondary text-accent-purple',
    iconBgClass: 'border-border bg-secondary',
    iconTextClass: 'text-accent-purple',
    iconPath:
      'M15 7a2 2 0 0 1 2 2m4 0a6 6 0 0 1-7.743 5.743L11 17H9v2H7v2H4a1 1 0 0 1-1-1v-2.586a1 1 0 0 1 .293-.707l5.964-5.964A6 6 0 1 1 21 9z',
  },
};

export const PREFERRED_CATEGORY_ORDER = [
  'Cryptography',
  'Cloud & FinOps',
  'Terraform & IaC',
  'Agent Ergonomics',
  'Identity & Auth',
];

export function getCategoryMeta(category: string): DocCategoryMeta {
  const name = category || 'General';
  const preset = CATEGORY_METADATA[name];
  if (preset) {
    return {
      name,
      slug: slugifyCategory(name),
      ...preset,
    };
  }
  return {
    name,
    slug: slugifyCategory(name),
    description: `Reference baselines, checklists, and architectural specifications for ${name}.`,
    badgeClass: 'border-border bg-secondary text-accent-pink',
    iconBgClass: 'border-border bg-secondary',
    iconTextClass: 'text-accent-pink',
    iconPath: 'M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z',
  };
}

export interface DocCategoryGroup {
  name: string;
  slug: string;
  meta: DocCategoryMeta;
  docs: CollectionEntry<'docs'>[];
}

export function groupDocsByCategory(docs: CollectionEntry<'docs'>[]): DocCategoryGroup[] {
  const grouped = new Map<string, CollectionEntry<'docs'>[]>();

  for (const doc of docs) {
    const cat = doc.data.category || 'General';
    const list = grouped.get(cat) ?? [];
    list.push(doc);
    grouped.set(cat, list);
  }

  for (const list of grouped.values()) {
    list.sort(
      (a, b) => a.data.order - b.data.order || b.data.pubDate.valueOf() - a.data.pubDate.valueOf()
    );
  }

  const orderedNames = Array.from(grouped.keys()).sort((a, b) => {
    const ia = PREFERRED_CATEGORY_ORDER.indexOf(a);
    const ib = PREFERRED_CATEGORY_ORDER.indexOf(b);
    if (ia !== -1 && ib !== -1) return ia - ib;
    if (ia !== -1) return -1;
    if (ib !== -1) return 1;
    return a.localeCompare(b);
  });

  return orderedNames.map((name) => {
    const meta = getCategoryMeta(name);
    return {
      name,
      slug: meta.slug,
      meta,
      docs: grouped.get(name) ?? [],
    };
  });
}
