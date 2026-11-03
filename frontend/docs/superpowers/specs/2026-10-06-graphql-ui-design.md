# Secret Santa GraphQL frontend design

## Goal and constraints

Use the existing Vue 3/Vite frontend to provide Keycloak-backed registration and login, authenticated GraphQL requests, and Query/Mutation/Subscription tabs. Preserve the existing winter-green dashboard, cards, typography, and responsive layout. All changes stay inside `frontend/`; `MainBackendFastapi/` is read-only.

The current backend schema exposes:

- `UserType { id: Int!, name: String! }`
- `AuthResult { success: Boolean!, message: String!, accessToken: String, refreshToken: String }`
- `UserRegisterInput { username: String!, password: String!, email: String }`
- `UserLoginInput { username: String!, password: String! }`
- Queries `me`, `getUsers`, and `getUser(userId: Int!)`
- Mutations `registerUser(input: UserRegisterInput!)` and `loginUser(input: UserLoginInput!)`
- No `Subscription` root or `roomActivity` field

Strawberry exposes camel-cased GraphQL names. Request fields exactly as written above.

## Authentication and session

Use the current login/registration screen and its existing visual style. Registration collects username and password plus optional email; when omitted, send `<username>@example.com`. Login collects username/password. Both call the backend GraphQL mutations and display the returned message. On success with an access token, store it at `localStorage.access_token`, keep the username for the header, and open the app on Mutation. If the backend reports success but returns no token, keep the auth screen and ask the user to log in manually.

The Apollo HTTP link adds `Authorization: Bearer <access_token>` to authenticated requests. An HTTP 401 clears session values and returns the app to the auth screen. Logout clears localStorage and session state.

## GraphQL workspace

Keep the three existing top-level tabs and their design.

- **Query:** request `me` and `getUsers { id name }`, support refresh, and show loading, error, empty, and card states. Retain the user-by-ID lookup through `getUser(userId: Int!)`.
- **Mutation:** register a user with `registerUser(input: UserRegisterInput!)`, displaying `success`/`message`, handling validation/errors, and clearing fields after success.
- **Subscription:** probe `graphql-transport-ws` status. Since the schema has no subscription root, provide a visibly labeled local demo feed with synthetic events; never imply they came from the server. Explain the schema limitation.

## Frontend structure and data flow

Keep the implementation modular under `src/api/` for the Apollo client and shared operations, `src/components/Auth/` for auth, and `src/components/Tabs/` for the three workspace panels. Configure `VITE_GRAPHQL_URL` with fallback `http://localhost:8000/graphql`, and `VITE_GRAPHQL_WS_URL` with a ws/wss URL derived from the HTTP URL by default.

## Visual and interaction design

Retain the current winter palette, typography, auth composition, dashboard spacing, card surfaces, tab selection treatment, and mobile breakpoints. Add only the field and live-feed styling needed by the updated features. Keep keyboard focus indicators and accessible status/error announcements.

## Verification

Run `npm run build` from `frontend/`. Do not edit or create files in `MainBackendFastapi/`. The demo feed is synthetic because the schema has no GraphQL subscriptions.
