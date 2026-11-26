export interface SkillCategory {
  category: string;
  items: string[];
}

export interface ExperienceSubsection {
  heading: string;
  bullets: string[];
}

export interface ExperienceEntry {
  organization: string;
  context: string;
  period: string;
  roles: string[];
  subsections?: ExperienceSubsection[];
  bullets?: string[];
  highlights?: string[];
}

export interface CredentialItem {
  label: string;
  detail: string;
}

export interface HighlightStat {
  value: string;
  label: string;
}

export interface CvData {
  handle: string;
  handleSub: string;
  title: string;
  summary: string;
  highlights: HighlightStat[];
  skills: SkillCategory[];
  experience: ExperienceEntry[];
  educationAndClearance: CredentialItem[];
}

export const cvData: CvData = {
  handle: 'x0craft',
  handleSub: '\\x0 / 0x00 — Null Craft',
  title: 'Principal / Staff Engineer — Cloud Infrastructure, Platform & Security',
  summary:
    '20+ years building software, running cloud infrastructure, and leading security programs. Joined an early-stage fintech SaaS (~5 employees) and owned Azure, DevOps, IT, and security as it scaled to 100–200 staff serving 100–200 enterprise clients, through an acquisition by a major global stock exchange and subsequent private-equity exit. Served as VP, Head of DevOps & Infrastructure, and CISO; ran multiple successful SOC 2 Type II audits.',
  highlights: [
    { value: '20+ yrs', label: 'Software, Cloud & Security' },
    { value: '~30%', label: 'Azure Run-Rate Reduction ($100K+ -> ~$70K/mo)' },
    { value: '0', label: 'Security Breaches Across 12-Year Tenure' },
    { value: 'SOC 2 Type II', label: 'Ran Multiple Successful Audits' },
  ],
  skills: [
    {
      category: 'Cloud & Infrastructure',
      items: [
        'Microsoft Azure (AKS, SQL, Key Vault, Private Link, Front Door)',
        'AWS (VPC, IAM, ECS/EKS, S3)',
        'Zero-Trust Networking & Enclaves',
        'Disaster Recovery & Business Continuity',
        'FinOps & Cloud Cost Attribution',
      ],
    },
    {
      category: 'DevOps & Platform',
      items: [
        'Terraform (Modular Stacks, State Surgery, DAG Orchestration)',
        'GitLab CI/CD & GitHub Actions',
        'Kubernetes & Docker',
        'PowerShell Workstation & Enclave Automation',
        'Observability, Alerting & Incident Response',
      ],
    },
    {
      category: 'Security & Identity',
      items: [
        'SOC 2 Type II Leadership & Audit Evidence',
        'CIS Benchmarks & Policy-as-Code (OPA)',
        'SAML 2.0 (IdP & SP-Initiated), OIDC, OAuth 2.0, JWT, Auth0',
        'Applied Cryptography (AES-256-GCM, AES-CBC + HMAC, HKDF)',
        'Enterprise Third-Party Risk & Security Reviews',
      ],
    },
    {
      category: 'Languages & Data',
      items: [
        'C# / .NET',
        'Go',
        'TypeScript / JavaScript',
        'Python',
        'SQL Server & T-SQL',
        'Bash / PowerShell',
      ],
    },
    {
      category: 'AI & Developer Experience',
      items: [
        'AI-Agent-Ready Infrastructure Repositories (AGENTS.md & Offline Gates)',
        'Deterministic Verification & Dry-Run Contracts',
        'Code-First Database Migration Frameworks',
        'Developer Onboarding Automation',
      ],
    },
  ],
  experience: [
    {
      organization: 'Multi-Asset Investment Analytics SaaS Platform',
      context:
        'Early-stage startup grown from ~5 to 100–200 staff & 100–200 institutional clients; acquired by a major global exchange operator and later private equity',
      period: 'Jun 2014 – May 2026',
      roles: [
        'VP, Head of DevOps & Infrastructure',
        'Chief Information Security Officer (CISO)',
        'Senior DevOps Engineer',
      ],
      highlights: ['SOC 2 Type II', 'CIS Enclave', '~30% FinOps Savings', 'Auth0 SAML/OIDC'],
      subsections: [
        {
          heading: 'Security, Leadership & Business Impact',
          bullets: [
            'Maintained zero security breaches across a 12-year tenure scaling from ~5 staff to 100–200 employees and 100–200 enterprise institutional clients.',
            'Ran multiple successful SOC 2 Type II audits end-to-end.',
            'Spearheaded an ~18-month technical security engagement to close a ~$3M/year enterprise prospect, hardening Azure production enclaves to strict CIS benchmarks.',
            'Directed an ~1-year strategic technology partnership implementing federated Auth0 SAML 2.0 SSO (IdP- and SP-initiated), OIDC, and hardened JWT verification.',
            'Managed two DevOps teams (5 and 4 engineers) across sister exchange-owned SaaS companies, standardizing CI/CD, security baselines, and on-call operations.',
          ],
        },
        {
          heading: 'Cloud, DevOps & Platform Engineering',
          bullets: [
            'Reduced monthly Azure infrastructure spend from $100K+/mo to ~$70K/mo (~30% savings) via SKU right-sizing, Elastic/Serverless SQL tuning, non-prod scheduling, and reserved capacity.',
            'Built Go CLI tooling to audit and safely purge 40+ TB of stale transient blob storage using manifest hashing and soft-delete safety nets, saving ~$3K–$5K/mo immediately.',
            'Refactored monolithic Terraform configurations into YAML-driven DAG-ordered stacks, cutting deployment times by up to 40% and automating deterministic DR failovers.',
            'Designed AI-agent-ready infrastructure repositories with AGENTS.md contracts, <15s offline static/OPA gates, and strict --dry-run CLI invariants.',
            'Automated Windows/macOS developer workstation provisioning via PowerShell, cutting new-hire setup time from 2–3 days to ~1 hour.',
            'Architected AWS GitLab CI/CD runner platforms and isolated multi-environment deployment pipelines.',
          ],
        },
        {
          heading: 'Software Engineering & Performance',
          bullets: [
            'Led weekend migration from legacy desktop/Access workflows and integrated Bloomberg market data APIs into scalable cloud services.',
            'Root-caused and resolved a multi-gigabyte memory leak in custom .NET RPC transport layers caused by unpooled HttpClient instantiation.',
            'Optimized calculation and report generation pipelines, accelerating institutional client report output by ~30%.',
            'Authored cross-runtime reference implementations for AES-256-GCM and AES-CBC + HMAC-SHA256 envelope encryption with HKDF domain separation.',
          ],
        },
      ],
    },
    {
      organization: 'Institutional Outsourced CIO & Endowment Management Firm',
      context: 'Institutional asset allocation and portfolio operations platform',
      period: 'Nov 2011 – May 2014',
      roles: ['Senior Developer'],
      highlights: ['C# / SQL Server', 'Migration Framework', 'Portfolio Systems'],
      bullets: [
        'Engineered core features on a custom multi-asset portfolio management platform in C#, JavaScript, and SQL Server.',
        'Built automated liquidity event notification pipelines tracking capital calls, distributions, and cash-flow thresholds.',
        'Designed a Rails-style code-first C# database migration framework with raw-SQL fallback, replacing fragile LLBLGen designer workflows and manual deployment scripts.',
      ],
    },
    {
      organization: 'Boutique Software & Search Engineering Consultancy',
      context: 'Federal Defense, Intelligence, Higher-Ed & E-Commerce Clients',
      period: '2007 – 2011',
      roles: ['Senior Software Developer'],
      highlights: ['Top Secret Clearance', '60s -> 1-2s Perf Win', 'Polyglot Delivery'],
      bullets: [
        'Consulted for federal FFRDCs, defense contractors, a major university library system, and high-volume merchandise ticketing platforms while holding a U.S. Top Secret clearance.',
        'Cut a data- and SVG-heavy defense application\'s page load from ~60 seconds to 1–2 seconds by eliminating repeated whole-DOM lookups and restructuring client rendering.',
        'Stabilized legacy .NET 1.1 enterprise components and delivered production systems across Java, Ruby, Python, PHP, and C#.',
      ],
    },
    {
      organization: 'Regional Web & Custom Software Development Agency',
      context: 'Client web applications, financial calculators, and e-commerce platforms',
      period: '2004 – 2007',
      roles: ['Developer'],
      highlights: ['Full-Stack Web', 'C# / PHP / JS', 'Legacy CMS Rescue'],
      bullets: [
        'Transitioned from visual design into full-stack software engineering, building custom websites, mortgage calculators, and e-commerce platforms in JavaScript, PHP, and C#.',
        'Resolved chronic reliability and data-corruption defects inside a proprietary VB.NET content management system.',
        'Delivered a critical enterprise subcontracting engagement whose revenue retired 100% of company debt.',
      ],
    },
  ],
  educationAndClearance: [
    {
      label: 'B.S., Communications (Media Graphics)',
      detail: 'Graduated 2002',
    },
    {
      label: 'Former U.S. Top Secret Clearance',
      detail: 'Inactive (held during federal defense & intelligence consulting engagements)',
    },
  ],
};
