# Secret Santa Rooms and Wishlists Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax.

**Goal:** Replace the Mutation registration demo with room and wishlist workflows and make Query show members and recipient wishes for the selected room.

**Architecture:** `App.vue` owns the selected room ID and status across tab switches. Mutation child components fetch/create rooms and add gifts; Query reacts to root props and requests only selected-room data. Existing Vue/Apollo conventions and CSS tokens remain in use.

**Tech Stack:** Vue 3 SFCs, Apollo Client, GraphQL, existing CSS.

**Spec:** `frontend/docs/superpowers/specs/2026-10-12-room-wishlist-ui-design.md`

## Global Constraints

- All product changes stay inside `frontend/`.
- Use the future GraphQL contract in the spec; do not edit the backend.
- Preserve the existing winter-green visual style and responsive layout.
- Do not add or run tests unless requested; verify with Vue type-check and production build.

## Review Focus

- No selected room: Query shows a selection prompt and sends no room query (Task 3, inspect the empty-selection path).
- Room changes during a request: stale results from the previous room never replace the current room (Task 3, inspect request identity checks).
- Room status is not `Started`: recipient request and card are absent (Task 3, inspect status-gated path).
- Recipient has no gifts or a gift URL is plain text: card remains readable and renders the value safely (Task 3, inspect card states).
- GraphQL rejects a future field or network is unavailable: the owning block presents loading/error feedback and stays usable (Tasks 2–3, inspect error paths).

---

### Task 1: Define the rooms and wishlist GraphQL operations

**Files:**
- Modify: `frontend/src/api/operations.ts`

**Interfaces:**
- Produces `GET_ROOMS`, `GET_ROOM_USERS`, `GET_MY_RECIPIENT`, `CREATE_ROOM`, and `ADD_GIFT` for the components in later tasks.
- Keep `REGISTER_USER` and `LOGIN_USER` for the authentication screen; remove the obsolete Mutation-only registration operation and Query-only `GET_ME`, `GET_USERS`, and `GET_USER` exports when no longer referenced.
- `GET_ROOM_USERS` and `GET_MY_RECIPIENT` accept `{ roomId: number }`.
- `CREATE_ROOM` accepts `{ input: { name: string } }` and returns `{ id, name, status }`.
- `ADD_GIFT` accepts `{ input: { name: string, url?: string | null } }` and returns `{ id, name, url }`.

- [x] Add `GET_ROOMS` selecting `id`, `name`, and `status`.
- [x] Add room-scoped participant and recipient queries; the recipient selects `wishlist { id name url }`.
- [x] Add `CREATE_ROOM` with `RoomCreateInput!` and `ADD_GIFT` with `AddGiftInput!`, selecting the fields defined in the spec.
- [x] Remove the obsolete tab-only operation exports while retaining auth operations still used by `AuthPanel.vue`.
- [x] Confirm each operation's root field, type name, argument, and selection set matches the approved future contract.

### Task 2: Implement the Mutation tab workflows

**Files:**
- Modify: `frontend/src/components/Tabs/MutationTab.vue`
- Create: `frontend/src/components/Tabs/Mutation/UserWishlistForm.vue`
- Create: `frontend/src/components/Tabs/Mutation/RoomsList.vue`
- Create: `frontend/src/components/Tabs/Mutation/CreateRoomModal.vue`

**Interfaces:**
- `MutationTab` accepts `selectedRoomId` and emits `room-selected(room | null)` and `room-created(room)`.
- `RoomsList` accepts `selectedRoomId`, emits `room-selected(room)`, and exposes `refresh(): Promise<void>`.
- `CreateRoomModal` emits `created(room)` after a successful `CREATE_ROOM` mutation.
- `UserWishlistForm` submits only `name` and optional `url`; it does not receive or send a user ID.

- [x] Replace the registration panel with a two-column wishlist/rooms layout; retain the existing design classes for cards, forms, buttons, notices, and empty states.
- [x] Implement `UserWishlistForm`: trim/require the gift name, label the optional `url` field “Ссылка или описание”, call `ADD_GIFT`, and render loading, success, and error states.
- [x] Implement `RoomsList`: call `GET_ROOMS` on mount, render loading/error/empty/list states, use `Комнат пока нет` for an empty result, mark the selected room, and emit room changes.
- [x] Keep the room heading and “Создать комнату” action together above the central room list.
- [x] Implement `CreateRoomModal`: open from “Создать комнату”, validate a trimmed name, call `CREATE_ROOM`, prevent duplicate submission, expose errors, and emit the returned room on success.
- [x] After creation, refresh the room list and select the returned room so its ID/status reach `App.vue`.
- [x] When a room refresh returns, update the root status for the still-selected room; clear the selection if a successful refresh shows that room no longer exists. Ignore results from older overlapping list requests.

### Task 3: Share room selection and make Query contextual

**Files:**
- Modify: `frontend/src/App.vue`
- Modify: `frontend/src/components/Tabs/QueryTab.vue`
- Create: `frontend/src/components/Tabs/MyRecipientCard.vue`

**Interfaces:**
- `App.vue` owns `selectedRoomId: number | null` and `selectedRoomStatus: string` and passes them to either workspace tab.
- `QueryTab` accepts those props and requests `GET_ROOM_USERS` for the selected ID only.
- `MyRecipientCard` accepts a recipient object with `{ id, name, wishlist: [{ id, name, url }] }`.

- [x] Add root room selection/status state and wire Mutation room-selection/creation events to update it; state must survive tab switches.
- [x] Remove Query's `GET_USERS` list and arbitrary `GET_USER` lookup; show a prompt when no room is selected.
- [x] Watch selected-room props, clear old room data immediately, and fetch `GET_ROOM_USERS` with `fetchPolicy: 'network-only'` for each selection.
- [x] Ignore responses for an older room request; show participant loading, error, empty, and card states.
- [x] Query `GET_MY_RECIPIENT` only when a room is selected and its status is exactly `Started`; hide and clear the recipient block for every other status.
- [x] Render recipient name and every wishlist entry. Render valid HTTP(S) URLs as safe links and other URL/description values as text.
- [x] If `myRecipient` returns `null`, show a room-specific “not assigned yet” state inside the Started-state area.
- [x] Keep request failures visible in the relevant panel; do not substitute mock participants, rooms, or recipients.

### Task 4: Add focused responsive styles and verify the frontend

**Files:**
- Modify: `frontend/src/assets/main.css`

**Interfaces:**
- New class names are limited to the rooms layout, room selection, wishlist/gift list, recipient emphasis, and modal presentation.
- Existing shared styles continue to own typography, colors, buttons, form controls, notices, and breakpoints.

- [x] Add styles for the two-column Mutation layout, selectable room cards, wishlist entries, recipient card, and modal; collapse the layout at the existing mobile breakpoint.
- [x] Check labels, modal controls, focus visibility, and `role="status"`/`role="alert"` states in the new components.
- [x] Run `npm run type-check` from `frontend/` and resolve reported frontend type errors.
- [x] Run `npm run build-only` from `frontend/` and resolve production build errors.
- [x] Review changed paths and confirm every product file is under `frontend/`.
