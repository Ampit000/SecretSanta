# SDD ledger — plan: frontend/docs/superpowers/plans/2026-10-06-graphql-ui.md

Workspace note: this checkout has no usable Git repository metadata; keep every work artifact inside `frontend/` per the user's constraint.

Pre-flight: Task 1 produces the HTTP client and derived WebSocket URL consumed by Tasks 2–4; implementation will keep those exports stable. Task 2 produces authenticated session and active-tab state consumed by Task 3; components will communicate through explicit events and props. Task 3 produces three-tab workspace slots consumed by Task 4; `SubscriptionPanel` will mount only when selected so its transport lifecycle follows the active tab.

Ruling: No test files or test commands — the developer instruction prohibits adding or running tests unless the user asks; verification will use the requested production build/type-check.

Ruling: `graphql-ws` is an absent optional peer dependency, so SubscriptionPanel uses the browser's native WebSocket with the `graphql-transport-ws` handshake and heartbeat handling — this avoids installing a dependency and still reports actual protocol acknowledgment without sending an invalid subscription operation — cost if wrong: future protocol features beyond handshake/heartbeat would need implementation or a dedicated client.

Ruling: `index.html` loads `src/main.ts`, which did not provide Apollo even though unused `src/main.js` did; wire the provider into `main.ts` and add the missing Vue SFC ambient declaration — this follows the actual application entrypoint and makes the existing type-check understand `.vue` imports — cost if wrong: a duplicate declaration/provider may be unnecessary but is limited to frontend startup/type metadata.

Ruling: Type-check then showed JavaScript imports are not typed in this TypeScript project; convert the small Apollo module to `src/apollo.ts` without changing its exports — cost if wrong: the alternate JavaScript entrypoint now imports TypeScript through Vite, which is already supported by the build tool.

Task 1: complete — HTTP endpoint uses `VITE_GRAPHQL_URL` with fallback, WebSocket endpoint uses `VITE_GRAPHQL_WS_URL` or derives ws/wss, and the active Vue entrypoint provides Apollo.
Task 2: complete — registration uses `createUser`, login matches a unique exact name from `getUsers`, and local session survives reload with validation.
Task 3: complete — Query and Mutation panels use the verified schema fields and expose loading, empty, success, validation, and error states.
Task 4: complete — responsive three-tab UI and metadata are in place; the Subscription panel reports acknowledged transport state separately from unavailable schema subscriptions.

Verification: `npm run type-check` → exit 0; `npm run build-only` → exit 0 (Vite built 265 modules); `npm run build` → exit 0. No tests were added or run per instruction.

Final review: self-review (subagent delegation is not permitted in this task); compared each approved requirement against the implemented components and verified exact GraphQL names/variables and the no-subscription limitation. No critical or important findings; no minor deferrals.

## Follow-up — 2026-10-09 user specification

The user supplied a newer GraphQL specification and asked to preserve the current design. It supersedes the earlier name-only auth decisions. The read-only backend schema now includes Keycloak `registerUser`, `loginUser`, `AuthResult`, `me`, and Bearer middleware; the backend still has no Subscription root.

Ruling: implement the requested local activity feed with clearly labeled synthetic events, while keeping the real WebSocket handshake status separate — the updated user specification explicitly asks for a demo fallback when the backend lacks subscriptions — cost if wrong: a user may mistake sample activity for server activity, mitigated by persistent `DEMO` labels and disclaimer.

Follow-up complete: added `src/api/client.ts` (Bearer header plus 401 session expiry) and `src/api/operations.ts`; moved auth and tabs into `src/components/Auth/` and `src/components/Tabs/`; added username/password/email auth, `me` query, authenticated registration mutation, and labeled demo activity feed. Updated design brief for the current schema and preserved the existing visual system.

Follow-up verification: `npm run type-check` → exit 0; `npm run build-only` → exit 0 (Vite built 268 modules). No tests were added or run.

## Follow-up — 2026-10-12 rooms and wishlist UI

Ruling: no isolated worktree or commit — the workspace `.git/` directory is empty and the user constrained all changes to `frontend/`; work in the existing checkout and keep source, plan, and design artifacts inside `frontend/` — cost if wrong: this work has no branch-level rollback or commit record.

Ruling: target the user's future GraphQL contract and show inline GraphQL/network errors instead of inventing room, participant, or gift data — the local backend schema does not yet expose `getRooms`, `addGift`, `RoomCreateInput`, or wishlist fields, and the user authorized frontend work against the future contract — cost if wrong: room and gift data flows cannot complete against the current backend until it adopts that contract.

Ruling: no test files or test commands — the developer instruction prohibits adding or running tests unless the user asks; use Vue type-check and production build for compile verification — cost if wrong: runtime behavior has no automated test coverage.

Task 1: complete — added `GET_ROOMS`, `GET_ROOM_USERS`, `GET_MY_RECIPIENT`, `CREATE_ROOM`, and `ADD_GIFT`; removed obsolete Query/Mutation-only operations while retaining login and registration for the auth screen.
Task 2: complete — replaced the Mutation registration demo with a wishlist form, room list, and accessible create-room dialog; room refresh updates or clears the shared selection.
Task 3: complete — `App.vue` owns selected room ID/status; Query fetches only selected-room members and only requests/renders the recipient when status is `Started`, including wishlist links and plain-text details.
Task 4: complete — added responsive styles matching the existing winter-green visual system.

Verification: `npm run type-check` → exit 0; `npm run build-only` → exit 0 (Vite built 273 modules). The obsolete `GET_ME`, `GET_USERS`, `GET_USER`, `REGISTER_USER_FROM_MUTATION`, `getUsers`, and `getUser` references are absent from the Query/Mutation components and operations module. No tests were added or run.

Final review: checked the approved requirements against the components and GraphQL operations; all source and documentation changes are under `frontend/`. No critical or important findings; no minor deferrals.

## Реализация процессов комнат Тайного Санты — 2026-11-03

Документы и текущие решения оформлены на русском: `docs/superpowers/specs/2026-11-03-secret-santa-room-workflows-design.md` и `docs/superpowers/plans/2026-11-03-secret-santa-room-workflows.md`.

- Задача 1: реализованы таблица `room_activities`, CRUD чтения журнала и publisher событий по комнатам; таблица создана при запуске backend.
- Задача 2: создание атомарно добавляет создателя и стартовое событие; вступление доступно только до начала и идемпотентно; добавлены защищённые запросы желаний, участников, назначений и журнала; старт/завершение доступны только создателю, старт требует двух участников и создаёт случайный цикл без самоназначений.
- Задача 3: добавлены корневая GraphQL-подписка `roomActivity` и bearer-аутентификация через `connection_init`; подписка проверяет членство, события публикуются после commit.
- Задача 4: frontend показывает мои подарки над участниками, раскрываемые желания каждого участника, явное вступление, управление жизненным циклом и назначения всем участникам после старта.
- Задача 5: удалены демо-события; вкладка Subscription загружает сохранённую историю, устанавливает live-подписку, объединяет события по ID и отображает статус комнаты.

Проверки: `python3` синтаксически скомпилировал все исходники без записи в существующий `__pycache__`; `npm run type-check` завершился успешно; `npm run build-only` завершился успешно (274 модуля); backend пересобран и запущен; GraphQL introspection показала `Subscription.roomActivity`, операции жизненного цикла и запросы журнала/назначений; анонимный `getRooms` отвечает пустым списком. Интерфейс открылся на `http://localhost:5174/` и показал экран входа без ошибок рендеринга.

Ограничение проверки: полноценный сценарий с двумя авторизованными аккаунтами, распределением назначений и доставкой WebSocket события не проходился, потому что доступные тестовые учётные данные не задействовались. Автотесты не добавлялись и не запускались.

## Одна комната на пользователя — 2026-11-03

Спецификация и план: `docs/superpowers/specs/2026-11-03-one-room-per-user-design.md` и `docs/superpowers/plans/2026-11-03-one-room-per-user.md` (оба на русском).

- Backend проверяет членство при создании и вступлении, блокируя строку пользователя до commit; повторное вступление в ту же комнату остаётся идемпотентным, включая параллельные запросы. CRUD-добавление участника использует ту же проверку.
- Frontend отключает создание комнаты и скрывает вступление в другие комнаты, если пользователь уже состоит в комнате; backend остаётся источником истины.
- В существующей базе обнаружены две учётные записи с несколькими членствами. Их записи не удалялись и не менялись; для них новые членства запрещены. Уникальный индекс не создавался, потому что для него пришлось бы удалить или выбрать старые связи.
- Проверки: синтаксис Python корректен; `npm run type-check` и `npm run build-only` успешны; backend пересобран и запущен; GraphQL отвечает. Автотесты не запускались.
