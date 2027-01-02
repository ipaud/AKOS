// Every pack, in board order, and the colour of each domain. Kept equal to
// bin/board.py by tests/unit/test_board.py.
export const PACKS: readonly string[] = [
  'product/continuous-discovery-habits',
  'product/escaping-the-build-trap',
  'product/experimentation',
  'product/inspired',
  'product/lean-startup',
  'ux/apple-hig',
  'ux/don-norman',
  'ux/laws-of-ux',
  'ux/material-design',
  'ux/nielsen-norman-group',
  'ux/refactoring-ui',
  'ux/steve-krug',
  'ux/universal-principles-of-design',
  'ux/wcag',
  'content/gov-uk-content-design',
  'content/ux-writing',
  'mobile/responsive-web',
  'mobile/touch-ergonomics',
  'frontend/css',
  'frontend/design-systems',
  'frontend/html',
  'frontend/react',
  'frontend/seo',
  'frontend/typescript',
  'backend/graphql',
  'backend/postgres',
  'backend/rest',
  'backend/supabase',
  'embedded/esp-idf',
  'embedded/micropython',
  'games/accessibility',
  'games/qa',
  'architecture/clean-architecture',
  'architecture/design-patterns',
  'architecture/domain-driven-design',
  'architecture/martin-fowler-refactoring',
  'architecture/philosophy-of-software-design',
  'architecture/solid',
  'architecture/twelve-factor-app',
  'ai-engineering/agent-evals',
  'ai-engineering/agent-foundations',
  'ai-engineering/agent-security',
  'ai-engineering/coding-agents',
  'ai-engineering/context-engineering',
  'ai-engineering/tool-design',
  'security/auth',
  'security/nist-ssdf',
  'security/owasp-api-top-10',
  'security/owasp-asvs',
  'security/owasp-top-10',
  'security/privacy',
  'testing/playwright',
  'testing/qa-checklists',
  'testing/tdd',
  'testing/testing-pyramid',
  'devops/ci-cd',
  'devops/deployment',
  'devops/git',
  'devops/observability',
  'devops/sre',
  'performance/browser-rendering',
  'performance/core-web-vitals',
  'performance/network-performance',
  'performance/web-dev',
]

export const COLORS: Readonly<Record<string, string>> = {
  'product': '#ff5a36', // People
  'ux': '#ff5a36', // People
  'content': '#ff5a36', // People
  'mobile': '#ff5a36', // People
  'frontend': '#3d7bff', // Build
  'backend': '#3d7bff', // Build
  'embedded': '#3d7bff', // Build
  'games': '#3d7bff', // Build
  'architecture': '#ffc21a', // Structure
  'ai-engineering': '#ffc21a', // Structure
  'security': '#19a869', // Protect
  'testing': '#19a869', // Protect
  'devops': '#f58bc0', // Operate
  'performance': '#f58bc0', // Operate
}
