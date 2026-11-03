<template>
  <div class="panel-content mutation-workspace">
    <UserWishlistForm />

    <section class="rooms-section" aria-labelledby="rooms-title">
      <div class="section-heading rooms-heading">
        <div>
          <p class="eyebrow">ВАШИ ГРУППЫ</p>
          <h2 id="rooms-title">Комнаты</h2>
          <p class="muted">Выберите комнату, чтобы увидеть её участников во вкладке Query.</p>
        </div>
        <button class="button button-primary" type="button" :disabled="hasMembership" @click="showCreateRoom = true">
          <span aria-hidden="true">＋</span>
          Создать комнату
        </button>
      </div>

      <RoomsList
        ref="roomsList"
        :selected-room-id="selectedRoomId"
        @room-selected="emit('room-selected', $event)"
        @membership-status="updateMembershipStatus"
      />
    </section>

    <CreateRoomModal
      v-if="showCreateRoom"
      @close="showCreateRoom = false"
      @created="handleRoomCreated"
    />
  </div>
</template>

<script setup>
import { nextTick, ref } from 'vue'
import UserWishlistForm from './Mutation/UserWishlistForm.vue'
import RoomsList from './Mutation/RoomsList.vue'
import CreateRoomModal from './Mutation/CreateRoomModal.vue'

defineProps({
  selectedRoomId: { type: Number, default: null }
})

const emit = defineEmits(['room-selected', 'room-created'])
const showCreateRoom = ref(false)
const roomsList = ref(null)
const hasMembership = ref(false)

async function handleRoomCreated(room) {
  showCreateRoom.value = false
  emit('room-created', room)
  await nextTick()
  await roomsList.value?.refresh()
}

function updateMembershipStatus(status) {
  hasMembership.value = Boolean(status?.hasMembership)
}
</script>
