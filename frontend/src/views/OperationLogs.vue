<template>
  <div class="page">
    <div class="page__head">
      <h2>操作日志</h2>
    </div>
      <div class="filters">
        <label>方法:
          <select v-model="q.method">
            <option value="">全部</option>
            <option>GET</option>
            <option>POST</option>
            <option>PUT</option>
            <option>DELETE</option>
          </select>
        </label>
        <label>路径: <input v-model="q.path" placeholder="/api/v1/projects"/></label>
        <label>用户 ID: <input v-model.number="q.user_id" type="number"/></label>
        <button @click="apply">筛选</button>
        <button @click="reset">重置</button>
        <button v-if="isSuper" @click="exportCsv">导出 CSV</button>
      </div>

      <div class="list">
        <div v-for="l in items" :key="l.id" class="item">
          <div><strong>{{ l.method }}</strong> {{ l.path }} ({{ l.status_code }})</div>
          <div class="meta">用户: {{ l.user_id || '-' }} | 时间: {{ l.create_time }}</div>
          <pre v-if="l.detail" class="detail">{{ l.detail }}</pre>
        </div>
      </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
  import { getLogs } from '@/api/logs'
  import { OperationLog } from '@/api/logs'


import { getUsers } from '@/api/user'
import { getCurrentUserIdFromToken } from '@/utils/jwt'
const items = ref<any[]>([])
const q = ref<any>({ method: '', path: '', user_id: null })
const isSuper = ref(false)

onMounted(async () => {
  await load()
  // RBAC: 判断当前用户是否超级管理员
  try {
    const users = await getUsers()
    const me = getCurrentUserIdFromToken()
    const cu = users.find((x:any)=>Number(x.id)===Number(me))
    isSuper.value = !!(cu && cu.is_super)
  } catch(e) { isSuper.value = false }
})

  function buildParams() {
    const params: Record<string, any> = {}
    if (q.value.method) params.method = q.value.method
    if (q.value.path) params.path = q.value.path
    if (q.value.user_id) params.user_id = q.value.user_id
    return params
  }

async function load(params?: Record<string, any>) { items.value = await getLogs(params) }

onMounted(load)

async function apply() {
  const params = buildParams()
  await load(params)
}

async function reset() {
  q.value = { method: '', path: '', user_id: null }
  await load()
}

function toCsv(rows: OperationLog[]) {
  const header = ['id','user_id','path','method','status_code','detail','create_time']
  const lines = [header.join(',')]
  for (const r of rows) {
    const vals = [r.id, r.user_id ?? '', `"${(r.path||'').replace(/"/g,'""')}"`, r.method, r.status_code ?? '', `"${(r.detail||'').replace(/"/g,'""')}"`, `"${r.create_time||''}"`]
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
.item { padding:8px; border-bottom:1px solid #eee }
.detail { background:#f8f8f8; padding:8px; border-radius:4px }
</style>
