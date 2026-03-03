<template>
  <div class="page">
    <div class="page__head">
      <div>
        <h2 class="page__title">代码生成器</h2>
        <p class="page__sub">输入模型名，快速生成模板代码</p>
      </div>
    </div>

    <UiCard>
      <div class="form-row">
        <div class="field">
          <label>模型名</label>
          <input v-model="model" placeholder="例如: UserProfile" />
        </div>
        <UiButton variant="primary" :disabled="!model.trim()" @click="gen">生成</UiButton>
      </div>
      <div v-if="errorMsg" class="error">{{ errorMsg }}</div>
      <pre v-if="result" class="result">{{ result }}</pre>
      <div v-else class="placeholder">尚未生成代码</div>
    </UiCard>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { generateCode } from '@/api/codegen'
import UiButton from '@/components/ui/UiButton.vue'
import UiCard from '@/components/ui/UiCard.vue'

const model = ref('')
const result = ref('')
const errorMsg = ref('')

async function gen() {
  errorMsg.value = ''
  try {
    const r: any = await generateCode(model.value)
    result.value = r.template || JSON.stringify(r, null, 2)
  } catch (e: any) {
    errorMsg.value = e?.response?.data?.detail || '生成失败'
  }
}
</script>

<style scoped>
.page__head {
  margin-bottom: 12px;
}

.page__title {
  margin: 0;
  font-size: 20px;
}

.page__sub {
  margin: 6px 0 0;
  color: var(--muted);
  font-size: 13px;
}

.form-row {
  display: flex;
  gap: 10px;
  align-items: end;
}

.field {
  flex: 1;
  display: grid;
  gap: 6px;
}

.field label {
  color: var(--muted);
  font-size: 13px;
}

.field input {
  height: 40px;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 0 12px;
}

.error {
  margin-top: 10px;
  color: var(--danger);
}

.placeholder {
  margin-top: 12px;
  color: var(--muted);
}

.result {
  margin-top: 12px;
  background: #f8fafc;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 12px;
  white-space: pre-wrap;
  word-break: break-word;
}
</style>
