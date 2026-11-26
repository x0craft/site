export interface ProjectItem {
  slug: string;
  name: string;
  tagline: string;
  description: string;
  status: 'Open-Core + Enterprise' | 'Active Preview' | 'Open Source' | 'Architecture & Design';
  category:
    | 'Products & Runtimes'
    | 'Cryptography & Secrets'
    | 'Containers & SSH'
    | 'Rust Foundations'
    | 'Polyglot Libraries';
  repoUrl: string;
  docsUrl?: string;
  installCommand?: string;
  stack: string[];
  metrics: string[];
  architecture: string[];
  relatedDoc?: string;
  relatedPost?: string;
}

export const projects: ProjectItem[] = [
  {
    slug: 'vaelspire',
    name: 'vaelspire',
    tagline: 'Open-core Rust identity platform, forward-auth sentinel, and composable auth toolkit',
    description:
      'Zero-GC static Rust identity binary combining an OIDC/OAuth 2.0 Identity Provider, reverse-proxy /forward-auth sentinel, Passkeys/WebAuthn, MFA, and RBAC—backed by 6 MIT-licensed composable Rust crates.',
    status: 'Open-Core + Enterprise',
    category: 'Products & Runtimes',
    repoUrl: 'https://github.com/neotales/vaelspire',
    docsUrl: 'https://docs.vaelspire.dev',
    stack: ['Rust', 'Axum', 'SQLite & PostgreSQL', 'Passkeys / WebAuthn', 'OIDC / OAuth 2.0'],
    metrics: ['6 MIT crates', 'v0.2.0-m2', '/forward-auth sentinel', 'Ed25519 offline licenses'],
    architecture: [
      'Reverse-proxy /forward-auth endpoint for Caddy, Traefik, and Nginx emitting verified X-Vaelspire-* identity headers.',
      'Composable Better-Auth-style crates: vaelspire-core, vaelspire-auth, vaelspire-axum, vaelspire-email, vaelspire-store-sqlite, and vaelspire-store-postgres.',
      'Single static binary core scaling to multi-region active-active geo-replication and WORM audit storage in Enterprise.',
    ],
  },
  {
    slug: 'rs-vaults',
    name: 'vaelsgard / rs-vaults',
    tagline: 'Unified secrets, certificates, and keys abstraction in Rust with nv:// URI routing',
    description:
      'Unified Rust traits and 15 crates for reading, ensuring, versioning, soft-deleting, and purging secrets, X.509 certificates, and private keys across local encrypted vaults, OS keyrings, and cloud/self-hosted secret managers.',
    status: 'Open Source',
    category: 'Cryptography & Secrets',
    repoUrl: 'https://github.com/neotales/rs-vaults',
    docsUrl: 'https://vaelsgard.dev',
    installCommand: 'cargo add neotales-vaults-core neotales-vaults-registry neotales-vaults-keepass',
    stack: ['Rust', 'nv:// URI Broker', 'Age + AES-256-GCM', 'KeePass KDBX 4.1', 'OpenBao / Vault', 'AWS / Azure / GCP'],
    metrics: ['15 Rust crates', '13 provider drivers', 'UUIDv7 versioning', 'Container-verified E2E'],
    architecture: [
      'Local-first drivers for age-sqlite, age-json, KeePass KDBX 4.1, and native OS credential stores alongside OpenBao/Vault, Infisical, Bitwarden/Vaultwarden, AWS, Azure, and GCP.',
      'Resilience-backed reads with method -> client -> global retry precedence; never automatically retries secret writes.',
      'Ciphertext-bound expiry, status flags, and AAD context across UUIDv7-versioned secret, key, and certificate entries.',
    ],
  },
  {
    slug: 'neo-pack',
    name: 'neo-pack (npack)',
    tagline: 'Single-binary Rust release CLI, Ratatui TUI, and artifact packager',
    description:
      'Ship multi-language binaries and container artifacts from a declarative schema-1 TOML/YAML manifest with optional embedded QuickJS plan hooks and tested shell-free argv builders.',
    status: 'Active Preview',
    category: 'Products & Runtimes',
    repoUrl: 'https://github.com/neotales/neo-pack',
    docsUrl: 'https://npack.neotales.dev',
    stack: ['Rust', 'rquickjs Plan Hooks', 'Ratatui TUI', 'SHA-2 / SHA-3 / BLAKE3', 'TOML / YAML'],
    metrics: ['8 toolchain builders', 'Zero shell invocation', 'Interactive npack tui', 'Checksummed archives'],
    architecture: [
      'Constructs literal argv vectors for Cargo, Go, Zig, Odin, C, Deno, Bun, and .NET via neotales-args without shell evaluation.',
      'Packages tar.gz, zip, install.sh, and install.ps1 with SHA-256/512, SHA-3, BLAKE2, and BLAKE3 checksum manifests.',
      'Fails closed by name on unimplemented formats or disabled QuickJS hooks rather than silently skipping steps.',
    ],
  },
  {
    slug: 'neolitejs',
    name: 'neo-js / neolitejs',
    tagline: 'Default-deny capability-gated JavaScript/TypeScript runtime in Rust (rquickjs)',
    description:
      'Featherweight ECMAScript and type-erased TypeScript runtime embedding 23 native Rust neo:* modules behind explicit host capability flags with zero ambient authority.',
    status: 'Active Preview',
    category: 'Products & Runtimes',
    repoUrl: 'https://github.com/neotales/neolitejs',
    docsUrl: 'https://neojs.neotales.dev',
    stack: ['Rust', 'rquickjs 0.14', 'TypeScript Type Erasure', '23 neo:* Native Modules'],
    metrics: ['23 neo:* modules', '570+ Linux gate tests', 'Zero ambient permissions', 'Direct .ts / .mts run'],
    architecture: [
      'Filesystem, env, network, process execution, stdio, and Windows Registry each require explicit opt-in flags and module allowlists.',
      'Ships native neo:fs, neo:crypto (AES-256-GCM), neo:age, neo:hash, neo:exec, neo:dotenv, neo:test, neo:assert, and scheduler modules.',
      'Executes .ts and .mts scripts directly via fast type erasure alongside systemd and Windows Task Scheduler XSD-validated units.',
    ],
  },
  {
    slug: 'neo-env',
    name: 'neo-env (nenv)',
    tagline: 'Project-scoped Rust developer environment configurator without shell plugins',
    description:
      'Makes declared tools, environment changes, and task execution reproducible and inspectable without requiring background daemons or fragile shell hooks.',
    status: 'Open Source',
    category: 'Products & Runtimes',
    repoUrl: 'https://github.com/neotales/neo-env',
    stack: ['Rust', 'neotales-env', 'neotales-dotenv', 'neotales-gotmpl', 'neotales-process'],
    metrics: ['Daemon-free', 'Zero shell plugins', 'Scoped env expansion', 'Cross-platform'],
    architecture: [
      'Evaluates project toolchains and environment variables cleanly using scoped interpolation and literal argv process execution.',
      'Separates core environment modeling, configuration parsing, policy validation, and tool installation into modular Rust crates.',
      'Supports deterministic execution modes without mutating ambient shell state unexpectedly.',
    ],
  },
  {
    slug: 'neo-keepass',
    name: 'neo-keepass (nkp)',
    tagline: 'Headless KeePass KDBX CLI and opt-in terminal UI in Rust',
    description:
      'Headless KeePass vault CLI and terminal UI built on neotales-keepass for managing vault aliases, entries, protected fields, and attachments in automation or interactive sessions.',
    status: 'Open Source',
    category: 'Cryptography & Secrets',
    repoUrl: 'https://github.com/neotales/neo-keepass',
    stack: ['Rust', 'neotales-keepass', 'KDBX 4.1', 'CLI + TUI'],
    metrics: ['Headless CLI + TUI', 'KDBX 3.1 / 4.0 / 4.1', 'Bounded memory', 'Vault aliases'],
    architecture: [
      'Manages vault contexts and aliases while executing explicit entry, field, attachment, and automation commands.',
      'Shares the exact bounded neotales-keepass codec used by rs-config and rs-vaults.',
      'Enforces strict memory bounds and platform-protected secret handling.',
    ],
  },
  {
    slug: 'rs-docker',
    name: 'rs-docker',
    tagline: '5 Rust crates for Docker without Bollard: Engine 1.55, Compose, Bake, BuildKit & OCI',
    description:
      'Pure-Rust Docker Engine API 1.55 client over HTTP/Unix/TLS/SSH, daemon-free Compose resolver with openat2 cross-file extends, Bake planner, BuildKit, and OCI Distribution.',
    status: 'Open Source',
    category: 'Containers & SSH',
    repoUrl: 'https://github.com/neotales/rs-docker',
    installCommand: 'cargo add neotales-docker neotales-docker-compose neotales-docker-bake neotales-docker-buildkit neotales-oci-distribution',
    stack: ['Rust', 'Docker Engine API 1.55', 'Compose + Bake', 'BuildKit', 'OCI Distribution'],
    metrics: ['5 Rust crates', '2,980+ workspace tests', 'Zero Bollard dependency', 'openat2 Compose'],
    architecture: [
      'Owns the HTTP, Unix socket, TLS, and SSH transport up to Docker Engine API 1.55 without generated Bollard clients.',
      'Daemon-free Compose resolver tracks provenance and resolves cross-file extends via bounded openat2 descriptors.',
      'Includes Bake target graph planning, BuildKit orchestration, and strict OCI digest policy verification.',
    ],
  },
  {
    slug: 'rs-ssh',
    name: 'rs-ssh',
    tagline: 'Pure-Rust SSH-2 protocol, post-quantum KEX, tunnels & rooted openat2 SFTP/SCP',
    description:
      'Complete SSH-2 wire codec, key exchange, authentication, -L/-R port forwarding, and openat2-rooted SFTP/SCP verified end-to-end against live OpenSSH 10.6 peers.',
    status: 'Open Source',
    category: 'Containers & SSH',
    repoUrl: 'https://github.com/neotales/rs-ssh',
    installCommand: 'cargo add neotales-ssh',
    stack: ['Rust', 'SSH-2', 'Ed25519 / P-256 / RSA', 'sntrup761x25519', 'openat2 SFTP/SCP'],
    metrics: ['OpenSSH 10.6 E2E verified', 'Post-quantum KEX', 'ML-DSA opt-in', 'Rooted openat2 SFTP'],
    architecture: [
      'Refuses unknown host keys by default; supports known_hosts pins, SSH agent auth, security-key callbacks, and ProxyCommand.',
      'Implements post-quantum sntrup761x25519-sha512@openssh.com key exchange and draft-sfluhrer-ssh-mldsa-08 host/userauth keys.',
      'Provides -L/-R byte-splicing port tunnels and path-confined SFTP/SCP servers using Linux openat2.',
    ],
  },
  {
    slug: 'rs-x509',
    name: 'rs-x509',
    tagline: 'X.509 DER/PEM certificates, OpenSSH keypair conversion & RFC 6187 wire codecs',
    description:
      'Converts OpenSSH key pairs (Ed25519, ECDSA, RSA, encrypted private keys) into X.509 certificates, translates DER certificates to RFC 6187 SSH lines, and verifies OpenSSH certs.',
    status: 'Open Source',
    category: 'Cryptography & Secrets',
    repoUrl: 'https://github.com/neotales/rs-x509',
    installCommand: 'cargo add neotales-x509',
    stack: ['Rust', 'X.509 DER / PEM', 'RFC 6187', 'OpenSSH Certificates', 'Ed25519 / P-256'],
    metrics: ['Zero OpenSSL bindings', 'RFC 6187 bidirectional', 'Encrypted key support', 'Explicit trust boundaries'],
    architecture: [
      'Bridges X.509 PKI and OpenSSH certificate formats bidirectionally while keeping trust policy decisions in caller code.',
      'Supports bcrypt + AES-256-CTR encrypted OpenSSH private keys alongside PEM encoding and named OIDs.',
    ],
  },
  {
    slug: 'rs-age',
    name: 'rs-age',
    tagline: 'Age v1 file encryption in Rust: X25519, post-quantum, SSH, scrypt & armor',
    description:
      'Complete Rust implementation of the age v1 specification supporting multi-recipient headers, X25519 and post-quantum recipients, scrypt passphrases, SSH keys, and ASCII armor.',
    status: 'Open Source',
    category: 'Cryptography & Secrets',
    repoUrl: 'https://github.com/neotales/rs-age',
    installCommand: 'cargo add neotales-age',
    stack: ['Rust', 'age v1 Spec', 'X25519', 'Post-Quantum', 'Scrypt & SSH'],
    metrics: ['age v1 compliant', 'Multi-recipient', 'Post-quantum recipients', 'Backs rs-vaults'],
    architecture: [
      'Cleanly separates AgeRecipient (public encryption half) from AgeIdentity (private decryption half).',
      'Backs local encrypted JSON and SQLite secret storage drivers in neotales/rs-vaults.',
    ],
  },
  {
    slug: 'rs-keepass',
    name: 'rs-keepass',
    tagline: 'Headless, bounded KeePass KDBX 4.1 codec with OS memory protection adapters',
    description:
      'Reads, writes, and edits KeePass KDBX vaults with strict memory bounds, Argon2/AES-KDF, protected entry streams, recycle-bin tombstones, and optional OS locked memory pages.',
    status: 'Open Source',
    category: 'Cryptography & Secrets',
    repoUrl: 'https://github.com/neotales/rs-keepass',
    installCommand: 'cargo add neotales-keepass neotales-keepass-platform',
    stack: ['Rust', 'KDBX 3.1 / 4.0 / 4.1', 'Argon2id / AES-KDF', 'OS Locked Memory'],
    metrics: ['2 crates', 'Bounded KDBX parser', 'Protected streams', 'Linux / macOS / Windows'],
    architecture: [
      'Powers neo-keepass (nkp), rs-config KeePass source, and rs-vaults KeePass driver.',
      'Strict header and payload bounds prevent malformed KDBX files from triggering unbounded allocations.',
    ],
  },
  {
    slug: 'rs-config',
    name: 'rs-config',
    tagline: 'Ordered multi-format configuration merging into provenance-tracked snapshots',
    description:
      'Merges JSON, JSON5, JSONC, TOML, YAML, INI, dotenv, environment, and CLI args into an immutable typed snapshot with per-node provenance and opt-in KeePass KDBX mounting.',
    status: 'Open Source',
    category: 'Rust Foundations',
    repoUrl: 'https://github.com/neotales/rs-config',
    installCommand: 'cargo add neotales-config neotales-config-keepass',
    stack: ['Rust', 'JSON / TOML / YAML / INI', 'Provenance Tracking', 'KeePass KDBX Source'],
    metrics: ['2 crates', '408 tests passing', 'Per-node provenance', 'Memory-only default'],
    architecture: [
      'Core crate never compiles a vault codec; KeePass KDBX secret mounting is isolated in neotales-config-keepass.',
      'Supports reload polling and scoped interpolation via neotales-env without ambient mutation.',
    ],
  },
  {
    slug: 'rs-db',
    name: 'rs-db',
    tagline: 'Driver-neutral SQL contract, multi-engine providers & validated migrations',
    description:
      'Virtual Cargo workspace providing unified SQL execution, typed bindings, caller-authorized PageSource paging, and checksum-verified migrations across 8 database engines.',
    status: 'Open Source',
    category: 'Rust Foundations',
    repoUrl: 'https://github.com/neotales/rs-db',
    installCommand: 'cargo add neotales-dbapi neotales-dbapi-sqlite neotales-migration',
    stack: ['Rust', 'SQLite / Postgres / MySQL', 'MSSQL / libSQL / D1', 'ClickHouse'],
    metrics: ['8 database families', '763 fixture-free tests', '7 live engines verified', 'Powers Vaelspire'],
    architecture: [
      'Decouples application and library contracts from sqlx while keeping explicit parameter types and transaction boundaries.',
      'Provides caller-authorized RowLimit / PageSource paging and checksummed schema migrations.',
    ],
  },
  {
    slug: 'rs-ospm',
    name: 'rs-ospm',
    tagline: '15 Rust crates for OS package managers (APT, Pacman) & verified tool releases',
    description:
      'Capability traits and explicit drivers for APT and Pacman alongside verified archive extractors and GitHub, GitLab, Aqua, Cargo, Go, and pnpm tool release installers.',
    status: 'Open Source',
    category: 'Rust Foundations',
    repoUrl: 'https://github.com/neotales/rs-ospm',
    installCommand: 'cargo add neotales-ospm-core neotales-ospm-github neotales-ospm-archive',
    stack: ['Rust', 'APT / Pacman', 'GitHub / GitLab Releases', 'Aqua / Cargo / Go / pnpm'],
    metrics: ['15 Rust crates', 'C ABI status queries', 'Explicit CLI backends', 'Aqua recipe subset'],
    architecture: [
      'Separates read-only native C ABI status queries (libapt-pkg / libalpm) from explicit CLI mutation backends with zero silent fallback.',
      'Includes verified release asset selection, archive extraction, and Aqua GitHub release recipes.',
    ],
  },
  {
    slug: 'rs-exec',
    name: 'rs-exec',
    tagline: 'Shell-free external command runner, pipeline chainer & 26-runtime script builders',
    description:
      'Two focused crates: neotales-exec runs external commands and pipelines directly without a shell; neotales-exec-script constructs exact argv vectors for 26 shells and runtimes.',
    status: 'Open Source',
    category: 'Rust Foundations',
    repoUrl: 'https://github.com/neotales/rs-exec',
    installCommand: 'cargo add neotales-exec neotales-exec-script',
    stack: ['Rust', 'Process Pipelines', '26 Script Runtimes', 'Zero Shell Eval'],
    metrics: ['2 crates', '26 script runtimes', 'Owned builders', 'One-way dependency'],
    architecture: [
      'One-way dependency boundary keeps process-only callers free of script runtime builder weight.',
      'Constructs exact invocation flags for bash, zsh, fish, pwsh, node, bun, deno, python, uv, go, dotnet, and more.',
    ],
  },
  {
    slug: 'rs-args',
    name: 'rs-args',
    tagline: 'Literal argv parsing, splitting & joining with zero shell evaluation',
    description:
      'Splits, joins, parses, and builds command-line argument vectors while keeping $HOME, $(cmd), pipes, and redirects strictly literal.',
    status: 'Open Source',
    category: 'Rust Foundations',
    repoUrl: 'https://github.com/neotales/rs-args',
    installCommand: 'cargo add neotales-args',
    stack: ['Rust', 'POSIX / Windows Argv', 'Zero Shell Eval'],
    metrics: ['1 crate', 'unix_join + windows_join', 'Zero shell injection'],
    architecture: [
      'Handles single/double quotes, escaped quotes, and continuations without evaluating shell metacharacters.',
      'Exposes explicit unix_join and windows_join alongside host-native join.',
    ],
  },
  {
    slug: 'rs-env',
    name: 'rs-env',
    tagline: 'Scoped environment interpolation and PATH composition without global mutation',
    description:
      'Expands $VAR, ${NAME:-default}, and ${NAME:=default} references and composes cross-platform PATH values using injectable get/set closures.',
    status: 'Open Source',
    category: 'Rust Foundations',
    repoUrl: 'https://github.com/neotales/rs-env',
    installCommand: 'cargo add neotales-env',
    stack: ['Rust', 'Scoped Interpolation', 'Cross-Platform PATH'],
    metrics: ['1 crate', 'Zero global mutation', 'Command subst disabled'],
    architecture: [
      'Injectable with_get and with_set closures prevent variable expansion from mutating ambient process env.',
      'Leaves $(command) substitution and Windows %NAME% disabled by default for predictable security.',
    ],
  },
  {
    slug: 'rs-dotenv',
    name: 'rs-dotenv',
    tagline: 'Lossless, zero-I/O dotenv document parser, editor & serializer',
    description:
      'Parses, edits, merges, and formats .env documents while preserving ordering, blank lines, inline comments, quote styles, and export prefixes.',
    status: 'Open Source',
    category: 'Rust Foundations',
    repoUrl: 'https://github.com/neotales/rs-dotenv',
    installCommand: 'cargo add neotales-dotenv',
    stack: ['Rust', 'Lossless AST', 'Pure Memory / Zero I/O'],
    metrics: ['1 crate', 'Comment-preserving', 'Span-accurate errors'],
    architecture: [
      'Round-trips .env documents cleanly via to_string() with inline comments and export prefixes intact.',
      'Pure memory parser performing zero hidden filesystem I/O or implicit variable expansion.',
    ],
  },
  {
    slug: 'rs-gotmpl',
    name: 'rs-gotmpl',
    tagline: 'Pure Go text/template engine paired with deterministic Sprig helpers',
    description:
      'Two decoupled crates following Go boundaries: neotales-gotmpl renders a safe Go text/template subset, and neotales-sprig supplies deterministic Sprig helpers.',
    status: 'Open Source',
    category: 'Rust Foundations',
    repoUrl: 'https://github.com/neotales/rs-gotmpl',
    installCommand: 'cargo add neotales-gotmpl neotales-sprig',
    stack: ['Rust', 'Go text/template', 'Sprig Helpers'],
    metrics: ['2 decoupled crates', 'Deterministic output', 'Used by rs-docker'],
    architecture: [
      'Neither crate depends on the other; wire neotales-sprig opt-in via register_group.',
      'Drives template evaluation in neotales-docker-compose and neotales-docker-bake.',
    ],
  },
  {
    slug: 'rs-retry',
    name: 'rs-retry',
    tagline: 'Runtime-agnostic retry policies, resilience pipelines & HTTP status classification',
    description:
      'Three zero-runtime crates defining immutable backoff/jitter policies, ordered retry/timeout/circuit-breaker pipelines, and HTTP Retry-After classifiers.',
    status: 'Open Source',
    category: 'Rust Foundations',
    repoUrl: 'https://github.com/neotales/rs-retry',
    installCommand: 'cargo add neotales-retry neotales-resilience neotales-resilience-http',
    stack: ['Rust', 'Backoff & Jitter', 'Circuit Breakers', 'HTTP Retry-After'],
    metrics: ['3 crates', 'Zero async lock-in', 'Powers rs-vaults'],
    architecture: [
      'No Tokio or async-executor lock-in—works synchronously or with any async runtime.',
      'Implements method -> client -> global resilience pipeline precedence inside neotales/rs-vaults.',
    ],
  },
  {
    slug: 'js-lib',
    name: 'js-lib (@neotales/*)',
    tagline: '24 cross-runtime TypeScript/JS packages tested on Bun, Deno, Node, workerd & QuickJS',
    description:
      'Zero-dependency std, OS keyring/FFI, and cryptography packages published under @neotales/* on JSR and npm, running identically across server, edge, and embedded JS engines.',
    status: 'Open Source',
    category: 'Polyglot Libraries',
    repoUrl: 'https://github.com/neotales/js-lib',
    installCommand: 'npx jsr add @neotales/chars @neotales/strings @neotales/args @neotales/results',
    stack: ['TypeScript', 'JSR & npm', 'Bun / Deno / Node', 'Cloudflare workerd', 'QuickJS-ng'],
    metrics: ['24 packages', '7 JS runtimes tested', '14 std / 5 os / 5 crypto', 'Zero external deps'],
    architecture: [
      'Covers std (@neotales/results, strings, args, env, dotenv, path, fs, exec), OS bindings (darwin-keychain, linux-libsecret, win-cred, win-registry), and crypto (crypto, x509, age, keepass, config).',
      'Verified across Bun, Node, Deno, Cloudflare workerd, QuickJS-ng, Ende, and ClearScript V8 via a portable test runner.',
      'Automated JSR & npm dry-run publish checks prevent test files or workspace leaks.',
    ],
  },
  {
    slug: 'dn-lib',
    name: 'dn-lib (Neotales.*)',
    tagline: 'Trimmable, AOT-ready .NET 11 libraries for Results, Crypto, Age, KeePass, SSH & Docker',
    description:
      'Modern C# / .NET 11 foundational libraries enforcing IsTrimmable across every packable assembly, with union-style Result<T>/ValueResult<T> primitives and 30+ NuGet packages.',
    status: 'Open Source',
    category: 'Polyglot Libraries',
    repoUrl: 'https://github.com/neotales/dn-lib',
    installCommand: 'dotnet add package Neotales.Core',
    stack: ['C# / .NET 11', 'Native AOT / ILLink', 'NuGet & GitHub Packages', 'OIDC Publishing'],
    metrics: ['13 release groups', '30+ NuGet packages', '100% IsTrimmable', 'Ubuntu / Win / macOS'],
    architecture: [
      'Provides Neotales.Core union Result<T>/ValueResult<T>, AEAD crypto, X.509, Age, KeePass, managed SSH, OCI/Docker/Compose/Bake, HCL, and resilience pipelines.',
      'Builds cleanly with the .NET trim analyzer across Linux, Windows, and macOS with locked NuGet restore.',
      'Publishes via SHA-pinned workflows using OIDC trusted publishing.',
    ],
  },
  {
    slug: 'odin-lib',
    name: 'odin-lib (neotales:*)',
    tagline: '20 vendored Odin packages for systems, crypto, age, keepass, SSH, Docker & SQLite',
    description:
      'Flat vendored Odin source collection under lib/ (import "neotales:*") designed for git subtree pinning with zero package-manager ceremony.',
    status: 'Open Source',
    category: 'Polyglot Libraries',
    repoUrl: 'https://github.com/neotales/odin-lib',
    installCommand: 'odin test . -collection:neotales=/path/to/odin-lib/lib',
    stack: ['Odin', 'Native Crypto & Age', 'KeePass / SSH / Docker', 'SQLite / Go Templates'],
    metrics: ['20 packages', '450+ .odin files', '13,600+ lines crypto', 'git subtree ready'],
    architecture: [
      'Flat collection layout under lib/ supports clean imports like import "neotales:age" and import "neotales:ssh".',
      'Includes Core/Systems (cache, config, dotenv, env, hilo, term, queue, jobs), Crypto/Auth (crypto, age, keepass, auth, jwt), and Net/DB (ssh, docker, web, tls, db, sqlite, gotmpl, otel).',
      'Explicitly documents internal dependency closures for minimal subtree vendoring.',
    ],
  },
];
