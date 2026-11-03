<template>
  <main class="app-shell">
    <AuthPanel v-if="!accessToken" @authenticated="authenticate" />

    <div v-else class="dashboard">
      <header class="topbar">
        <a class="brand" href="#top" aria-label="Secret Santa — на главную">
          <span class="brand-icon" aria-hidden="true">✳</span>
          <span>Secret Santa <small>GraphQL workspace</small></span>
        </a>
        <div class="account-menu">
          <span class="avatar-initial" aria-hidden="true">{{ initials }}</span>
          <span class="account-name">{{ username || 'Участник' }}</span>
          <button class="button button-quiet" type="button" @click="signOut">Выйти</button>
        </div>
      </header>

      <section class="welcome-row" id="top">
        <div>
          <p class="eyebrow">Рабочее пространство</p>
          <h1>Добро пожаловать, {{ username || 'участник' }} <span aria-hidden="true">✦</span></h1>
          <p class="muted">Проверяйте запросы и мутации, доступные в текущем GraphQL API.</p>
        </div>
        <div class="api-chip"><span class="status-dot"></span> GraphQL API</div>
      </section>

      <nav class="tab-bar" role="tablist" aria-label="Разделы GraphQL">
        <button
          v-for="tab in tabs"
          :key="tab.id"
          class="tab-button"
          :class="{ selected: activeTab === tab.id }"
          type="button"
          role="tab"
          :aria-selected="activeTab === tab.id"
          :aria-controls="`panel-${tab.id}`"
          @click="activeTab = tab.id"
        >
          <span class="tab-number">{{ tab.number }}</span>
          <span>{{ tab.label }}</span>
          <span class="tab-subtitle">{{ tab.subtitle }}</span>
        </button>
      </nav>

      <section :id="`panel-${activeTab}`" class="workspace-panel" role="tabpanel">
        <QueryTab
          v-if="activeTab === 'query'"
          :selected-room-id="selectedRoomId"
          :selected-room-status="selectedRoomStatus"
          :selected-room-is-creator="selectedRoomIsCreator"
          @room-status-updated="updateRoomStatus"
        />
        <MutationTab
          v-else-if="activeTab === 'mutation'"
          :selected-room-id="selectedRoomId"
          @room-selected="selectRoom"
          @room-created="selectRoom"
        />
        <SubscriptionTab
          v-else
          :selected-room-id="selectedRoomId"
          :selected-room-status="selectedRoomStatus"
          @room-status-updated="updateRoomStatus"
        />
      </section>

      <footer class="dashboard-footer">
        <span>Авторизованное соединение · Keycloak</span>
        <span>Secret Santa · GraphQL</span>
      </footer>
    </div>
  </main>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import AuthPanel from './components/Auth/AuthPanel.vue'
import QueryTab from './components/Tabs/QueryTab.vue'
import MutationTab from './components/Tabs/MutationTab.vue'
import SubscriptionTab from './components/Tabs/SubscriptionTab.vue'

const tabs = [
  { id: 'query', number: '01', label: 'Query', subtitle: 'Чтение данных' },
  { id: 'mutation', number: '02', label: 'Mutation', subtitle: 'Изменение данных' },
  { id: 'subscription', number: '03', label: 'Subscription', subtitle: 'События API' }
]

function readStoredValue(key) {
  try {
    return window.localStorage.getItem(key) || ''
  } catch {
    return ''
  }
}

const accessToken = ref(readStoredValue('access_token'))
const username = ref(readStoredValue('auth_username'))
const activeTab = ref(accessToken.value ? 'mutation' : 'query')
const selectedRoomId = ref(null)
const selectedRoomStatus = ref('')
const selectedRoomIsCreator = ref(false)
const initials = computed(() => username.value.slice(0, 1).toLocaleUpperCase() || 'S')

function selectRoom(room) {
  selectedRoomId.value = room?.id ?? null
  selectedRoomStatus.value = room?.status || ''
  selectedRoomIsCreator.value = Boolean(room?.isCreator)
}

function updateRoomStatus(status) {
  selectedRoomStatus.value = typeof status === 'string' ? status : status?.status || selectedRoomStatus.value
}

function authenticate(session) {
  if (typeof session?.accessToken !== 'string' || !session.accessToken.trim()) return
  if (typeof session?.refreshToken !== 'string' || !session.refreshToken.trim()) return
  accessToken.value = session.accessToken
  username.value = typeof session.username === 'string' ? session.username.trim() : ''
  selectRoom(null)
  activeTab.value = 'mutation'
  try {
    window.localStorage.setItem('access_token', accessToken.value)
    window.localStorage.setItem('refresh_token', session.refreshToken)
    if (username.value) window.localStorage.setItem('auth_username', username.value)
  } catch {
    // Keep the authenticated state in memory for this visit if storage is blocked.
  }
}

function expireSession() {
  accessToken.value = ''
  username.value = ''
  selectRoom(null)
  activeTab.value = 'query'
  try {
    window.localStorage.clear()
  } catch {
    // The in-memory state is cleared for this visit if storage is blocked.
  }
}

function signOut() {
  expireSession()
}

onMounted(() => window.addEventListener('auth:unauthorized', expireSession))
onBeforeUnmount(() => window.removeEventListener('auth:unauthorized', expireSession))
</script>
