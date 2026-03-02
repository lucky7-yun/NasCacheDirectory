<template>
  <div class="ui-field">
    <label class="ui-field__label">
      <span>{{ label }}</span>
      <span v-if="required" class="ui-field__req">*</span>
    </label>
    <div class="ui-field__control">
      <slot />
    </div>
    <div v-if="hint" class="ui-field__hint">{{ hint }}</div>
    <div v-if="error" class="ui-field__error">{{ error }}</div>
  </div>
</template>

<script setup lang="ts">
withDefaults(
  defineProps<{
    label: string;
    required?: boolean;
    hint?: string;
    error?: string;
  }>(),
  {
    required: false,
    hint: "",
    error: "",
  },
);
</script>

<style scoped>
.ui-field {
  display: grid;
  gap: 6px;
}

.ui-field__label {
  display: inline-flex;
  gap: 6px;
  align-items: baseline;
  font-size: 13px;
  color: #475569;
}

.ui-field__req {
  color: var(--danger);
}

.ui-field__hint {
  font-size: 12px;
  color: var(--muted);
}

.ui-field__error {
  font-size: 12px;
  color: #991b1b;
}
</style>

