<template>
  <section class="form-card wishlist-form" aria-labelledby="wishlist-title">
    <div class="form-card-heading">
      <span class="form-icon" aria-hidden="true">✦</span>
      <div>
        <h2 id="wishlist-title">Мои желания</h2>
        <p>Добавьте подарок, который хотели бы получить.</p>
      </div>
    </div>

    <form class="stack-form" @submit.prevent="addWish">
      <label class="field-label" for="wishlist-name">Название подарка</label>
      <input
        id="wishlist-name"
        v-model="name"
        maxlength="160"
        placeholder="Например, книга или настольная игра"
        required
        :disabled="loading"
      />

      <label class="field-label" for="wishlist-url">
        Ссылка или описание <span class="optional-label">необязательно</span>
      </label>
      <input
        id="wishlist-url"
        v-model="url"
        maxlength="1000"
        placeholder="Ссылка на подарок или важные детали"
        :disabled="loading"
      />

      <p v-if="errorMessage" class="notice notice-error" role="alert">{{ errorMessage }}</p>
      <p v-if="successMessage" class="notice notice-success" role="status">{{ successMessage }}</p>

      <button class="button button-primary button-wide" type="submit" :disabled="loading">
        <span v-if="loading" class="button-spinner" aria-hidden="true"></span>
        {{ loading ? 'Добавляем…' : 'Добавить желание' }}
        <span v-if="!loading" aria-hidden="true">↗</span>
      </button>
    </form>
  </section>
</template>

<script setup>
import { ref } from 'vue'
import { useApolloClient } from '@vue/apollo-composable'
import { ADD_GIFT } from '../../../api/operations'

const { resolveClient } = useApolloClient()
const client = resolveClient()
const name = ref('')
const url = ref('')
const loading = ref(false)
const errorMessage = ref('')
const successMessage = ref('')

function errorText(error) {
  return error?.graphQLErrors?.[0]?.message || error?.networkError?.message || error?.message || 'Не удалось добавить желание.'
}

async function addWish() {
  const cleanName = name.value.trim()
  const cleanUrl = url.value.trim()
  errorMessage.value = ''
  successMessage.value = ''
  if (!cleanName) {
    errorMessage.value = 'Укажите название подарка.'
    return
  }

  loading.value = true
  try {
    const input = { name: cleanName, ...(cleanUrl ? { url: cleanUrl } : {}) }
    const { data } = await client.mutate({ mutation: ADD_GIFT, variables: { input } })
    const gift = data?.addGift
    if (!gift) {
      errorMessage.value = 'Сервер не подтвердил добавление подарка.'
      return
    }

    successMessage.value = `«${gift.name}» добавлен в список желаний.`
    name.value = ''
    url.value = ''
  } catch (error) {
    errorMessage.value = errorText(error)
  } finally {
    loading.value = false
  }
}
</script>
