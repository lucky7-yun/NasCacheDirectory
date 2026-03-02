<template>
  <section class="ui-card">
    <header v-if="$slots.header" class="ui-card__header">
      <slot name="header" />
    </header>
    <div class="ui-card__body">
      <slot />
    </div>
    <footer v-if="$slots.footer" class="ui-card__footer">
      <slot name="footer" />
    </footer>
  </section>
</template>

<script setup lang="ts"></script>

<style scoped>
.ui-card {
  border-radius: var(--radius-lg);
  border: 1px solid var(--border);
  background: rgba(255, 255, 255, 0.96);
  box-shadow: var(--shadow-sm);
  overflow: hidden;
}

.ui-card__header {
  padding: 16px 18px;
  border-bottom: 1px solid var(--border);
}

.ui-card__body {
  padding: 18px;
}

.ui-card__footer {
  padding: 14px 18px;
  border-top: 1px solid var(--border);
}
</style>

