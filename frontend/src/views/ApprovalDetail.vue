<template>
  <div class="page">
    <div class="page__head">
      <div>
        <h2 class="page__title">审批详情</h2>
        <p class="page__sub">查看审批信息、处理审批结果与协同评论</p>
      </div>
      <UiButton size="sm" variant="default" @click="goBack">返回列表</UiButton>
    </div>

    <div class="approval-grid">
      <UiCard class="panel panel--left">
        <template #header>审批信息</template>
        <div class="info-list">
          <div class="info-row">
            <span class="info-label">标题</span>
            <span class="info-value">{{ item.title || '-' }}</span>
          </div>
          <div class="info-row">
            <span class="info-label">描述</span>
            <span class="info-value">{{ item.description || '-' }}</span>
          </div>
          <div class="info-row">
            <span class="info-label">状态</span>
            <span class="info-value">{{ item.status || '-' }}</span>
          </div>
          <div class="info-row">
            <span class="info-label">内容范围</span>
            <span class="info-value">{{ scopeDisplay }}</span>
          </div>
          <div class="info-row">
            <span class="info-label">发起人</span>
            <span class="info-value">{{ initiatorName || item.initiator_id || '-' }}</span>
          </div>
          <div class="info-row">
            <span class="info-label">审批人</span>
            <span class="info-value">{{ approverName || item.approver_id || '-' }}</span>
          </div>
        </div>

        <template #footer>
          <div class="actions" v-if="canApprove">
            <UiButton variant="primary" @click="approve">通过</UiButton>
            <UiButton variant="danger" @click="reject">拒绝</UiButton>
          </div>
          <div class="actions-hint" v-else>当前审批单无需你处理</div>
        </template>
      </UiCard>

      <UiCard class="panel panel--right">
        <template #header>历史与评论</template>
        <div v-if="comments.length === 0" class="empty">暂无评论</div>

        <ul v-else class="comment-list">
          <li v-for="c in comments" :key="c.id" class="comment-item">
            <div class="comment-avatar-wrap">
              <img v-if="c.user_avatar" :src="c.user_avatar" class="avatar" />
              <div v-else class="avatar">{{ c.user_initial }}</div>
            </div>
            <div class="comment-main">
              <div class="comment-meta">
                <strong>{{ c.user_display }}</strong>
                <span>{{ c.create_time_display }}</span>
              </div>
              <div class="comment-content">{{ c.content }}</div>
            </div>
          </li>
        </ul>

        <div class="comment-editor">
          <label class="editor-label">发表评论</label>
          <textarea v-model="newComment" rows="4" class="editor-input" placeholder="请输入评论内容" />
          <div class="editor-actions">
            <UiButton variant="primary" :disabled="!newComment.trim()" @click="sendComment">发送评论</UiButton>
          </div>
        </div>
      </UiCard>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { md5 } from '@/utils/md5'
import { getApproval, updateApproval, getComments, postComment } from '@/api/approval'
import { getCurrentUserIdFromToken } from '@/utils/jwt'
import { useRoute, useRouter } from 'vue-router'
import { getUsers } from '@/api/user'
import { getDepts } from '@/api/dept'
import { getProjects } from '@/api/project'
import UiCard from '@/components/ui/UiCard.vue'
import UiButton from '@/components/ui/UiButton.vue'

const route = useRoute()
const router = useRouter()
const item = ref<any>({})
const comments = ref<any[]>([])
const newComment = ref('')
const canApprove = ref(false)
const initiatorName = ref<string | null>(null)
const approverName = ref<string | null>(null)
const usersMap = ref<Record<string, any>>({})
const deptsMap = ref<Record<string, any>>({})
const projectsMap = ref<Record<string, any>>({})
const scopeDisplay = ref<string>('-')

onMounted(async () => {
  const id = Number(route.params.id)
  item.value = await getApproval(id)
  const me = getCurrentUserIdFromToken()
  canApprove.value = !!item.value.approver_id && me !== null && item.value.approver_id === me
  try {
    const [us, depts, projects] = await Promise.all([getUsers(), getDepts(), getProjects()])
    const m: Record<string, any> = {}
    for (const u of us) m[String(u.id)] = u
    const dm: Record<string, any> = {}
    for (const d of depts) dm[String(d.id)] = d
    const pm: Record<string, any> = {}
    for (const p of projects) pm[String(p.id)] = p
    initiatorName.value = m[String(item.value.initiator_id)] ? (m[String(item.value.initiator_id)].nickname || m[String(item.value.initiator_id)].username) : item.value.initiator_id
    approverName.value = m[String(item.value.approver_id)] ? (m[String(item.value.approver_id)].nickname || m[String(item.value.approver_id)].username) : item.value.approver_id
    usersMap.value = m
    deptsMap.value = dm
    projectsMap.value = pm
    scopeDisplay.value = getScopeDisplay(item.value)
  } catch (e) {
    initiatorName.value = item.value.initiator_id
    approverName.value = item.value.approver_id
    scopeDisplay.value = getScopeDisplay(item.value)
  }
  await loadComments()
})

function getScopeDisplay(approval: any) {
  if (approval?.scope_type === 'project') {
    const p = projectsMap.value[String(approval?.project_id)]
    return p ? `本项目内容（${p.name}）` : `本项目内容（#${approval?.project_id || '-'}）`
  }
  const d = deptsMap.value[String(approval?.dept_id)]
  return d ? `本部门内容（${d.name}）` : `本部门内容（#${approval?.dept_id || '-'}）`
}

async function loadComments() {
  try {
    const id = Number(route.params.id)
    const res = await getComments(id)
    comments.value = (res || []).map((c: any) => {
      const user = usersMap.value[String(c.user_id)]
      const display = user ? (user.nickname || user.username) : String(c.user_id)
      const initial = display && String(display).trim().length ? String(display).trim().charAt(0).toUpperCase() : '?'
      const avatar = user ? (user.avatar_url || (user.email ? `https://www.gravatar.com/avatar/${md5((user.email || '').trim().toLowerCase())}?d=identicon&s=128` : null)) : null
      return {
        ...c,
        user_display: display,
        user_initial: initial,
        user_avatar: avatar,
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

function goBack() {
  router.push({ name: 'ApprovalList', query: { r: Date.now() } })
}

async function approve() {
  await updateApproval(Number(route.params.id), { status: 'approved' })
  goBack()
}

async function reject() {
  await updateApproval(Number(route.params.id), { status: 'rejected' })
  goBack()
}

async function sendComment() {
  if (!newComment.value || !newComment.value.trim()) return
  const id = Number(route.params.id)
  await postComment(id, { content: newComment.value })
  newComment.value = ''
  await loadComments()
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
  font-size: 13px;
  color: var(--muted);
}

.approval-grid {
  display: grid;
  grid-template-columns: minmax(320px, 380px) minmax(0, 1fr);
  gap: 16px;
}

.panel {
  min-height: 520px;
}

.panel--left {
  border-left: 3px solid rgba(37, 99, 235, 0.35);
}

.panel--right {
  border-left: 3px solid rgba(15, 23, 42, 0.12);
}

.info-list {
  display: grid;
  gap: 10px;
}

.info-row {
  display: grid;
  gap: 4px;
  padding-bottom: 10px;
  border-bottom: 1px solid var(--border);
}

.info-label {
  color: var(--muted);
  font-size: 12px;
}

.info-value {
  color: var(--text);
  font-size: 14px;
  word-break: break-word;
}

.actions {
  display: flex;
  gap: 10px;
}

.actions-hint {
  color: var(--muted);
  font-size: 13px;
}

.empty {
  color: var(--muted);
  margin-bottom: 10px;
}

.comment-list {
  margin: 0;
  padding: 0;
  list-style: none;
}

.comment-item {
  display: flex;
  gap: 10px;
  padding: 10px 0;
  border-bottom: 1px solid var(--border);
}

.comment-avatar-wrap {
  width: 40px;
  flex-shrink: 0;
}

.avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
  border: 1px solid var(--border);
  background: #fff;
}

.comment-main {
  min-width: 0;
  flex: 1;
}

.comment-meta {
  display: flex;
  align-items: center;
  gap: 8px;
}

.comment-meta span {
  color: var(--muted);
  font-size: 12px;
}

.comment-content {
  margin-top: 6px;
  white-space: pre-wrap;
  word-break: break-word;
}

.comment-editor {
  margin-top: 12px;
}

.editor-label {
  display: block;
  margin-bottom: 6px;
  font-size: 13px;
  color: var(--muted);
}

.editor-input {
  width: 100%;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 10px 12px;
  resize: vertical;
  min-height: 92px;
  outline: none;
}

.editor-input:focus {
  box-shadow: var(--ring);
  border-color: rgba(37, 99, 235, 0.45);
}

.editor-actions {
  margin-top: 10px;
  display: flex;
  justify-content: flex-end;
}

@media (max-width: 1100px) {
  .approval-grid {
    grid-template-columns: 1fr;
  }
}
</style>
