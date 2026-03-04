<template>
  <div class="page">
    <div class="page__head">
      <div>
        <h2 class="page__title">{{ item.title || '知识详情' }}</h2>
        <p class="page__sub">作者: {{ authorDisplay }} · 范围: {{ scopeDisplay }} · 更新时间: {{ item.update_time || '-' }}</p>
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
import { getDepts } from '@/api/dept'
import { getProjects } from '@/api/project'
import { getUsers } from '@/api/user'
import { useRoute, useRouter } from 'vue-router'
import UiCard from '@/components/ui/UiCard.vue'
import UiButton from '@/components/ui/UiButton.vue'

const route = useRoute()
const router = useRouter()
const item = ref<any>({})
const scopeDisplay = ref<string>('-')
const authorDisplay = ref<string>('-')

onMounted(async () => {
  const id = Number(route.params.id)
  const [knowledge, depts, projects, users] = await Promise.all([getKnowledge(id), getDepts(), getProjects(), getUsers()])
  item.value = knowledge
  const deptMap: Record<string, any> = {}
  const projectMap: Record<string, any> = {}
  for (const d of depts) deptMap[String(d.id)] = d
  for (const p of projects) projectMap[String(p.id)] = p
  const userMap: Record<string, any> = {}
  for (const u of users || []) userMap[String(u.id)] = u
  const au = userMap[String(knowledge?.creator_id)]
  authorDisplay.value = au ? (au.nickname || au.username || String(knowledge?.creator_id || '-')) : String(knowledge?.creator_id || '-')
  if (knowledge?.scope_type === 'project') {
    const p = projectMap[String(knowledge?.project_id)]
    scopeDisplay.value = p ? `本项目内容（${p.name}）` : `本项目内容（#${knowledge?.project_id || '-'}）`
  } else {
    const d = deptMap[String(knowledge?.dept_id)]
    scopeDisplay.value = d ? `本部门内容（${d.name}）` : `本部门内容（#${knowledge?.dept_id || '-'}）`
  }
})

function goBack() {
  router.push({ name: 'KnowledgeList' })
}

function download(path: string) {
  if (!path) return
  if (/^https?:\/\//i.test(path)) {
    window.open(path)
    return
  }
  const normalized = path.replace(/\\/g, '/')
  if (normalized.startsWith('/static/')) {
    const base = (import.meta as any).env?.VITE_API_BASE_URL || 'http://127.0.0.1:8000'
    window.open(`${base}${normalized}`)
    return
  }
  window.open(normalized)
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
