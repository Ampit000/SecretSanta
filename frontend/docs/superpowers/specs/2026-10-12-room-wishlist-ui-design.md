# Secret Santa rooms and wishlists UI design

## Goal and constraints

Replace the user-registration demo in the Mutation tab with room and wishlist workflows, and make the Query tab show data for the currently selected room. Preserve the existing Vue 3 application, visual style, and responsive behavior. All product changes stay inside `frontend/`; the backend remains read-only and may implement the supplied GraphQL contract later.

The Mutation tab's old `registerUser` form is removed. Account registration in the separate authentication screen remains available.

## GraphQL contract

Use the future schema provided for this work:

- `RoomType { id, name, status }`
- `GiftType { id, name, url }`
- `UserType { id, name, wishlist: [GiftType!]! }`
- `getRooms { id name status }`
- `getRoomUsers(roomId: Int!) { id name }`
- `myRecipient(roomId: Int!) { id name wishlist { id name url } }`
- `createRoom(input: RoomCreateInput!) { id name status }`
- `addGift(input: AddGiftInput!) { id name url }`

`AddGiftInput` contains `name` and optional `url`; the UI labels the second field as a link or description and sends its value as `url`. Do not send a user ID; the server derives the current user from the Bearer token.

## State and component design

`App.vue` owns `selectedRoomId` and `selectedRoomStatus`. `MutationTab` receives the selection and emits room-selection and room-created events. This state survives tab switches because the tab content may unmount. `QueryTab` receives the same selection and reacts to changes.

The Mutation tab uses focused Vue components under `src/components/Tabs/Mutation/`:

- `UserWishlistForm.vue` submits `addGift`, validates the gift name, and shows loading, success, and error states.
- `RoomsList.vue` loads `getRooms`, renders the room list and empty state, and emits the selected room. Refresh after room creation; update the selected room and status from the created/refetched room.
- `CreateRoomModal.vue` collects a room name and submits `createRoom`; on success it emits the returned room to its parent.

The Mutation layout places the wishlist form on the left and the rooms area on the right. The room heading and create-room action share a row above the list. Selecting a room updates the root state.

The Query tab removes the global `getUsers` list and unrelated arbitrary-ID lookup. It loads `getRoomUsers` only for the selected room. If there is no selection, show an instruction to select a room. If the result is empty, show a room-specific empty state. The existing current-user `me` query is not needed by this view and is removed from it.

When `selectedRoomStatus === "Started"`, Query also requests `myRecipient` and renders a dedicated `MyRecipientCard.vue` with the recipient name and every wishlist gift, including URL/description text. At every other status the recipient query and card stay hidden. Changing rooms clears stale room data before loading the new result.

## Loading and error behavior

Every query and mutation has an explicit loading state and inline error message using the existing `loading-state`, `notice`, and button classes where appropriate. Empty room and participant lists have explicit empty states. Network or schema errors are displayed without crashing the tabs; the UI does not invent server data. The same UI therefore remains reviewable before the backend exposes the future fields.

## Visual and accessibility behavior

Keep existing winter-green colors, typography, borders, card treatments, buttons, focus states, and mobile breakpoints. Add only the room grid, wishlist, recipient, and modal styles needed for the layout. Use semantic headings, labels, modal dismissal controls, and `role="status"`/`role="alert"` for asynchronous feedback.

## Verification

Run the frontend production build and Vue type-check from `frontend/`. Do not add or run tests unless the user requests them. Review the final changed-file list to ensure every edit is under `frontend/`.
