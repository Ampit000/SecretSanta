# Secret Santa GraphQL UI Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the invalid demo with a Vue frontend that matches the backend's user-only GraphQL schema and provides local registration/login plus Query, Mutation, and Subscription tabs.

**Architecture:** `App.vue` owns session persistence and active-tab state. Focused auth and workspace components handle their respective forms and operations through the shared Apollo client. The client uses the configurable HTTP endpoint; the Subscription screen accurately states that the server has no subscription root.

**Tech Stack:** Vue 3, Vite, Apollo Client, GraphQL, native browser WebSocket.

**Spec:** `frontend/docs/superpowers/specs/2026-10-06-graphql-ui-design.md`

## Global Constraints

- All created and modified files stay inside `frontend/`.
- `MainBackendFastapi/` is read-only.
- Use only `get_users`, `get_user(user_id)`, and `create_user(input: UserInput { name })` with `UserType { id, name }`.
- Login stores an exact-name match as local identity; it does not authenticate credentials.
- Do not fabricate subscription events; the backend has no `Subscription` root.

## Review Focus

- A registration or login name containing only whitespace must not be submitted or accepted; AuthPanel trims and validates names.
- A GraphQL/network error during registration, login, query, or mutation must remain visible and must not create a false session or success state; each owning panel renders operation errors.
- Malformed or stale localStorage content must not crash the app; App validates and removes invalid saved identity.
- A missing lookup result must be represented as an empty/not-found state; QueryPanel handles null from `get_user`.
- A WebSocket endpoint being reachable must not imply that GraphQL subscriptions work; SubscriptionPanel states that the schema has no subscription root.

---

### Task 1: Configure the shared GraphQL client

**Files:**
- Create: `frontend/src/apollo.ts`
- Modify: `frontend/src/main.ts`
- Modify: `frontend/env.d.ts`

**Interfaces:**
- Produces an exported Apollo client for the existing Vue Apollo provider.
- Uses `VITE_GRAPHQL_URL` or `http://localhost:8000/graphql`.
- Exports a WebSocket URL using `VITE_GRAPHQL_WS_URL` or a ws/wss URL derived from the HTTP endpoint.
- Provides the Apollo client in the active Vue entrypoint (`src/main.ts`).

- [x] Read the endpoint from `import.meta.env.VITE_GRAPHQL_URL` with the specified fallback; derive `ws:`/`wss:` from that endpoint unless `VITE_GRAPHQL_WS_URL` is set.
- [x] Confirm only HTTP Query/Mutation operations use this endpoint and retain the export consumed by `src/main.js`.
- [x] Run the frontend production build/type-check after integration.

Ruling during execution: the original plan referenced `apollo.js`; type-check showed that importing it from the active TypeScript entrypoint had no declarations, so it is now `apollo.ts` with inferred Apollo types.

### Task 2: Implement registration, login, and local session state

**Files:**
- Create: `frontend/src/components/AuthPanel.vue`
- Modify: `frontend/src/App.vue`

**Interfaces:**
- `AuthPanel` emits `authenticated` with `{ id: number, name: string }` after successful registration or name lookup.
- `App.vue` validates persisted identity, saves/removes it in localStorage, and selects Mutation after registration.

- [x] Add exact-schema `GET_USERS` and `CREATE_USER` operations; validate trimmed names and render loading, success, empty-match, and error states.
- [x] Registration calls `createUser(input: { name })`; login calls `getUsers` and accepts an exact trimmed-name match only.
- [x] In App, validate loaded localStorage values as positive numeric `id` and non-empty string `name`; discard malformed values and provide sign out.
- [x] Mount AuthPanel when no session exists and route successful registration to the Mutation tab.
- [x] Run the frontend production build/type-check.

### Task 3: Implement the Query and Mutation workspace

**Files:**
- Create: `frontend/src/components/QueryPanel.vue`
- Create: `frontend/src/components/MutationPanel.vue`
- Modify: `frontend/src/App.vue`

**Interfaces:**
- `QueryPanel` reads all users and looks up a user by numeric ID.
- `MutationPanel` creates a user and displays the returned `UserType`.
- App renders these panels under the Query and Mutation tabs.

- [x] Implement `getUsers { id name }` with loading, empty, error, and user-card states.
- [x] Implement `getUser(userId: Int!)` with numeric input validation and explicit not-found state for null.
- [x] Implement `createUser(input: UserInput!) { id name }` with non-empty trimmed-name validation and result/error states.
- [x] Add a three-button tab bar and render the panels according to the selected tab.
- [x] Run the frontend production build/type-check.

### Task 4: Add the honest Subscription state and responsive styling

**Files:**
- Create: `frontend/src/components/SubscriptionPanel.vue`
- Modify: `frontend/src/App.vue`
- Modify: `frontend/index.html`
- Modify: `frontend/src/assets/main.css`
- Modify: `frontend/src/assets/base.css`

**Interfaces:**
- SubscriptionPanel probes the GraphQL WebSocket protocol handshake and presents its actual Connected/Disconnected state separately from subscription availability; the backend schema limitation is explicit and no fake events are shown.
- Shared styles define the responsive dashboard, forms, tabs, cards, and accessible status treatments.

- [x] In SubscriptionPanel, open a native `WebSocket` using the `graphql-transport-ws` subprotocol while the tab is active; send `connection_init`, process `connection_ack`/`connection_error` and ping/pong, show actual Connected/Disconnected status, and close the socket when leaving/unmounting the panel.
- [x] State clearly that the backend schema has no Subscription root, so events cannot be received; do not issue invented subscription fields or create a fake live feed.
- [x] Replace starter-template global layout and colors with a responsive dashboard, visible focus styles, and distinct loading/success/error/empty status treatments.
- [x] Set the document language and title to Russian/Secret Santa workspace metadata.
- [x] Check the final diff stays inside `frontend/` and run `npm run build` from `frontend/`.
