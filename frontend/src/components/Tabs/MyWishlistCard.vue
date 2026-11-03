<template>
  <section class="recipient-card wishlist-card" aria-labelledby="my-wishlist-title">
    <div class="recipient-heading">
      <span class="recipient-icon" aria-hidden="true">✧</span>
      <div>
        <p class="eyebrow">ВАШ СПИСОК ЖЕЛАНИЙ</p>
        <h2 id="my-wishlist-title">Мои подарки</h2>
      </div>
    </div>
    <p v-if="loading" class="muted">Загружаем ваш список…</p>
    <p v-else-if="errorMessage" class="notice notice-error" role="alert">{{ errorMessage }}</p>
    <ul v-else-if="gifts.length" class="gift-list">
      <li v-for="gift in gifts" :key="gift.id" class="gift-item">
        <span class="gift-mark" aria-hidden="true">✧</span>
        <div>
          <strong>{{ gift.name }}</strong>
          <a v-if="safeHref(gift.url)" :href="safeHref(gift.url)" target="_blank" rel="noopener noreferrer">{{ gift.url }}</a>
          <span v-else-if="gift.url?.trim()" class="gift-detail">{{ gift.url.trim() }}</span>
        </div>
      </li>
    </ul>
    <p v-else class="muted recipient-no-gifts">Пока нет добавленных подарков.</p>
  </section>
</template>

<script setup>
defineProps({
  gifts: { type: Array, default: () => [] },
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
