<template>
  <button
    class="ui-btn"
    :class="[`ui-btn--${variant}`, `ui-btn--${size}`]"
    :type="type"
    :disabled="disabled || loading"
  >
    <span v-if="loading" class="ui-btn__spinner" aria-hidden="true" />
    <slot />
  </button>
</template>

<script setup lang="ts">
withDefaults(
  defineProps<{
    variant?: "primary" | "default" | "danger" | "ghost";
    size?: "sm" | "md";
    type?: "button" | "submit" | "reset";
    disabled?: boolean;
    loading?: boolean;
  }>(),
  {
    variant: "default",
    size: "md",
    type: "button",
    disabled: false,
    loading: false,
  },
);
</script>

<style scoped>
.ui-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--border);
  padding: 10px 14px;
  cursor: pointer;
  user-select: none;
  transition: transform 0.05s ease, background-color 0.2s ease, border-color 0.2s ease, opacity 0.2s ease;
}

.ui-btn:active {
  transform: translateY(1px);
}

.ui-btn:disabled {
  opacity: 0.65;
  cursor: not-allowed;
}

.ui-btn--md {
  height: 40px;
  font-size: 14px;
}

.ui-btn--sm {
  height: 32px;
  padding: 6px 10px;
  font-size: 12px;
}

.ui-btn--primary {
  border-color: rgba(37, 99, 235, 0.35);
  background: linear-gradient(135deg, var(--primary), var(--primary-2));
  color: #fff;
}

.ui-btn--default {
  background: #fff;
  color: var(--text);
}

.ui-btn--danger {
  border-color: rgba(220, 38, 38, 0.35);
  background: linear-gradient(135deg, #ef4444, #dc2626);
  color: #fff;
}

.ui-btn--ghost {
  background: transparent;
  color: inherit;
  border-color: transparent;
}

.ui-btn--default:hover {
  background: #f8fafc;
}

.ui-btn__spinner {
  width: 14px;
  height: 14px;
  border-radius: 999px;
  border: 2px solid rgba(255, 255, 255, 0.6);
  border-top-color: rgba(255, 255, 255, 0.95);
  animation: spin 0.8s linear infinite;
}

.ui-btn--default .ui-btn__spinner,
.ui-btn--ghost .ui-btn__spinner {
  border-color: rgba(15, 23, 42, 0.25);
  border-top-color: rgba(15, 23, 42, 0.6);
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}
</style>

