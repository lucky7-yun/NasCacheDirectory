<template>
  <div class="page">
    <div class="page__head">
      <h2>审批流</h2>
      <button @click="showCreate = true">发起审批</button>
    </div>

    <div class="list">
      <div v-for="a in items" :key="a.id" class="item">
        <div class="title">{{ a.title }}</div>
        <div class="meta">
          <span :class="['tag', 'status-' + (a.status || 'unknown')]">状态: {{ a.status || '-' }}</span>
          <span>发起人: {{ (usersMap[a.initiator_id] && (usersMap[a.initiator_id].nickname || usersMap[a.initiator_id].username)) || a.initiator_id }}</span>
          <span>审批人: {{ (usersMap[a.approver_id] && (usersMap[a.approver_id].nickname || usersMap[a.approver_id].username)) || (a.approver_id || '-') }}</span>
          <span>评论: {{ a.comment_count || 0 }}</span>
        </div>
        <div class="actions">
          <button @click="view(a.id)">查看</button>
        </div>
      </div>
    </div>

    <div v-if="showCreate" class="modal">
      <div class="modal-content">
        <h3>发起审批</h3>
        <label>标题 <input v-model="form.title"/></label>
        <label>说明 <textarea v-model="form.description"></textarea></label>
        <label>审批人
          <select v-model.number="form.approver_id">
            <option :value="null">请选择</option>
            <option v-for="u in users" :key="u.id" :value="u.id">{{ u.nickname || u.username }}</option>
          </select>
        </label>
        <div class="actions">
          <button @click="submit">提交</button>
          <button @click="showCreate=false">取消</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { getApprovals, createApproval } from '@/api/approval'
import { useRouter } from 'vue-router'

const items = ref<any[]>([])
const showCreate = ref(false)
const form = ref({ title: '', description: '', approver_id: null })
const users = ref<any[]>([])
const usersMap = ref<Record<string, any>>({})
const router = useRouter()

import { getComments } from '@/api/approval'

async function load() {
  items.value = await getApprovals();
  // fetch comment counts
  await buildUsersMap()
  await Promise.all(items.value.map(async (it: any) => {
    try {
      const cs: any[] = await getComments(it.id)
      it.comment_count = cs ? cs.length : 0
    } catch (e) {
      it.comment_count = 0
    }
  }))
}
async function loadUsers() { try { users.value = await (await import('@/api/user')).getUsers(); buildUsersMap() } catch(e) { users.value = [] } }

function buildUsersMap() {
  const m: Record<string, any> = {}
  for (const u of users.value) m[String(u.id)] = u
  usersMap.value = m
}
function view(id: number) { router.push({ name: 'ApprovalDetail', params: { id } }) }
async function submit() {
  await createApproval(form.value)
  showCreate.value = false
  form.value = { title: '', description: '', approver_id: null }
  await load()
}

onMounted(() => { load(); loadUsers() })

// reload when ApprovalDetail redirects back with query param
import { useRoute } from 'vue-router'
const route = useRoute()
watch(() => route.query.r, () => { load() })
</script>

<style scoped>
.item { padding:8px; border-bottom:1px solid #eee }
.modal { position:fixed; inset:0; display:flex; align-items:center; justify-content:center; background:rgba(0,0,0,0.3) }
.modal-content { background:#fff; padding:16px; border-radius:6px; width:480px }
.tag { display:inline-block; padding:4px 8px; border-radius:4px; margin-right:8px }
.status-approved { background:#e6ffed; color:#1f8a3d }
.status-rejected { background:#ffe6e6; color:#b32d2d }
.status-pending { background:#fff8e6; color:#a77b00 }
.status-unknown { background:#f0f0f0; color:#333 }
</style>
