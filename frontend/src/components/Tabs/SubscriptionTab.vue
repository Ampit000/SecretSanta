<template>
  <div class="panel-content subscription-layout">
    <div class="subscription-intro">
      <p class="eyebrow">03 · REAL-TIME</p>
      <h2>События комнаты</h2>
      <p class="muted">История сохраняется на сервере, а новые события появляются сразу после изменений.</p>
    </div>

    <section class="connection-card">
      <div class="connection-heading"><div class="connection-glyph" aria-hidden="true">⌁</div><div><p class="eyebrow">GRAPHQL-TRANSPORT-WS</p><h3>Статус комнаты</h3></div></div>
      <div class="room-activity-status"><span class="room-status">{{ statusLabel }}</span><span v-if="selectedRoomId !== null" class="connection-status" :class="`connection-${status}`"><span class="connection-dot" :class="{ pulsing: status === 'connecting' }"></span><strong>{{ connectionLabel }}</strong></span></div>
      <p v-if="errorMessage" class="notice notice-error" role="alert">{{ errorMessage }}</p>
      <button v-if="selectedRoomId !== null && status === 'disconnected'" class="button button-secondary retry-button" type="button" @click="connect">Подключиться снова</button>
      <p v-if="selectedRoomId === null" class="muted">Выберите комнату во вкладке Mutation.</p>
    </section>

    <section class="activity-card" aria-labelledby="activity-title">
      <div class="activity-heading"><div><p class="eyebrow">ИСТОРИЯ КОМНАТЫ</p><h3 id="activity-title">События участников</h3></div><span class="activity-count">{{ events.length }} событий</span></div>
      <div v-if="selectedRoomId === null" class="empty-state"><h3>Комната не выбрана</h3><p>Сначала выберите комнату, чтобы загрузить её историю.</p></div>
      <div v-else-if="historyLoading && !events.length" class="loading-state" role="status"><span class="loading-orb" aria-hidden="true"></span><span>Загружаем историю…</span></div>
      <p v-else-if="!events.length" class="muted">Событий пока нет.</p>
      <ol v-else class="activity-feed" aria-live="polite" aria-relevant="additions">
        <li v-for="event in events" :key="event.id" class="activity-event">
          <span class="event-marker" aria-hidden="true"></span>
          <time :datetime="event.createdAt">{{ formatDate(event.createdAt) }}</time>
          <span class="event-type">{{ eventLabel(event.eventType) }}</span>
          <span class="event-message">{{ event.message }}</span>
        </li>
      </ol>
    </section>
  </div>
</template>

<script setup>
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import { print } from 'graphql'
import { useApolloClient } from '@vue/apollo-composable'
import { GET_ROOM_ACTIVITY, ROOM_ACTIVITY_SUBSCRIPTION } from '../../api/operations'
import { graphqlWsUrl } from '../../api/client'

const props = defineProps({
  selectedRoomId: { type: Number, default: null },
  selectedRoomStatus: { type: String, default: '' }
})
const emit = defineEmits(['room-status-updated'])
const { resolveClient } = useApolloClient()
const client = resolveClient()
const status = ref('disconnected')
const errorMessage = ref('')
const historyLoading = ref(false)
const events = ref([])
const statusLabel = computed(() => ({ Waiting: 'Ожидает начала', Started: 'Тайный Санта начался', Completed: 'Мероприятие завершено' }[props.selectedRoomStatus] || props.selectedRoomStatus || 'Комната не выбрана'))
const connectionLabel = computed(() => ({ connecting: 'Подключение…', connected: 'Подписка активна', disconnected: 'Нет соединения' }[status.value]))
let socket = null
let requestId = 0
let historyPromise = null

function errorText(error) {
  return error?.graphQLErrors?.[0]?.message || error?.networkError?.message || error?.message || 'Не удалось загрузить события комнаты.'
}

function formatDate(value) {
  const date = new Date(value)
  return Number.isNaN(date.valueOf()) ? value : new Intl.DateTimeFormat('ru-RU', { dateStyle: 'medium', timeStyle: 'short' }).format(date)
}

function eventLabel(type) {
  return ({ ROOM_CREATED: 'Комната создана', USER_JOINED: 'Вход участника', ROOM_STARTED: 'Старт', ROOM_COMPLETED: 'Завершение' }[type] || type)
}

function mergeEvents(list) {
  const byId = new Map(events.value.map((event) => [String(event.id), event]))
  for (const event of list || []) byId.set(String(event.id), event)
  events.value = [...byId.values()].sort((a, b) => new Date(a.createdAt) - new Date(b.createdAt) || Number(a.id) - Number(b.id))
}

function closeSocket() {
  const previous = socket
  socket = null
  previous?.close(1000, 'Комната изменена')
}

async function loadHistory(id, turn) {
  historyLoading.value = true
  historyPromise = client.query({ query: GET_ROOM_ACTIVITY, variables: { roomId: id }, fetchPolicy: 'network-only' })
    .then(({ data }) => {
      if (turn !== requestId) return
      const history = data?.getRoomActivity || []
      mergeEvents(history)
      const latest = history.at(-1)
      if (latest?.roomStatus) emit('room-status-updated', latest.roomStatus)
    })
    .catch((error) => { if (turn === requestId) errorMessage.value = errorText(error) })
    .finally(() => { if (turn === requestId) { historyLoading.value = false; historyPromise = null } })
  await historyPromise
}

function connect() {
  const id = props.selectedRoomId
  const turn = ++requestId
  closeSocket()
  events.value = []
  errorMessage.value = ''
  historyLoading.value = false
  if (id === null) { status.value = 'disconnected'; return }
  let token = ''
  try { token = window.localStorage.getItem('access_token') || '' } catch { /* Покажем ошибку подключения, если токен недоступен. */ }
  if (!token) { status.value = 'disconnected'; errorMessage.value = 'Войдите в аккаунт, чтобы получать события комнаты.'; return }

  status.value = 'connecting'
  try {
    const current = new WebSocket(graphqlWsUrl, 'graphql-transport-ws')
    socket = current
    current.onopen = () => {
      if (socket !== current) return
      current.send(JSON.stringify({ type: 'connection_init', payload: { Authorization: `Bearer ${token}` } }))
    }
    current.onmessage = (message) => {
      if (socket !== current || turn !== requestId) return
      let payload
      try { payload = JSON.parse(message.data) } catch {
        errorMessage.value = 'Сервер прислал некорректный ответ WebSocket.'; current.close(); return
      }
      if (payload.type === 'connection_ack') {
        status.value = 'connected'
        current.send(JSON.stringify({
          id: 'room-activity', type: 'subscribe',
          payload: { query: print(ROOM_ACTIVITY_SUBSCRIPTION), variables: { roomId: id } }
        }))
        void loadHistory(id, turn)
      } else if (payload.type === 'next') {
        const event = payload.payload?.data?.roomActivity
        if (event) {
          if (historyPromise) historyPromise.then(() => mergeEvents([event]))
          else mergeEvents([event])
          emit('room-status-updated', event.roomStatus)
        }
      } else if (payload.type === 'error' || payload.type === 'connection_error') {
        const detail = Array.isArray(payload.payload) ? payload.payload[0]?.message : payload.payload?.message
        errorMessage.value = detail || 'Сервер отклонил подписку на комнату.'
        status.value = 'disconnected'
      } else if (payload.type === 'ping') {
        current.send(JSON.stringify({ type: 'pong', ...(payload.payload ? { payload: payload.payload } : {}) }))
      }
    }
    current.onerror = () => {
      if (socket !== current) return
      status.value = 'disconnected'; errorMessage.value = 'Не удалось установить соединение с лентой событий.'
    }
    current.onclose = (event) => {
      if (socket !== current) return
      socket = null; status.value = 'disconnected'
      if (event.reason && !errorMessage.value) errorMessage.value = event.reason
    }
  } catch (error) { status.value = 'disconnected'; errorMessage.value = errorText(error) }
}

watch(() => props.selectedRoomId, connect, { immediate: true })
onBeforeUnmount(() => { requestId += 1; closeSocket() })
</script>
