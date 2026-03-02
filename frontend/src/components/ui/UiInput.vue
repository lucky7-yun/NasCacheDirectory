<template>
  <div class="ui-input" :class="{ 'ui-input--error': !!error }">
    <input
      class="ui-input__control"
      :type="type"
      :value="modelValue"
      :placeholder="placeholder"
      :autocomplete="autocomplete"
      :disabled="disabled"
      @input="onInput"
      @keydown.enter="$emit('enter')"
    />
  </div>
</template>

<script setup lang="ts">
const props = withDefaults(
  defineProps<{
    modelValue: string;
    type?: "text" | "password";
    placeholder?: string;
    autocomplete?: string;
    disabled?: boolean;
    error?: string;
  }>(),
  {
    type: "text",
    placeholder: "",
    autocomplete: "off",
    disabled: false,
    error: "",
  },
);

const emit = defineEmits<{
  (e: "update:modelValue", v: string): void;
  (e: "enter"): void;
}>();

function onInput(e: Event) {
  emit("update:modelValue", (e.target as HTMLInputElement).value);
}
</script>

<style scoped>
.ui-input__control {
  width: 100%;
  height: 40px;
  padding: 0 12px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--border);
  outline: none;
  background: rgba(255, 255, 255, 0.98);
  transition: box-shadow 0.2s ease, border-color 0.2s ease;
}

.ui-input__control:focus {
  border-color: rgba(37, 99, 235, 0.6);
  box-shadow: var(--ring);
}

.ui-input--error .ui-input__control {
  border-color: rgba(220, 38, 38, 0.55);
}
</style>

