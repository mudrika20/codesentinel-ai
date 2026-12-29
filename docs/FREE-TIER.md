# Zero-spend deployment constraints

Requirement: no personal expenditure. No paid subscriptions, auto-renewing trials, automatic upgrades, or uncapped API usage. No hosting services have been provisioned.

Reviewed 2026-12-29:

- Render free web services sleep and have monthly usage limits. Render does not offer free background worker compute. The pictured FastAPI + separate always-on Celery deployment therefore cannot be assumed free: https://render.com/docs/free and https://render.com/articles/do-render-apps-sleep-or-have-cold-starts
- Supabase free projects may pause after low activity over seven days. This affects availability: https://supabase.com/docs/guides/platform/free-project-pausing
- Vercel Hobby is limited to personal, non-commercial use and has usage caps. Confirm eligibility before adopting it: https://vercel.com/pricing
- No AI provider or free inference quota is selected. Do not assume an OpenAI subscription includes API credits, or that a free inference quota will support a public service.

For now use local PostgreSQL/Redis and later mocked AI responses during development. Before public deployment, choose a genuinely free worker strategy and eligible provider, verify current terms and quota limits, and document enforcement. Any architectural change needs to be explicit.

Design admission limits for jobs per user/repository/day, diff size, tokens per review, retry count and concurrent jobs. Refuse new work when a budget is exhausted; do not fall back to paid inference. Use provider-side hard limits where available. Client-side estimates alone cannot guarantee a zero bill on a paid account.

A limited public beta may be possible, but this exact architecture does not currently have a verified zero-cost, continuously available deployment plan. Free-tier sleeping, pauses and quotas must be reflected in user expectations.
