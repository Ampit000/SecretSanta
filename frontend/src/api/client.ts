import { ApolloClient, HttpLink, InMemoryCache, Observable, from } from '@apollo/client/core'
import { onError } from '@apollo/client/link/error'
import { setContext } from '@apollo/client/link/context'
import { print } from 'graphql'
import { REFRESH_TOKEN } from './operations'
import { createRefreshCoordinator } from './refreshCoordinator'

const fallbackHttpUrl = 'http://localhost:8000/graphql'

export const graphqlHttpUrl =
  import.meta.env.VITE_GRAPHQL_URL?.trim() || fallbackHttpUrl

const configuredWsUrl = import.meta.env.VITE_GRAPHQL_WS_URL?.trim()
export const graphqlWsUrl =
  configuredWsUrl || graphqlHttpUrl.replace(/^http:/i, 'ws:').replace(/^https:/i, 'wss:')

const authLink = setContext((_, { headers }) => {
  let token: string | null = null
  try {
    token = window.localStorage.getItem('access_token')
  } catch {
    // Requests can still be made without persisted auth in restricted browser contexts.
  }

  return {
    headers: {
      ...headers,
      ...(token ? { Authorization: `Bearer ${token}` } : {})
    }
  }
})

const refreshCoordinator = createRefreshCoordinator<string>()

function clearSession() {
  try {
    window.localStorage.clear()
  } catch {
    // The unauthorized event still returns the app to the auth screen.
  }
  window.dispatchEvent(new Event('auth:unauthorized'))
}

function isUnauthorized(networkError: unknown, graphQLErrors: readonly { extensions?: Record<string, unknown> }[] = []) {
  const status = networkError && typeof networkError === 'object'
    ? ('statusCode' in networkError ? networkError.statusCode : 'status' in networkError ? networkError.status : undefined)
    : undefined
  return status === 401 || graphQLErrors.some((error) => error.extensions?.code === 'TOKEN_EXPIRED')
}

async function requestNewTokens() {
  const refreshToken = window.localStorage.getItem('refresh_token')
  if (!refreshToken) throw new Error('Refresh token is missing.')

  const response = await fetch(graphqlHttpUrl, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      query: print(REFRESH_TOKEN),
      variables: { refreshToken }
    })
  })
  if (!response.ok) throw new Error(`Refresh request failed with status ${response.status}.`)

  const payload = await response.json()
  const result = payload?.data?.refreshToken
  if (payload?.errors?.length || !result?.success || !result.accessToken) {
    throw new Error(result?.message || 'Refresh token is no longer valid.')
  }

  window.localStorage.setItem('access_token', result.accessToken)
  if (result.refreshToken) window.localStorage.setItem('refresh_token', result.refreshToken)
  return result.accessToken as string
}

const unauthorizedLink = onError(({ networkError, graphQLErrors, operation, forward }) => {
  if (!isUnauthorized(networkError, graphQLErrors) || operation.operationName === 'RefreshToken') return

  return new Observable((observer) => {
    let retrySubscription: { unsubscribe: () => void } | undefined
    let cancelled = false
    const headers = operation.getContext().headers as Record<string, string> | undefined
    const sentAuthorization = headers?.Authorization
    let currentAccessToken: string | null = null
    try {
      currentAccessToken = window.localStorage.getItem('access_token')
    } catch {
      // The refresh request below will report a session failure if storage is unavailable.
    }
    const refresh = currentAccessToken && sentAuthorization && sentAuthorization !== `Bearer ${currentAccessToken}`
      ? Promise.resolve(currentAccessToken)
      : refreshCoordinator.run(requestNewTokens)

    refresh.then(
      () => {
        if (cancelled) return
        retrySubscription = forward(operation).subscribe(observer)
      },
      () => {
        if (cancelled) return
        clearSession()
        observer.error(new Error('Сессия завершилась. Войдите снова.'))
      }
    )

    return () => {
      cancelled = true
      retrySubscription?.unsubscribe()
    }
  })
})

const httpLink = new HttpLink({ uri: graphqlHttpUrl })

export const apolloClient = new ApolloClient({
  link: from([unauthorizedLink, authLink, httpLink]),
  cache: new InMemoryCache()
})
