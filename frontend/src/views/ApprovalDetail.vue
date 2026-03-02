<template>
  <div class="page">
    <div class="page__head">
      <h2>审批详情</h2>
    </div>
    <div class="content">
      <h3>{{ item.title }}</h3>
      <div>{{ item.description }}</div>
      <div>状态: {{ item.status }}</div>
      <div>发起人: {{ initiatorName || item.initiator_id }}</div>
      <div>审批人: {{ approverName || item.approver_id || '-' }}</div>
      <div v-if="canApprove">
        <button @click="approve">通过</button>
        <button @click="reject">拒绝</button>
      </div>
      <div style="margin-top:16px">
        <h4>历史与评论</h4>
        <div v-if="comments.length===0">暂无评论</div>
        <ul>
          <li v-for="c in comments" :key="c.id" style="display:flex; gap:8px; align-items:flex-start; padding:8px 0; border-bottom:1px solid #f0f0f0">
            <div style="width:40px;">
              <div class="avatar">{{ c.user_initial }}</div>
            </div>
            <div style="flex:1">
              <div><strong>{{ c.user_display }}</strong> <em style="color:#888; font-size:12px; margin-left:8px">{{ c.create_time_display }}</em></div>
              <div style="margin-top:6px">{{ c.content }}</div>
            </div>
          </li>
        </ul>
        <div style="margin-top:8px">
          <textarea v-model="newComment" rows="3" style="width:100%"></textarea>
          <button @click="sendComment" style="margin-top:6px">发送评论</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { getApproval, updateApproval } from '@/api/approval'
import { getCurrentUserIdFromToken } from '@/utils/jwt'
import { useRoute, useRouter } from 'vue-router'
import { getUsers } from '@/api/user'

const route = useRoute()
const router = useRouter()
const item = ref<any>({})
const comments = ref<any[]>([])
const newComment = ref('')
const canApprove = ref(false)
const initiatorName = ref<string | null>(null)
const approverName = ref<string | null>(null)
const usersMap = ref<Record<string, any>>({})

onMounted(async () => {
  const id = Number(route.params.id)
  item.value = await getApproval(id)
  // simple check: allow showing approve buttons only if current user is approver
  const me = getCurrentUserIdFromToken()
  canApprove.value = !!item.value.approver_id && me !== null && item.value.approver_id === me
  // try to resolve user names
  try {
    const us = await getUsers()
    const m: Record<string, any> = {}
    for (const u of us) m[String(u.id)] = u
    initiatorName.value = m[String(item.value.initiator_id)] ? (m[String(item.value.initiator_id)].nickname || m[String(item.value.initiator_id)].username) : item.value.initiator_id
    approverName.value = m[String(item.value.approver_id)] ? (m[String(item.value.approver_id)].nickname || m[String(item.value.approver_id)].username) : item.value.approver_id
    usersMap.value = m
  } catch (e) {
    initiatorName.value = item.value.initiator_id
    approverName.value = item.value.approver_id
  }
  await loadComments()
})

async function loadComments() {
  try {
    const id = Number(route.params.id)
    const res = await (await import('@/api/approval')).getComments(id)
    // map user id to display name and format time
    comments.value = (res || []).map((c: any) => {
      const user = usersMap.value[String(c.user_id)]
      const display = user ? (user.nickname || user.username) : String(c.user_id)
      const initial = display && String(display).trim().length ? String(display).trim().charAt(0).toUpperCase() : '?'
      return {
        ...c,
        user_display: display,
        user_initial: initial,
        create_time_display: c.create_time ? timeAgo(new Date(c.create_time)) : c.create_time,
      }
    })
  } catch (e) {
    comments.value = []
  }
}

function timeAgo(d: Date) {
  const now = new Date()
  const sec = Math.floor((now.getTime() - d.getTime()) / 1000)
  if (sec < 60) return `${sec} 秒前`
  const min = Math.floor(sec / 60)
  if (min < 60) return `${min} 分钟前`
  const hr = Math.floor(min / 60)
  if (hr < 24) return `${hr} 小时前`
  const days = Math.floor(hr / 24)
  if (days < 30) return `${days} 天前`
  return d.toLocaleString()
}

async function approve() {
  await updateApproval(Number(route.params.id), { status: 'approved' })
  router.push({ name: 'ApprovalList', query: { r: Date.now() } })
}

async function reject() {
  await updateApproval(Number(route.params.id), { status: 'rejected' })
  router.push({ name: 'ApprovalList', query: { r: Date.now() } })
}

async function sendComment() {
  if (!newComment.value || !newComment.value.trim()) return
  const id = Number(route.params.id)
  await (await import('@/api/approval')).postComment(id, { content: newComment.value })
  newComment.value = ''
  await loadComments()
}
</script>

<style scoped>
.content { padding:12px; background:#fff; border-radius:6px }
.avatar { width:36px; height:36px; border-radius:50%; background:#eee; display:flex; align-items:center; justify-content:center; font-weight:600; color:#333 }
</style>
