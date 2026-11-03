<template>
  <section class="recipient-card" aria-labelledby="recipient-title">
    <div class="recipient-heading">
      <span class="recipient-icon" aria-hidden="true">✦</span>
      <div>
        <p class="eyebrow">СЕКРЕТНЫЙ САНТА</p>
        <h2 id="recipient-title">Мой подопечный</h2>
      </div>
    </div>

    <div v-if="loading" class="loading-state recipient-loading" role="status">
      <span class="loading-orb" aria-hidden="true"></span>
      <span>Ищем вашего подопечного…</span>
    </div>
    <p v-else-if="errorMessage" class="notice notice-error" role="alert">{{ errorMessage }}</p>
    <div v-else-if="!recipient" class="empty-state recipient-empty">
      <p>Подопечный пока не назначен.</p>
    </div>
    <div v-else class="recipient-content">
      <div class="recipient-person">
        <span class="user-card-avatar" aria-hidden="true">{{ recipient.name?.slice(0, 1).toLocaleUpperCase() || '?' }}</span>
        <div class="user-card-copy">
          <h3>{{ recipient.name }}</h3>
          <span>Ваш подопечный</span>
        </div>
      </div>

      <div class="recipient-wishlist">
        <h3>Список желаний</h3>
        <ul v-if="recipient.wishlist?.length" class="gift-list">
          <li v-for="gift in recipient.wishlist" :key="gift.id" class="gift-item">
            <span class="gift-mark" aria-hidden="true">✧</span>
            <div>
              <strong>{{ gift.name }}</strong>
              <a v-if="safeHref(gift.url)" :href="safeHref(gift.url)" target="_blank" rel="noopener noreferrer">{{ gift.url }}</a>
              <span v-else-if="gift.url?.trim()" class="gift-detail">{{ gift.url.trim() }}</span>
            </div>
          </li>
        </ul>
        <p v-else class="muted recipient-no-gifts">Пока нет добавленных желаний.</p>
      </div>
    </div>
  </section>
</template>

<script setup>
defineProps({
  recipient: { type: Object, default: null },
  loading: { type: Boolean, default: false },
  errorMessage: { type: String, default: '' }
})

function safeHref(value) {
  if (typeof value !== 'string' || !value.trim()) return ''
  try {
    const parsed = new URL(value.trim())
    return parsed.protocol === 'http:' || parsed.protocol === 'https:' ? parsed.href : ''
  } catch {
    return ''
  }
}
</script>
