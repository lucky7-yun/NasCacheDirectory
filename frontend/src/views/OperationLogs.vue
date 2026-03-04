<template>
  <div class="page">
    <div class="page__head">
      <div>
        <h2 class="page__title">操作日志</h2>
        <p class="page__sub">按方法、路径、用户进行日志筛选与导出</p>
      </div>
    </div>

    <UiCard>
      <template #header>
        <div class="filters">
          <label>
            <span>方法</span>
            <select v-model="q.method">
              <option value="">全部</option>
              <option>GET</option>
              <option>POST</option>
              <option>PUT</option>
              <option>DELETE</option>
            </select>
          </label>
          <label>
            <span>路径</span>
            <input v-model="q.path" placeholder="/api/v1/projects" />
          </label>
          <label>
            <span>用户 ID</span>
            <input v-model.number="q.user_id" type="number" />
          </label>
          <label>
            <span>内容范围</span>
            <select v-model="q.scope_type">
              <option value="">全部</option>
              <option value="dept">本部门内容</option>
              <option value="project">本项目内容</option>
            </select>
          </label>
          <div class="filter-actions">
            <UiButton size="sm" variant="default" @click="apply">筛选</UiButton>
            <UiButton size="sm" variant="default" @click="reset">重置</UiButton>
            <UiButton v-if="isSuper" size="sm" variant="primary" @click="exportCsv">导出 CSV</UiButton>
          </div>
        </div>
      </template>

      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>方法</th>
              <th>路径</th>
              <th>状态码</th>
              <th>用户</th>
              <th>内容范围</th>
              <th>时间</th>
              <th>详情</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="log in items" :key="log.id">
              <td>{{ log.id }}</td>
              <td><span class="method" :class="`method-${String(log.method || '').toLowerCase()}`">{{ log.method }}</span></td>
              <td class="path">{{ log.path }}</td>
              <td>{{ log.status_code }}</td>
              <td>{{ userText(log.user_id) }}</td>
              <td><span class="scope-tag" :class="`scope-tag--${log.scope_type || 'dept'}`">{{ scopeText(log) }}</span></td>
              <td>{{ log.create_time || '-' }}</td>
              <td class="detail">{{ log.detail || '-' }}</td>
            </tr>
            <tr v-if="items.length === 0">
              <td colspan="8" class="empty">暂无数据</td>
            </tr>
          </tbody>
        </table>
      </div>
    </UiCard>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { getLogs } from '@/api/logs'
import { OperationLog } from '@/api/logs'
import UiButton from '@/components/ui/UiButton.vue'
import UiCard from '@/components/ui/UiCard.vue'
import { getDepts } from '@/api/dept'
import { getProjects } from '@/api/project'


import { getUsers } from '@/api/user'
import { getCurrentUserIdFromToken } from '@/utils/jwt'
const items = ref<any[]>([])
const depts = ref<any[]>([])
const projects = ref<any[]>([])
const usersMap = ref<Record<string, any>>({})
const q = ref<any>({ method: '', path: '', user_id: null, scope_type: '' })
const isSuper = ref(false)

onMounted(async () => {
  await loadMeta()
  await load()
  // RBAC: 判断当前用户是否超级管理员
  try {
    const users = await getUsers()
    const me = getCurrentUserIdFromToken()
    const cu = users.find((x:any)=>Number(x.id)===Number(me))
    isSuper.value = !!(cu && cu.is_super)
  } catch(e) { isSuper.value = false }
})

async function loadMeta() {
  try {
    const [deptList, projectList, users] = await Promise.all([getDepts(), getProjects(), getUsers()])
    depts.value = deptList || []
    projects.value = projectList || []
    const map: Record<string, any> = {}
    for (const u of users || []) map[String(u.id)] = u
    usersMap.value = map
  } catch {
    depts.value = []
    projects.value = []
    usersMap.value = {}
  }
}

  function buildParams() {
    const params: Record<string, any> = {}
    if (q.value.method) params.method = q.value.method
    if (q.value.path) params.path = q.value.path
    if (q.value.user_id) params.user_id = q.value.user_id
    if (q.value.scope_type) params.scope_type = q.value.scope_type
    return params
  }

async function load(params?: Record<string, any>) { items.value = await getLogs(params) }

async function apply() {
  const params = buildParams()
  await load(params)
}

async function reset() {
  q.value = { method: '', path: '', user_id: null, scope_type: '' }
  await load()
}

function scopeText(log: any) {
  if (log.scope_type === 'project') {
    const p = projects.value.find((x: any) => Number(x.id) === Number(log.project_id))
    return p ? `本项目 · ${p.name}` : '本项目内容'
  }
  const d = depts.value.find((x: any) => Number(x.id) === Number(log.dept_id))
  return d ? `本部门 · ${d.name}` : '本部门内容'
}

function userText(userId?: number) {
  if (!userId) return '-'
  const user = usersMap.value[String(userId)]
  if (!user) return String(userId)
  return user.nickname || user.username || String(userId)
}

function toCsv(rows: OperationLog[]) {
  const header = ['id','user_id','path','method','status_code','scope_type','dept_id','project_id','detail','create_time']
  const lines = [header.join(',')]
  for (const r of rows) {
    const vals = [
      r.id,
      r.user_id ?? '',
      `"${(r.path||'').replace(/"/g,'""')}"`,
      r.method,
      r.status_code ?? '',
      r.scope_type || '',
      r.dept_id ?? '',
      r.project_id ?? '',
      `"${(r.detail||'').replace(/"/g,'""')}"`,
      `"${r.create_time||''}"`,
    ]
    lines.push(vals.join(','))
  }
  return lines.join('\n')
}

async function exportCsv() {
  const params = buildParams()
  const rows = await getLogs(params)
  const csv = toCsv(rows)
  const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = 'operation_logs.csv'
  document.body.appendChild(a)
  a.click()
  a.remove()
  URL.revokeObjectURL(url)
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
  font-size: 13px;
  color: var(--muted);
}

.filters {
  display: grid;
  gap: 10px;
  grid-template-columns: repeat(4, minmax(0, 1fr)) auto;
  align-items: end;
}

.filters label {
  display: grid;
  gap: 6px;
}

.filters span {
  font-size: 12px;
  color: var(--muted);
}

.filters input,
.filters select {
  width: 100%;
  height: 36px;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 0 10px;
}

.filter-actions {
  display: flex;
  gap: 8px;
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

.path,
.detail {
  max-width: 320px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.method {
  display: inline-flex;
  padding: 2px 8px;
  border-radius: 999px;
  font-size: 12px;
}

.method-post,
.method-put,
.method-delete {
  background: rgba(37, 99, 235, 0.12);
  color: var(--primary);
}

.method-get {
  background: rgba(15, 23, 42, 0.08);
  color: var(--text);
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

.empty {
  color: var(--muted);
  text-align: center;
}

@media (max-width: 1080px) {
  .filters {
    grid-template-columns: 1fr;
  }
}
</style>
