export function createRefreshCoordinator<T>() {
  let pendingRefresh: Promise<T> | null = null

  return {
    run(refresh: () => Promise<T>): Promise<T> {
      if (!pendingRefresh) {
        pendingRefresh = Promise.resolve()
          .then(refresh)
          .finally(() => {
            pendingRefresh = null
          })
      }

      return pendingRefresh
    }
  }
}
