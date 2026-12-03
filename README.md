<h1 align="center">Saransh Pandey</h1>

<p align="center">
  <b>Full-stack and backend engineer</b> · Next.js · TypeScript · Node.js · PostgreSQL<br/>
  Software Engineer Intern at Astaraz · B.Tech IT, KIIT University (CGPA 8.19)
</p>

<p align="center">
  <a href="https://www.linkedin.com/in/saransh2006"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn" /></a>
  <a href="mailto:saransh.works2006@gmail.com"><img src="https://img.shields.io/badge/Email-EA4335?style=for-the-badge&logo=gmail&logoColor=white" alt="Email" /></a>
  <a href="https://x.com/SaranshRoukin"><img src="https://img.shields.io/badge/X-000000?style=for-the-badge&logo=x&logoColor=white" alt="X" /></a>
  <a href="https://github.com/saransh-dev12/saransh-dev12/raw/main/Resume_Saransh_Pandey.pdf"><img src="https://img.shields.io/badge/Resume-PDF-2ea44f?style=for-the-badge" alt="Resume (PDF)" /></a>
</p>

---

## About

I build web products end to end, with most of my care going into the backend: data models that enforce their own rules, APIs that are safe to retry, and tests that prove it. I currently work on a production tarot and reader marketplace, and I ship my own projects to live URLs with CI behind them.

**Open to** software, full-stack and backend internships. Remote or on-site in India. Can start immediately.

## Featured projects

| Project | What it is | Stack | Links |
| :-- | :-- | :-- | :-- |
| **Roviel** | Multi-currency finance tracker: 43 REST endpoints, 12 tables, a 200-currency converter. Money is stored as integer minor units (BigInt, per-currency exponents) and cross-currency transfers are atomic with captured rates. Optional TOTP two-factor with recovery codes. 152 Playwright E2E checks and a 479-check responsive matrix gate CI. | TypeScript, Express, PostgreSQL, Prisma, Vite | [Code](https://github.com/saransh-dev12/roviel) · [Live](https://roviel.vercel.app) |
| **Monolith** | Turns an idea into an AI-drafted, editable plan on a Kanban board. Per-user isolation with 15 Row Level Security policies across 6 tables, plan confirmation in one idempotent Postgres transaction, atomic daily AI quota. 14 Playwright specs and 4 pgTAP suites; Lighthouse 100 on all four categories. | Next.js 16, React 19, TypeScript, Supabase, PostgreSQL | [Code](https://github.com/saransh-dev12/monolith) · [Live](https://monolith-navy.vercel.app) |

## Professional experience

**Software Engineer Intern, Astaraz** · Aug 2026 – present · Tarot and reader marketplace

- **Backend:** built a private wellbeing journal and mood check-in API on PostgreSQL and Drizzle: 2 tables, 6 REST operations, 22 tests, 5 database CHECK constraints and per-user idempotency keys, so retries never duplicate and limits hold even if the app layer is bypassed.
- **Privacy:** owner-only permission that no staff role holds, 404 instead of 403 on other people's ids, no-store responses, and account export and erasure covering both tables.
- **Contracts and CI:** 979-line OpenAPI document generated from typed Zod schemas; kept CI green in a codebase of 165 migrations.
- **Frontend and SEO:** rebuilt the public site (80+ commits, 530+ files) on Next.js App Router, TypeScript and CSS Modules under a strict CSP; 78 crawlable tarot card pages, 308 redirects, JSON-LD.

## Tech stack

<p>
  <img src="https://skillicons.dev/icons?i=ts,js,nodejs,express,react,nextjs,postgres,supabase,prisma,vite,tailwind&theme=dark" alt="Core stack" />
</p>
<p>
  <img src="https://skillicons.dev/icons?i=cpp,html,css,git,github,githubactions,vercel,postman&theme=dark" alt="Languages and tools" />
</p>

| Area | Tools |
| :-- | :-- |
| Languages | TypeScript, JavaScript, SQL, C++, HTML, CSS |
| Backend and data | Node.js, Express, REST, OpenAPI, PostgreSQL, Drizzle, Prisma, Supabase (RLS), Zod, JWT, Clerk |
| Frontend | React, Next.js (App Router), CSS Modules, Tailwind CSS, Vite |
| Testing and delivery | Playwright, Vitest, pgTAP, GitHub Actions, Vercel, Render, Neon |

## How I work

- **Constraints live in the database.** CHECK constraints, Row Level Security and idempotency keys, not just application code.
- **Money and other exact values** are integers, never floats.
- **Every feature ships with proof:** unit, database and end-to-end tests, run in CI before release.
- **Accessibility and performance** are measured, not assumed (Lighthouse and WCAG 2.2 AA checks).

## Contact

Email [saransh.works2006@gmail.com](mailto:saransh.works2006@gmail.com) or message me on [LinkedIn](https://www.linkedin.com/in/saransh2006).
