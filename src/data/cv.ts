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
  handleSub: '\\x0 / 0x00, Null Craft',
  title: 'Principal / Staff Engineer: Cloud Infrastructure, Platform, and Security',
  summary:
    '20+ years building software, running cloud infrastructure, and leading security programs across early-stage startups, consulting, and enterprise SaaS. Served as Staff/Principal Engineer, Head of Infrastructure & DevOps, and CISO; ran multiple successful SOC 2 Type II audits.',
  highlights: [
    { value: '20+ yrs', label: 'Software, cloud, and security' },
    { value: '~30%', label: 'Cloud infrastructure spend reduced' },
    { value: '0', label: 'Production security breaches as CISO' },
    { value: 'SOC 2 Type II', label: 'Ran multiple successful audits' },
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
        'GitLab CI/CD, Azure DevOps & GitHub Actions',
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
        'Rust',
        'C# / .NET',
        'Go',
        'TypeScript / JavaScript',
        'Python',
        'Odin',
        'SQL Server / PostgreSQL / SQLite',
        'Bash / PowerShell',
      ],
    },
    {
      category: 'AI & Developer Experience',
      items: [
        'Agent-Ready Infrastructure Repositories (AGENTS.md & Offline Gates)',
        'Deterministic Verification & Dry-Run Contracts',
        'Code-First Database Migration Frameworks',
        'Developer Onboarding Automation',
      ],
    },
  ],
  experience: [
    {
      organization: 'B2B Financial Analytics SaaS',
      context: 'Early-stage startup scaled through enterprise growth and corporate ownership transitions',
      period: '2014 - 2026',
      roles: [
        'VP, Head of DevOps & Infrastructure',
        'Chief Information Security Officer (CISO)',
        'Senior DevOps Engineer',
      ],
      highlights: ['SOC 2 Type II', 'CIS Enclave', '~30% FinOps Savings', 'SAML / OIDC SSO'],
      subsections: [
        {
          heading: 'Security & Leadership',
          bullets: [
            'Built the security program from scratch, including policies, phishing exercises, and annual staff training, with zero production breaches.',
            'Ran multiple successful SOC 2 Type II audits end to end.',
            'Led long-running enterprise technical security reviews and hardened production Azure enclaves to CIS benchmarks.',
            'Led federated SSO partnerships implementing SAML 2.0 (IdP-initiated and SP-initiated), OIDC, and strict JWT verification.',
            'Managed multiple DevOps and IT engineering teams and supported enterprise technical sales and RFPs.',
          ],
        },
        {
          heading: 'Cloud & Platform',
          bullets: [
            'Cut monthly cloud spend by roughly 30% through SQL consolidation, SKU right-sizing, reserved capacity, and automated non-production shutdowns.',
            'Refactored monolithic Terraform into modular DAG-ordered stacks that cut deployment times by up to 40% and automated DR runs.',
            'Built Go automation CLIs for cloud storage lifecycle cleanup and executive infrastructure reporting.',
            'Introduced agent-ready infrastructure repository standards with AGENTS.md contracts, offline policy gates, and dry-run CLI flags.',
            'Automated developer workstation setup with PowerShell from days to about an hour.',
            'Architected multi-environment GitLab and Azure DevOps CI/CD pipelines across Azure and AWS.',
          ],
        },
        {
          heading: 'Software & Performance',
          bullets: [
            'Built external market-data integrations and custom client onboarding pipelines.',
            'Traced and fixed a severe production memory leak in a custom .NET RPC layer caused by unpooled HttpClient usage.',
            'Guided backend query optimizations that sped up client report generation by up to 30%.',
            'Authored authenticated encryption reference implementations using AES-256-GCM and AES-CBC encrypt-then-MAC with HKDF.',
          ],
        },
      ],
    },
    {
      organization: 'Investment Management Firm',
      context: 'Internal portfolio operations software',
      period: '2011 - 2014',
      roles: ['Senior Developer'],
      highlights: ['C# / SQL Server', 'Migration Framework', 'Portfolio Systems'],
      bullets: [
        'Built front-end workflows and SQL Server data layers for a custom portfolio management application in C# and JavaScript.',
        'Implemented automated notification workflows for upcoming liquidity and cash-flow events.',
        'Created a code-first C# database migration framework with raw-SQL fallback to replace manual release scripts and brittle ORM tooling.',
      ],
    },
    {
      organization: 'Software Engineering Consultancy',
      context: 'Public-sector and commercial client engagements',
      period: '2007 - 2011',
      roles: ['Senior Software Developer'],
      highlights: ['Polyglot Delivery', '60s to 1-2s Perf Win', '.NET Stabilization'],
      bullets: [
        'Delivered consulting engagements across public-sector and commercial clients in Java, Ruby, Python, PHP, and C#.',
        'Cut page load times on a data- and SVG-heavy web application from roughly 60 seconds to 1-2 seconds by eliminating repeated full-DOM queries.',
        'Stabilized legacy .NET components and tuned backend and browser performance bottlenecks.',
      ],
    },
    {
      organization: 'Web and Custom Software Agency',
      context: 'Client web applications and e-commerce',
      period: '2004 - 2007',
      roles: ['Developer'],
      highlights: ['Full-Stack Web', 'C# / PHP / JS', 'Legacy CMS Fixes'],
      bullets: [
        'Moved from visual design into software development using JavaScript, PHP, and C#.',
        'Built custom client websites, financial calculators, and small e-commerce applications.',
        'Resolved stability defects in legacy .NET content management software.',
      ],
    },
  ],
  educationAndClearance: [
    {
      label: 'Bachelor of Science',
      detail: 'Undergraduate degree',
    },
    {
      label: 'Former Federal Security Clearance',
      detail: 'Inactive (held during earlier public-sector consulting)',
    },
  ],
};
