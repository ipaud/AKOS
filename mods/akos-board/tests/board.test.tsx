import { expect, test } from 'claude-code/testing'

const BAND = {
  plugin: 'akos-board',
  component: 'AbovePrompt',
  requestId: 'above-prompt',
  props: {
    hasSurvey: false, isCollapsed: false, isWorking: false, maxRows: 12, bodyColumns: 60,
    scroll: { offset: 0, bodyRows: 12 }, view: {},
  },
} as const

test('packs that are read light up, on every surface', async ($, on) => {
  on('tool.call', () => ({ result: {} }))
  await $.tool.call({ tool: 'Read', file_path: '/x/AKOS/packs/backend/rest/pack.md' })
  await $.tool.call({ tool: 'Read', file_path: '/x/app/packs/not/a-pack.md' })
  await $.tool.call({ tool: 'Bash', command: 'akos board --line backend/rest security/owasp-api-top-10' })

  for (const surface of ['terminal', 'desktop', 'vscode', 'mobile'] as const) {
    const ui = await $.ui.mount({ ...BAND, surface })
    expect(await ui.find({ type: 'Text', text: /2 of 64 packs/ })).toBeDefined()
    if (surface === 'terminal') expect((await ui.findAll({ type: 'Text', text: /^■$/ })).length).toBe(64)
    await ui.unmount()
  }
})

test('a failed read lights nothing, and Hide removes the band', async ($, on) => {
  on('tool.call', () => ({ result: {}, isError: true }))
  await $.tool.call({ tool: 'Read', file_path: '/x/AKOS/packs/backend/rest/pack.md' })
  const ui = await $.ui.mount({ ...BAND, surface: 'vscode' })
  expect(await ui.find({ type: 'Text', text: /AKOS · 64 packs/ })).toBeDefined()
  await ui.press({ key: 'hide' })
  expect(await ui.find({ type: 'Text', text: /AKOS/ })).toBeUndefined()
  await ui.unmount()
})
