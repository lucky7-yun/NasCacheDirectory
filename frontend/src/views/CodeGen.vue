<template>
  <div class="page">
    <div class="page__head">
      <h2>代码生成器（原型）</h2>
    </div>
    <div>
      <label>模型名 <input v-model="model"/></label>
      <button @click="gen">生成</button>
    </div>
    <pre v-if="result">{{ result }}</pre>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { generateCode } from '@/api/codegen'

const model = ref('')
const result = ref('')

async function gen() {
  const r: any = await generateCode(model.value)
  result.value = r.template || JSON.stringify(r, null, 2)
}
</script>

<style scoped>
pre { background:#f8f8f8; padding:12px; border-radius:6px }
</style>
