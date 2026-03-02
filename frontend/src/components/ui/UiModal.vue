<template>
  <div class="ui-modal__overlay" role="presentation" @click.self="$emit('close')">
    <div class="ui-modal" role="dialog" aria-modal="true">
      <header class="ui-modal__header">
        <div class="ui-modal__title">
          <slot name="title" />
        </div>
        <UiButton variant="ghost" size="sm" class="ui-modal__close" @click="$emit('close')">×</UiButton>
      </header>
      <div class="ui-modal__body">
        <slot />
      </div>
      <footer v-if="$slots.footer" class="ui-modal__footer">
        <slot name="footer" />
      </footer>
    </div>
  </div>
</template>

<script setup lang="ts">
import UiButton from "@/components/ui/UiButton.vue";

defineEmits<{
  (e: "close"): void;
}>();
</script>

<style scoped>
.ui-modal__overlay {
  position: fixed;
  inset: 0;
  background: rgba(2, 6, 23, 0.62);
  display: grid;
  place-items: center;
  padding: 20px;
  z-index: 1000;
}

.ui-modal {
  width: min(720px, 100%);
  max-height: 86vh;
  overflow: hidden;
  border-radius: var(--radius-lg);
  border: 1px solid rgba(255, 255, 255, 0.14);
  background: var(--surface);
  box-shadow: var(--shadow-md);
}

.ui-modal__header {
  padding: 14px 16px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid var(--border);
}

.ui-modal__title {
  font-size: 16px;
  font-weight: 650;
}

.ui-modal__body {
  padding: 16px;
  overflow: auto;
  max-height: calc(86vh - 56px - 56px);
}

.ui-modal__footer {
  padding: 14px 16px;
  border-top: 1px solid var(--border);
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

.ui-modal__close {
  width: 34px;
  padding: 0;
}
</style>

