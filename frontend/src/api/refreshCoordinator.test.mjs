import { test } from 'node:test'
import assert from 'node:assert/strict'
import { createRefreshCoordinator } from './refreshCoordinator.ts'

test('concurrent refresh callers share one refresh and can refresh again after completion', async () => {
  const coordinator = createRefreshCoordinator()
  let refreshCalls = 0
  let completeRefresh
  const refresh = () => {
    refreshCalls += 1
    return new Promise((resolve) => {
      completeRefresh = resolve
    })
  }

  const first = coordinator.run(refresh)
  const second = coordinator.run(refresh)

  await Promise.resolve()
  assert.equal(refreshCalls, 1)
  completeRefresh('access-token')
  assert.deepEqual(await Promise.all([first, second]), ['access-token', 'access-token'])

  assert.equal(await coordinator.run(async () => 'next-access-token'), 'next-access-token')
  assert.equal(refreshCalls, 1)
})
