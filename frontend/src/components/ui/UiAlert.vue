<template>
  <div class="ui-alert" :class="`ui-alert--${type}`" role="alert">
    <slot />
  </div>
</template>

<script setup lang="ts">
withDefaults(
  defineProps<{
    type?: "error" | "info" | "success";
  }>(),
  {
    type: "info",
  },
);
</script>

<style scoped>
.ui-alert {
  padding: 10px 12px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--border);
  font-size: 13px;
}

.ui-alert--info {
  background: rgba(219, 234, 254, 0.6);
  border-color: rgba(37, 99, 235, 0.25);
  color: #1e3a8a;
}

.ui-alert--success {
  background: rgba(209, 250, 229, 0.7);
  border-color: rgba(5, 150, 105, 0.25);
  color: #065f46;
}

.ui-alert--error {
  background: rgba(254, 226, 226, 0.85);
  border-color: rgba(220, 38, 38, 0.25);
  color: #991b1b;
}
</style>

