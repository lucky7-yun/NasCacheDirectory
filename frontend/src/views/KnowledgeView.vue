<template>
  <div class="page">
    <div class="page__head">
      <div>
        <h2 class="page__title">{{ item.title || '知识详情' }}</h2>
        <p class="page__sub">作者: {{ item.creator_id || '-' }} · 更新时间: {{ item.update_time || '-' }}</p>
      </div>
      <UiButton variant="default" @click="goBack">返回列表</UiButton>
    </div>

    <UiCard>
      <div class="content" v-html="item.content || '暂无内容'" />
      <div class="attachment" v-if="item.file_path">
        <UiButton size="sm" variant="default" @click="download(item.file_path)">下载附件</UiButton>
      </div>
    </UiCard>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { getKnowledge } from '@/api/knowledge'
import { useRoute, useRouter } from 'vue-router'
import UiCard from '@/components/ui/UiCard.vue'
import UiButton from '@/components/ui/UiButton.vue'

const route = useRoute()
const router = useRouter()
const item = ref<any>({})

onMounted(async () => {
  const id = Number(route.params.id)
  item.value = await getKnowledge(id)
})

function goBack() {
  router.push({ name: 'KnowledgeList' })
}

function download(path: string) {
  if (!path) return
  window.open(path.replace(/\\/g, '/'))
}
</script>

<style scoped>
.page__head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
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

.content {
  line-height: 1.8;
  color: var(--text);
  word-break: break-word;
}

.attachment {
  margin-top: 12px;
  border-top: 1px solid var(--border);
  padding-top: 12px;
}
</style>
