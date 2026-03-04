<template>
  <div class="page">
    <div class="page__head">
      <div>
        <h2 class="page__title">知识库</h2>
        <p class="page__sub">维护知识文档并支持附件上传</p>
      </div>
      <UiButton variant="primary" @click="showUpload = true">上传文档</UiButton>
    </div>

    <UiCard>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>标题</th>
              <th>内容范围</th>
              <th>作者</th>
              <th>更新时间</th>
              <th>附件</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in items" :key="item.id">
              <td class="title-cell">{{ item.title }}</td>
              <td><span class="scope-tag" :class="`scope-tag--${item.scope_type || 'dept'}`">{{ scopeText(item) }}</span></td>
              <td>{{ userText(item.creator_id) }}</td>
              <td>{{ item.update_time || '-' }}</td>
              <td>{{ item.file_path ? '有' : '无' }}</td>
              <td class="ops">
                <UiButton size="sm" variant="default" @click="view(item.id)">查看</UiButton>
                <UiButton v-if="item.file_path" size="sm" variant="default" @click="download(item.file_path)">下载</UiButton>
              </td>
            </tr>
            <tr v-if="items.length === 0">
              <td colspan="6" class="empty">暂无数据</td>
            </tr>
          </tbody>
        </table>
      </div>
    </UiCard>

    <UiModal v-if="showUpload" @close="showUpload = false">
      <template #title>上传文档</template>
      <form class="form" @submit.prevent="submit">
        <label class="form-item">
          <span>标题</span>
          <input v-model="form.title" type="text" placeholder="请输入标题" />
        </label>
        <label class="form-item">
          <span>内容</span>
          <textarea v-model="form.content" rows="5" placeholder="请输入内容" />
        </label>
        <label class="form-item">
          <span>文件</span>
          <input ref="fileInput" type="file" />
        </label>
        <label class="form-item">
          <span>内容范围</span>
          <select v-model="form.scope_type" class="form-control">
            <option value="dept">本部门内容</option>
            <option value="project">本项目内容</option>
          </select>
        </label>
        <label v-if="form.scope_type === 'project'" class="form-item">
          <span>项目</span>
          <select v-model.number="form.project_id" class="form-control">
            <option :value="null">请选择项目</option>
            <option v-for="p in projects" :key="p.id" :value="p.id">{{ p.name }}</option>
          </select>
        </label>
      </form>
      <template #footer>
        <UiButton variant="default" @click="showUpload = false">取消</UiButton>
        <UiButton variant="primary" :disabled="!form.title.trim() || (form.scope_type === 'project' && !form.project_id)" @click="submit">上传</UiButton>
      </template>
    </UiModal>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { getKnowledgeList, uploadKnowledge } from '@/api/knowledge'
import { getProjects } from '@/api/project'
import { getDepts } from '@/api/dept'
import { getUsers } from '@/api/user'
import { useRouter } from 'vue-router'
import UiCard from '@/components/ui/UiCard.vue'
import UiButton from '@/components/ui/UiButton.vue'
import UiModal from '@/components/ui/UiModal.vue'

const items = ref<any[]>([])
const projects = ref<any[]>([])
const depts = ref<any[]>([])
const usersMap = ref<Record<string, any>>({})
const showUpload = ref(false)
const form = ref({ title: '', content: '', scope_type: 'dept' as 'dept' | 'project', project_id: null as number | null })
const fileInput = ref<HTMLInputElement | null>(null)
const router = useRouter()

async function load() {
  items.value = await getKnowledgeList()
}

async function loadProjects() {
  try {
    projects.value = await getProjects()
  } catch {
    projects.value = []
  }
}

async function loadDepts() {
  try {
    depts.value = await getDepts()
  } catch {
    depts.value = []
  }
}

async function loadUsers() {
  try {
    const users = await getUsers()
    const map: Record<string, any> = {}
    for (const user of users || []) map[String(user.id)] = user
    usersMap.value = map
  } catch {
    usersMap.value = {}
  }
}

function view(id: number) {
  router.push({ name: 'KnowledgeView', params: { id } })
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

async function submit() {
  const fd = new FormData()
  fd.append('title', form.value.title)
  fd.append('content', form.value.content)
  fd.append('scope_type', form.value.scope_type)
  if (form.value.scope_type === 'project' && form.value.project_id) {
    fd.append('project_id', String(form.value.project_id))
  }
  const f = fileInput.value?.files?.[0]
  if (f) fd.append('file', f)
  await uploadKnowledge(fd)
  showUpload.value = false
  form.value.title = ''
  form.value.content = ''
  form.value.scope_type = 'dept'
  form.value.project_id = null
  await load()
}

function scopeText(item: any) {
  if (item.scope_type === 'project') {
    const p = projects.value.find((x: any) => Number(x.id) === Number(item.project_id))
    return p ? `本项目 · ${p.name}` : '本项目内容'
  }
  const d = depts.value.find((x: any) => Number(x.id) === Number(item.dept_id))
  return d ? `本部门 · ${d.name}` : '本部门内容'
}

function userText(userId?: number) {
  if (!userId) return '-'
  const user = usersMap.value[String(userId)]
  if (!user) return String(userId)
  return user.nickname || user.username || String(userId)
}

onMounted(async () => {
  await loadUsers()
  await loadDepts()
  await loadProjects()
  await load()
})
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

.table-wrap {
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
}

th,
td {
  border-bottom: 1px solid var(--border);
  padding: 10px;
  text-align: left;
}

th {
  color: var(--muted);
  font-size: 12px;
}

.title-cell {
  min-width: 200px;
}

.ops {
  display: flex;
  gap: 8px;
}

.empty {
  text-align: center;
  color: var(--muted);
}

.form {
  display: grid;
  gap: 10px;
}

.form-item {
  display: grid;
  gap: 6px;
}

.form-item span {
  color: var(--muted);
  font-size: 13px;
}

.form-item input,
.form-item textarea,
.form-control {
  width: 100%;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 8px 10px;
}

.scope-tag {
  display: inline-flex;
  align-items: center;
  border-radius: 999px;
  padding: 2px 10px;
  font-size: 12px;
}

.scope-tag--project {
  background: rgba(37, 99, 235, 0.12);
  color: var(--primary);
}

.scope-tag--dept,
.scope-tag-- {
  background: rgba(15, 23, 42, 0.08);
  color: var(--text);
}
</style>
