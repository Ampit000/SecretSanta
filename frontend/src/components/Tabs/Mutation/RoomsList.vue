<template>
  <section aria-label="Список комнат">
    <p v-if="errorMessage" class="notice notice-error" role="alert">{{ errorMessage }}</p>
    <p v-if="hasMembership" class="notice notice-info" role="status">
      Вы уже состоите в комнате «{{ memberRoomName }}». Можно состоять только в одной комнате.
    </p>
    <div v-if="loading && !rooms.length" class="loading-state" role="status"><span class="loading-orb" aria-hidden="true"></span><span>Загружаем комнаты…</span></div>
    <div v-else-if="!loading && !errorMessage && !rooms.length" class="empty-state rooms-empty">
      <span class="empty-icon" aria-hidden="true">☃</span><h3>Комнат пока нет</h3><p>Создайте комнату, чтобы начать собирать компанию для обмена подарками.</p>
    </div>
    <div v-else-if="rooms.length" class="room-list">
      <article v-for="room in rooms" :key="room.id" class="room-option" :class="{ 'room-option-selected': selectedRoomId === room.id }">
        <button class="room-select-button" type="button" :disabled="!room.isMember" :aria-pressed="selectedRoomId === room.id" @click="emit('room-selected', room)">
          <span class="room-option-icon" aria-hidden="true">✳</span>
          <span class="room-option-copy"><strong>{{ room.name }}</strong><span>ID {{ room.id }}<template v-if="room.isCreator"> · создатель</template></span></span>
          <span class="room-status">{{ room.status }}</span>
          <span v-if="selectedRoomId === room.id" class="room-selected-mark" aria-label="Выбрана">✓</span>
        </button>
        <button v-if="!room.isMember && room.status === 'Waiting' && !hasMembership" class="button button-secondary room-join-button" type="button" :disabled="joiningRoomId === room.id" @click="join(room)">
          {{ joiningRoomId === room.id ? 'Вступаем…' : 'Вступить' }}
        </button>
        <span v-else-if="!room.isMember && room.status === 'Waiting' && hasMembership" class="room-closed-label">Вы уже в другой комнате</span>
        <span v-else-if="!room.isMember" class="room-closed-label">Мероприятие уже началось</span>
      </article>
    </div>
  </section>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useApolloClient } from '@vue/apollo-composable'
import { GET_ROOMS, JOIN_ROOM } from '../../../api/operations'

const props = defineProps({ selectedRoomId: { type: Number, default: null } })
const emit = defineEmits(['room-selected', 'membership-status'])
const { resolveClient } = useApolloClient()
const client = resolveClient()
const rooms = ref([])
const loading = ref(false)
const joiningRoomId = ref(null)
const hasMembership = ref(false)
const memberRoomName = ref('')
const errorMessage = ref('')
let activeRequest = 0

function errorText(error) {
  return error?.graphQLErrors?.[0]?.message || error?.networkError?.message || error?.message || 'Не удалось загрузить комнаты.'
}

async function refresh() {
  const requestId = ++activeRequest
  loading.value = true; errorMessage.value = ''
  try {
    const { data } = await client.query({ query: GET_ROOMS, fetchPolicy: 'network-only' })
    if (requestId !== activeRequest) return
    rooms.value = data?.getRooms || []
    const memberRoom = rooms.value.find((room) => room.isMember)
    hasMembership.value = Boolean(memberRoom)
    memberRoomName.value = memberRoom?.name || ''
    emit('membership-status', { hasMembership: hasMembership.value, roomName: memberRoomName.value })
    if (props.selectedRoomId !== null) emit('room-selected', rooms.value.find((room) => room.id === props.selectedRoomId) || null)
  } catch (error) { if (requestId === activeRequest) errorMessage.value = errorText(error) }
  finally { if (requestId === activeRequest) loading.value = false }
}

async function join(room) {
  joiningRoomId.value = room.id; errorMessage.value = ''
  try {
    const { data } = await client.mutate({ mutation: JOIN_ROOM, variables: { input: { roomId: room.id } } })
    const result = data?.joinRoom
    if (!result?.success) throw new Error(result?.message || 'Не удалось вступить в комнату.')
    await refresh()
    const joinedRoom = rooms.value.find((item) => item.id === room.id)
    if (joinedRoom?.isMember) emit('room-selected', joinedRoom)
  } catch (error) { errorMessage.value = errorText(error) }
  finally { joiningRoomId.value = null }
}

onMounted(refresh)
defineExpose({ refresh })
</script>
