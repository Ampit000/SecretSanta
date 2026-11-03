<template>
  <div class="panel-content">
    <MyWishlistCard :gifts="myGifts" :loading="myGiftsLoading" :error-message="myGiftsError" />

    <div class="section-heading">
      <div>
        <p class="eyebrow">01 · READ</p>
        <h2>Участники комнаты</h2>
        <p class="muted">Выберите комнату, чтобы увидеть участников и их списки желаний.</p>
      </div>
      <div class="query-actions">
        <span v-if="selectedRoomId !== null" class="count-chip">{{ users.length }} участников</span>
        <button class="button button-secondary" type="button" :disabled="selectedRoomId === null || participantsLoading" @click="refreshData">
          <span v-if="participantsLoading" class="button-spinner" aria-hidden="true"></span>
          {{ participantsLoading ? 'Обновляем…' : 'Обновить' }}
        </button>
      </div>
    </div>

    <section v-if="selectedRoomId !== null" class="room-lifecycle-card">
      <div>
        <p class="eyebrow">СТАТУС КОМНАТЫ</p>
        <strong>{{ statusLabel }}</strong>
        <span v-if="users.length < 2 && selectedRoomStatus === 'Waiting'" class="muted"> · для старта нужны минимум два участника</span>
      </div>
      <div v-if="selectedRoomIsCreator" class="query-actions">
        <button v-if="selectedRoomStatus === 'Waiting'" class="button button-primary" type="button" :disabled="actionLoading" @click="changeLifecycle('start')">
          {{ actionLoading ? 'Запускаем…' : 'Начать Тайного Санту' }}
        </button>
        <button v-else-if="selectedRoomStatus === 'Started'" class="button button-secondary" type="button" :disabled="actionLoading" @click="changeLifecycle('complete')">
          {{ actionLoading ? 'Завершаем…' : 'Завершить мероприятие' }}
        </button>
      </div>
      <p v-if="actionError" class="notice notice-error" role="alert">{{ actionError }}</p>
    </section>

    <div class="group-query-layout" :class="{ 'group-query-with-recipient': ['Started', 'Completed'].includes(selectedRoomStatus) && selectedRoomId !== null }">
      <MyRecipientCard
        v-if="['Started', 'Completed'].includes(selectedRoomStatus) && selectedRoomId !== null"
        :recipient="recipient"
        :loading="recipientLoading"
        :error-message="recipientError"
      />

      <section class="participants-section" aria-label="Участники выбранной комнаты">
        <div v-if="selectedRoomId === null" class="empty-state">
          <span class="empty-icon" aria-hidden="true">✳</span>
          <h3>Сначала выберите комнату</h3>
          <p>Откройте вкладку Mutation и вступите в комнату или выберите ту, где вы уже участник.</p>
        </div>
        <p v-else-if="participantsError" class="notice notice-error" role="alert">{{ participantsError }}</p>
        <div v-else-if="participantsLoading && !users.length" class="loading-state" role="status">
          <span class="loading-orb" aria-hidden="true"></span><span>Загружаем участников комнаты…</span>
        </div>
        <div v-else-if="!participantsLoading && !users.length" class="empty-state">
          <span class="empty-icon" aria-hidden="true">☃</span><h3>В этой комнате пока нет участников</h3>
          <p>Когда участники присоединятся, они появятся здесь.</p>
        </div>
        <div v-else class="user-grid">
          <article v-for="user in users" :key="user.id" class="user-card participant-card">
            <span class="user-card-avatar" aria-hidden="true">{{ user.name?.slice(0, 1).toLocaleUpperCase() || '?' }}</span>
              <div class="user-card-copy"><h3>{{ user.name }}</h3><span>{{ user.name === currentUsername ? 'Вы · участник' : 'Участник' }}</span></div>
            <details class="participant-wishlist">
              <summary>Подарки ({{ user.wishlist?.length || 0 }})</summary>
              <ul v-if="user.wishlist?.length" class="gift-list">
                <li v-for="gift in user.wishlist" :key="gift.id" class="gift-item">
                  <span class="gift-mark" aria-hidden="true">✧</span><div><strong>{{ gift.name }}</strong>
                    <a v-if="safeHref(gift.url)" :href="safeHref(gift.url)" target="_blank" rel="noopener noreferrer">{{ gift.url }}</a>
                    <span v-else-if="gift.url?.trim()" class="gift-detail">{{ gift.url.trim() }}</span>
                  </div>
                </li>
              </ul>
              <p v-else class="muted">Подарки ещё не добавлены.</p>
            </details>
          </article>
        </div>
      </section>
    </div>

    <section v-if="['Started', 'Completed'].includes(selectedRoomStatus) && selectedRoomId !== null" class="assignments-card">
      <div class="section-heading"><div><p class="eyebrow">ЖЕРЕБЬЁВКА</p><h2>Назначения участников</h2></div></div>
      <p v-if="assignmentsError" class="notice notice-error" role="alert">{{ assignmentsError }}</p>
      <p v-else-if="assignmentsLoading" class="muted">Загружаем назначения…</p>
      <ul v-else class="assignment-list">
        <li v-for="(assignment, index) in assignments" :key="`${assignment.giver.id}-${index}`">
          <strong>{{ assignment.giver.name }}</strong><span aria-hidden="true">→</span><strong>{{ assignment.recipient.name }}</strong>
        </li>
      </ul>
    </section>
  </div>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import { useApolloClient } from '@vue/apollo-composable'
import {
  COMPLETE_ROOM, GET_MY_WISHLIST, GET_ROOM_ASSIGNMENTS, GET_ROOM_USERS,
  GET_MY_RECIPIENT, START_ROOM
} from '../../api/operations'
import MyRecipientCard from './MyRecipientCard.vue'
import MyWishlistCard from './MyWishlistCard.vue'

const props = defineProps({
  selectedRoomId: { type: Number, default: null },
  selectedRoomStatus: { type: String, default: '' },
  selectedRoomIsCreator: { type: Boolean, default: false }
})
const emit = defineEmits(['room-status-updated'])
const { resolveClient } = useApolloClient()
const client = resolveClient()
const myGifts = ref([])
const myGiftsLoading = ref(false)
const myGiftsError = ref('')
const users = ref([])
const recipient = ref(null)
const assignments = ref([])
const participantsLoading = ref(false)
const participantsError = ref('')
const recipientLoading = ref(false)
const recipientError = ref('')
const assignmentsLoading = ref(false)
const assignmentsError = ref('')
const actionLoading = ref(false)
const actionError = ref('')
const currentUsername = window.localStorage.getItem('auth_username') || ''
const statusLabel = computed(() => ({ Waiting: 'Ожидает начала', Started: 'Тайный Санта начался', Completed: 'Мероприятие завершено' }[props.selectedRoomStatus] || props.selectedRoomStatus))
let activeRequest = 0

function errorText(error) {
  return error?.graphQLErrors?.[0]?.message || error?.networkError?.message || error?.message || 'Не удалось выполнить запрос.'
}

function safeHref(value) {
  if (typeof value !== 'string' || !value.trim()) return ''
  try { const parsed = new URL(value.trim()); return ['http:', 'https:'].includes(parsed.protocol) ? parsed.href : '' } catch { return '' }
}

async function loadMyWishlist() {
  myGiftsLoading.value = true
  myGiftsError.value = ''
  try {
    const { data } = await client.query({ query: GET_MY_WISHLIST, fetchPolicy: 'network-only' })
    myGifts.value = data?.getMyWishlist || []
  } catch (error) { myGiftsError.value = errorText(error) }
  finally { myGiftsLoading.value = false }
}

async function refreshData() {
  const roomId = props.selectedRoomId
  const roomStatus = props.selectedRoomStatus
  const requestId = ++activeRequest
  users.value = []; recipient.value = null; assignments.value = []
  participantsError.value = ''; recipientError.value = ''; assignmentsError.value = ''
  if (roomId === null) return
  participantsLoading.value = true
  const requests = [client.query({ query: GET_ROOM_USERS, variables: { roomId }, fetchPolicy: 'network-only' })
    .then(({ data }) => { if (requestId === activeRequest) users.value = data?.getRoomUsers || [] })
    .catch((error) => { if (requestId === activeRequest) participantsError.value = errorText(error) })
    .finally(() => { if (requestId === activeRequest) participantsLoading.value = false })]
  if (['Started', 'Completed'].includes(roomStatus)) {
    recipientLoading.value = true; assignmentsLoading.value = true
    requests.push(client.query({ query: GET_MY_RECIPIENT, variables: { roomId }, fetchPolicy: 'network-only' })
      .then(({ data }) => { if (requestId === activeRequest) recipient.value = data?.myRecipient || null })
      .catch((error) => { if (requestId === activeRequest) recipientError.value = errorText(error) })
      .finally(() => { if (requestId === activeRequest) recipientLoading.value = false }))
    requests.push(client.query({ query: GET_ROOM_ASSIGNMENTS, variables: { roomId }, fetchPolicy: 'network-only' })
      .then(({ data }) => { if (requestId === activeRequest) assignments.value = data?.getRoomAssignments || [] })
      .catch((error) => { if (requestId === activeRequest) assignmentsError.value = errorText(error) })
      .finally(() => { if (requestId === activeRequest) assignmentsLoading.value = false }))
  }
  await Promise.all(requests)
}

async function changeLifecycle(action) {
  const prompt = action === 'start'
    ? 'Начать Тайного Санту? Назначения будут видны всем участникам.'
    : 'Завершить мероприятие?'
  if (!window.confirm(prompt)) return
  actionLoading.value = true; actionError.value = ''
  try {
    const { data } = await client.mutate({
      mutation: action === 'start' ? START_ROOM : COMPLETE_ROOM,
      variables: { roomId: props.selectedRoomId }
    })
    const room = data?.[action === 'start' ? 'startRoom' : 'completeRoom']
    if (!room) throw new Error('Сервер не вернул обновлённую комнату.')
    emit('room-status-updated', room)
  } catch (error) { actionError.value = errorText(error) }
  finally { actionLoading.value = false }
}

void loadMyWishlist()
watch(() => [props.selectedRoomId, props.selectedRoomStatus], () => { void refreshData() }, { immediate: true })
</script>
