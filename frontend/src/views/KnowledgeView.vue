<template>
  <div class="page">
    <div class="page__head">
      <h2>{{ item.title }}</h2>
    </div>
    <div class="content" v-html="item.content"></div>
    <div v-if="item.file_path">
      <a :href="item.file_path" target="_blank">下载附件</a>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { getKnowledge } from '@/api/knowledge'
import { useRoute } from 'vue-router'

const route = useRoute()
const item = ref<any>({})

onMounted(async () => {
  const id = Number(route.params.id)
  item.value = await getKnowledge(id)
})
</script>

<style scoped>
.content { padding:12px; background:#fff; border-radius:6px }
</style>
