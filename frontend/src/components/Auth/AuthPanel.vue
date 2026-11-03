<template>
  <section class="auth-layout">
    <div class="auth-aside">
      <div class="brand-mark" aria-hidden="true">✳</div>
      <p class="eyebrow">Secret Santa · GraphQL</p>
      <h1>Подарки начинаются<br />с хорошей компании.</h1>
      <p class="auth-aside-copy">
        {{ mode === 'login' ? 'Войдите, чтобы открыть своё рабочее пространство.' : 'Создайте защищённый профиль участника.' }}
      </p>
      <div class="winter-orbit orbit-one" aria-hidden="true">✦</div>
      <div class="winter-orbit orbit-two" aria-hidden="true">✳</div>
    </div>

    <div class="auth-card">
      <div class="auth-switch" role="tablist" aria-label="Вход или регистрация">
        <button
          type="button"
          role="tab"
          :aria-selected="mode === 'login'"
          :class="{ active: mode === 'login' }"
          @click="switchMode('login')"
        >Вход</button>
        <button
          type="button"
          role="tab"
          :aria-selected="mode === 'register'"
          :class="{ active: mode === 'register' }"
          @click="switchMode('register')"
        >Регистрация</button>
      </div>

      <p class="eyebrow auth-eyebrow">{{ mode === 'login' ? 'С возвращением' : 'Новый участник' }}</p>
      <h2>{{ mode === 'login' ? 'Войти в аккаунт' : 'Создать профиль' }}</h2>
      <p class="muted auth-description">
        {{ mode === 'login' ? 'Введите данные Keycloak аккаунта.' : 'Заполните данные для регистрации.' }}
      </p>

      <form class="stack-form" @submit.prevent="submit">
        <label class="field-label" for="auth-username">Имя пользователя</label>
        <input
          id="auth-username"
          v-model="username"
          autocomplete="username"
          maxlength="120"
          placeholder="Например, ivan"
          required
          :disabled="loading"
        />

        <template v-if="mode === 'register'">
          <label class="field-label" for="auth-email">Email <span class="optional-label">необязательно</span></label>
          <input
            id="auth-email"
            v-model="email"
            type="email"
            autocomplete="email"
            placeholder="ivan@example.com"
            :disabled="loading"
          />
        </template>

        <label class="field-label" for="auth-password">Пароль</label>
        <input
          id="auth-password"
          v-model="password"
          type="password"
          :autocomplete="mode === 'login' ? 'current-password' : 'new-password'"
          placeholder="Введите пароль"
          required
          :disabled="loading"
        />

        <p v-if="errorMessage" class="notice notice-error" role="alert">{{ errorMessage }}</p>
        <p v-if="successMessage" class="notice notice-success" role="status">{{ successMessage }}</p>

        <button class="button button-primary button-wide" type="submit" :disabled="loading">
          <span v-if="loading" class="button-spinner" aria-hidden="true"></span>
          {{ loading ? 'Подождите…' : mode === 'login' ? 'Войти' : 'Зарегистрироваться' }}
          <span v-if="!loading" aria-hidden="true">→</span>
        </button>
      </form>
    </div>
  </section>
</template>

<script setup>
import { ref } from 'vue'
import { useApolloClient } from '@vue/apollo-composable'
import { LOGIN_USER, REGISTER_USER } from '../../api/operations'

const emit = defineEmits(['authenticated'])
const { resolveClient } = useApolloClient()
const client = resolveClient()

const mode = ref('login')
const username = ref('')
const password = ref('')
const email = ref('')
const loading = ref(false)
const errorMessage = ref('')
const successMessage = ref('')

function graphQLError(error) {
  return error?.graphQLErrors?.[0]?.message || error?.networkError?.message || error?.message || 'Не удалось выполнить запрос.'
}

function switchMode(nextMode) {
  mode.value = nextMode
  errorMessage.value = ''
  successMessage.value = ''
}

async function submit() {
  const cleanUsername = username.value.trim()
  errorMessage.value = ''
  successMessage.value = ''
  if (!cleanUsername || !password.value) {
    errorMessage.value = 'Заполните имя пользователя и пароль.'
    return
  }

  loading.value = true
  try {
    const isRegister = mode.value === 'register'
    const mutation = isRegister ? REGISTER_USER : LOGIN_USER
    const input = isRegister
      ? {
          username: cleanUsername,
          password: password.value,
          email: email.value.trim() || `${cleanUsername}@example.com`
        }
      : { username: cleanUsername, password: password.value }
    const { data } = await client.mutate({ mutation, variables: { input } })
    const result = isRegister ? data?.registerUser : data?.loginUser

    if (!result?.success) {
      errorMessage.value = result?.message || 'Имя пользователя или пароль не подошли.'
      return
    }
    if (!result.accessToken || !result.refreshToken) {
      errorMessage.value = `${result.message || 'Профиль создан.'} Пара токенов не получена — войдите в аккаунт вручную.`
      return
    }

    successMessage.value = result.message || (isRegister ? 'Регистрация завершена.' : 'Вход выполнен.')
    emit('authenticated', {
      accessToken: result.accessToken,
      refreshToken: result.refreshToken,
      username: cleanUsername
    })
  } catch (error) {
    errorMessage.value = graphQLError(error)
  } finally {
    loading.value = false
  }
}
</script>
