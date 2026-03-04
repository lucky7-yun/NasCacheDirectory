<template>
  <div class="page">
    <div class="page__head">
      <div>
        <h2 class="page__title">审批列表</h2>
        <p class="page__sub">统一查看审批状态、评论数与处理进度</p>
      </div>
      <UiButton variant="primary" @click="showCreate = true">发起审批</UiButton>
    </div>

    <UiCard>
      <template #header>
        <div class="toolbar">
          <div class="toolbar__left">
            <UiInput v-model="queryText" placeholder="按标题搜索" />
            <select v-model="statusFilter" class="toolbar__select">
              <option value="all">全部状态</option>
              <option value="pending">待审批</option>
              <option value="approved">已通过</option>
              <option value="rejected">已拒绝</option>
            </select>
          </div>
          <UiButton size="sm" variant="default" @click="load">刷新</UiButton>
        </div>
      </template>

      <div class="table-wrap">
        <table class="table">
          <thead>
            <tr>
              <th>标题</th>
              <th>内容范围</th>
              <th>状态</th>
              <th>发起人</th>
              <th>审批人</th>
              <th>评论数</th>
              <th>创建时间</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in filteredItems" :key="item.id">
              <td class="title-cell">{{ item.title }}</td>
              <td><span class="scope-tag" :class="`scope-tag--${item.scope_type || 'dept'}`">{{ scopeText(item) }}</span></td>
              <td>
                <span class="tag" :class="`status-${item.status || 'unknown'}`">{{ statusText(item.status) }}</span>
              </td>
              <td>{{ userName(item.initiator_id) }}</td>
              <td>{{ userName(item.approver_id) }}</td>
              <td>{{ item.comment_count || 0 }}</td>
              <td>{{ formatTime(item.create_time) }}</td>
              <td>
                <UiButton size="sm" variant="default" @click="view(item.id)">查看详情</UiButton>
              </td>
            </tr>
            <tr v-if="filteredItems.length === 0">
              <td colspan="8" class="empty">暂无数据</td>
            </tr>
          </tbody>
        </table>
      </div>
    </UiCard>

    <UiModal v-if="showCreate" @close="closeCreate">
      <template #title>发起审批</template>
      <div class="form-grid">
        <label class="form-item">
          <span>标题</span>
          <input v-model="form.title" class="form-input" placeholder="请输入审批标题" />
        </label>
        <label class="form-item">
          <span>说明</span>
          <textarea v-model="form.description" class="form-input" rows="4" placeholder="请输入审批说明" />
        </label>
        <label class="form-item">
          <span>审批人</span>
          <select v-model.number="form.approver_id" class="form-input">
            <option :value="null">请选择审批人</option>
            <option v-for="user in users" :key="user.id" :value="user.id">{{ user.nickname || user.username }}</option>
          </select>
        </label>
        <label class="form-item">
          <span>内容范围</span>
          <select v-model="form.scope_type" class="form-input">
            <option value="dept">本部门内容</option>
            <option value="project">本项目内容</option>
          </select>
        </label>
        <label v-if="form.scope_type === 'project'" class="form-item">
          <span>项目</span>
          <select v-model.number="form.project_id" class="form-input">
            <option :value="null">请选择项目</option>
            <option v-for="p in projects" :key="p.id" :value="p.id">{{ p.name }}</option>
          </select>
        </label>
      </div>
      <template #footer>
        <UiButton variant="default" @click="closeCreate">取消</UiButton>
        <UiButton variant="primary" :disabled="!form.title.trim() || !form.approver_id || (form.scope_type === 'project' && !form.project_id)" @click="submit">提交</UiButton>
      </template>
    </UiModal>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { createApproval, getApprovals, getComments } from '@/api/approval'
import { useRoute, useRouter } from 'vue-router'
import UiButton from '@/components/ui/UiButton.vue'
import UiCard from '@/components/ui/UiCard.vue'
import UiInput from '@/components/ui/UiInput.vue'
import UiModal from '@/components/ui/UiModal.vue'
import { getUsers } from '@/api/user'
import { getProjects } from '@/api/project'
import { getDepts } from '@/api/dept'

const items = ref<any[]>([])
const users = ref<any[]>([])
const projects = ref<any[]>([])
const depts = ref<any[]>([])
const usersMap = ref<Record<string, any>>({})
const showCreate = ref(false)
const queryText = ref('')
const statusFilter = ref('all')
const form = ref({
  title: '',
  description: '',
  approver_id: null as number | null,
  scope_type: 'dept' as 'dept' | 'project',
  project_id: null as number | null,
})
const router = useRouter()
const route = useRoute()

const filteredItems = computed(() => {
  const key = queryText.value.trim().toLowerCase()
  return items.value.filter((item) => {
    const hitKeyword = !key || String(item.title || '').toLowerCase().includes(key)
    const hitStatus = statusFilter.value === 'all' || String(item.status || '') === statusFilter.value
    return hitKeyword && hitStatus
  })
})

onMounted(async () => {
  await loadUsers()
  await loadDepts()
  await loadProjects()
  await load()
})

watch(() => route.query.r, async () => {
  await load()
})

async function loadUsers() {
  try {
    users.value = await getUsers()
    const map: Record<string, any> = {}
    for (const user of users.value) {
      map[String(user.id)] = user
    }
    usersMap.value = map
  } catch (_e) {
    users.value = []
    usersMap.value = {}
  }
}

async function loadProjects() {
  try {
    projects.value = await getProjects()
  } catch (_e) {
    projects.value = []
  }
}

async function loadDepts() {
  try {
    depts.value = await getDepts()
  } catch (_e) {
    depts.value = []
  }
}

async function load() {
  items.value = await getApprovals()
  await Promise.all(
    items.value.map(async (item) => {
      try {
        const comments = await getComments(item.id)
        item.comment_count = comments ? comments.length : 0
      } catch (_e) {
        item.comment_count = 0
      }
    }),
  )
}

function userName(id?: number) {
  if (!id) return '-'
  const user = usersMap.value[String(id)]
  if (!user) return String(id)
  return user.nickname || user.username
}

function statusText(status?: string) {
  if (status === 'approved') return '已通过'
  if (status === 'rejected') return '已拒绝'
  if (status === 'pending') return '待审批'
  return '未知'
}

function scopeText(item: any) {
  if (item.scope_type === 'project') {
    const p = projects.value.find((x: any) => Number(x.id) === Number(item.project_id))
    return p ? `本项目 · ${p.name}` : '本项目内容'
  }
  const d = depts.value.find((x: any) => Number(x.id) === Number(item.dept_id))
  return d ? `本部门 · ${d.name}` : '本部门内容'
}

function formatTime(time?: string) {
  if (!time) return '-'
  const date = new Date(time)
  if (Number.isNaN(date.getTime())) return time
  return date.toLocaleString()
}

function view(id: number) {
  router.push({ name: 'ApprovalDetail', params: { id } })
}

function closeCreate() {
  showCreate.value = false
}

async function submit() {
  const payload: any = {
    title: form.value.title,
    description: form.value.description,
    approver_id: form.value.approver_id,
    scope_type: form.value.scope_type,
  }
  if (form.value.scope_type === 'project') {
    payload.project_id = form.value.project_id
    payload.target_type = 'project'
    payload.target_id = form.value.project_id
  }
  await createApproval(payload)
  form.value = { title: '', description: '', approver_id: null, scope_type: 'dept', project_id: null }
  showCreate.value = false
  await load()
}
</script>

<style scoped>
.page__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  margin-bottom: 14px;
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

.toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.toolbar__left {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.toolbar__select {
  height: 40px;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 0 10px;
  background: #fff;
}

.table-wrap {
  overflow-x: auto;
}

.table {
  width: 100%;
  border-collapse: collapse;
}

.table th,
.table td {
  padding: 12px 10px;
  border-bottom: 1px solid var(--border);
  text-align: left;
  white-space: nowrap;
}

.table th {
  color: var(--muted);
  font-size: 12px;
  font-weight: 600;
}

.title-cell {
  max-width: 280px;
  overflow: hidden;
  text-overflow: ellipsis;
}

.tag {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border-radius: 999px;
  padding: 2px 10px;
  font-size: 12px;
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

.status-approved {
  background: #e6ffed;
  color: #1f8a3d;
}

.status-rejected {
  background: #ffe6e6;
  color: #b32d2d;
}

.status-pending {
  background: #fff8e6;
  color: #a77b00;
}

.status-unknown {
  background: #f0f0f0;
  color: #333;
}

.empty {
  color: var(--muted);
  text-align: center;
}

.form-grid {
  display: grid;
  gap: 12px;
}

.form-item {
  display: grid;
  gap: 6px;
}

.form-item span {
  font-size: 13px;
  color: var(--muted);
}

.form-input {
  width: 100%;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 10px 12px;
  outline: none;
}

.form-input:focus {
  border-color: rgba(37, 99, 235, 0.6);
  box-shadow: var(--ring);
}
</style>
