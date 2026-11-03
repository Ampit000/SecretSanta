<template>
  <dialog ref="dialog" class="modal-backdrop" aria-labelledby="create-room-title" @click.self="close" @cancel.prevent="close">
    <section class="modal-card">
      <div class="modal-heading">
        <div>
          <p class="eyebrow">НОВАЯ КОМПАНИЯ</p>
          <h2 id="create-room-title">Создать комнату</h2>
        </div>
        <button class="button button-quiet modal-close" type="button" aria-label="Закрыть" :disabled="loading" @click="close">×</button>
      </div>

      <p class="muted modal-description">Придумайте название для группы Secret Santa.</p>
      <form class="stack-form" @submit.prevent="createRoom">
        <label class="field-label" for="create-room-name">Название группы</label>
        <input
          id="create-room-name"
          v-model="name"
          maxlength="120"
          placeholder="Например, Семья или Команда"
          autofocus
          required
          :disabled="loading"
        />
        <p v-if="errorMessage" class="notice notice-error" role="alert">{{ errorMessage }}</p>
        <div class="modal-actions">
          <button class="button button-secondary" type="button" :disabled="loading" @click="close">Отмена</button>
          <button class="button button-primary" type="submit" :disabled="loading">
            <span v-if="loading" class="button-spinner" aria-hidden="true"></span>
            {{ loading ? 'Создаём…' : 'Создать комнату' }}
          </button>
        </div>
      </form>
    </section>
  </dialog>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useApolloClient } from '@vue/apollo-composable'
import { CREATE_ROOM } from '../../../api/operations'

const emit = defineEmits(['close', 'created'])
const { resolveClient } = useApolloClient()
const client = resolveClient()
const dialog = ref(null)
const name = ref('')
const loading = ref(false)
const errorMessage = ref('')

function errorText(error) {
  return error?.graphQLErrors?.[0]?.message || error?.networkError?.message || error?.message || 'Не удалось создать комнату.'
}

onMounted(() => dialog.value?.showModal())

function close() {
  if (loading.value) return
  dialog.value?.close()
  emit('close')
}

async function createRoom() {
  const cleanName = name.value.trim()
  errorMessage.value = ''
  if (!cleanName) {
    errorMessage.value = 'Укажите название группы.'
    return
  }

  loading.value = true
  try {
    const { data } = await client.mutate({
      mutation: CREATE_ROOM,
      variables: { input: { name: cleanName } }
    })
    const room = data?.createRoom
    if (!room) {
      errorMessage.value = 'Сервер не подтвердил создание комнаты.'
      return
    }

    emit('created', room)
    dialog.value?.close()
    emit('close')
  } catch (error) {
    errorMessage.value = errorText(error)
  } finally {
    loading.value = false
  }
}
</script>
