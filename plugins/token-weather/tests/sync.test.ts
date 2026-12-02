import { test, expect } from 'claude-code/testing'

const TURN = { answer: '', durationMs: 1, isAborted: false, reason: 'answer' } as const

const wait = () => new Promise(resolve => setTimeout(resolve, 50))

test('crossing 325k runs /agentic-sessions:sync once, and again after a compaction re-crosses', async ($, on) => {
  const readings = [300_000, 330_000, 360_000, 40_000, 326_000]
  const runs: string[] = []
  on('session.usage', () => ({
    value: { startedAt: 0, context: { tokens: readings.shift(), window: 1_000_000 }, rateLimits: [] },
  }))
  on('turn.complete', () => ({ text: '' }))
  on('clock.after', () => ({ value: undefined }))
  on('ui.toast', () => ({ value: undefined }))
  on('command.run', (_$, e) => {
    runs.push(e.command)
    return { text: '' }
  })

  for (const turnId of ['t1', 't2', 't3', 't4', 't5']) {
    await $.turn.complete({ ...TURN, turnId })
    await wait()
    if (turnId === 't1') expect(runs).toEqual([])
    if (turnId === 't3') expect(runs).toEqual(['agentic-sessions:sync'])
  }
  expect(runs).toEqual(['agentic-sessions:sync', 'agentic-sessions:sync'])
})

test("a subagent's turn never starts a sync", async ($, on) => {
  const runs: string[] = []
  on('session.usage', () => ({
    value: { startedAt: 0, context: { tokens: 500_000, window: 1_000_000 }, rateLimits: [] },
  }))
  on('turn.complete', () => ({ text: '' }))
  on('clock.after', () => ({ value: undefined }))
  on('ui.toast', () => ({ value: undefined }))
  on('command.run', (_$, e) => {
    runs.push(e.command)
    return { text: '' }
  })

  await $.turn.complete({ ...TURN, turnId: 't1', agentId: 'a1' })
  await wait()
  expect(runs).toEqual([])
})
