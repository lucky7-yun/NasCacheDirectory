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
              <img v-if="c.user_avatar" :src="c.user_avatar" class="avatar" />
              <div v-else class="avatar">{{ c.user_initial }}</div>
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
      const avatar = user ? (user.avatar_url || (user.email ? `https://www.gravatar.com/avatar/${md5((user.email||'').trim().toLowerCase())}?d=identicon&s=128` : null)) : null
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

function md5(str: string) {
  // very small MD5 implementation for gravatar; works for typical emails
  function rotl(n:number,c:number){return (n<<c)|(n>>>(32-c))}
  function toHex(i:number){let s='';for(let j=0;j<4;j++){s+=('0'+(i&0xff).toString(16)).slice(-2);i=i>>>8}return s}
  const utf8 = unescape(encodeURIComponent(str))
  const msg:number[]=[]
  for(let i=0;i<utf8.length;i++) msg.push(utf8.charCodeAt(i))
  const l = msg.length*8
  msg.push(0x80)
  while((msg.length*8)%512 !== 448) msg.push(0)
  for(let i=0;i<8;i++) msg.push((l>>>(8*i))&0xff)
  let a=1732584193,b=-271733879,c=-1732584194,d=271733878
  const T = [0xd76aa478,0xe8c7b756,0x242070db,0xc1bdceee,0xf57c0faf,0x4787c62a,0xa8304613,0xfd469501,0x698098d8,0x8b44f7af,0xffff5bb1,0x895cd7be,0x6b901122,0xfd987193,0xa679438e,0x49b40821,0xf61e2562,0xc040b340,0x265e5a51,0xe9b6c7aa,0xd62f105d,0x02441453,0xd8a1e681,0xe7d3fbc8,0x21e1cde6,0xc33707d6,0xf4d50d87,0x455a14ed,0xa9e3e905,0xfcefa3f8,0x676f02d9,0x8d2a4c8a,0xfffa3942,0x8771f681,0x6d9d6122,0xfde5380c,0xa4beea44,0x4bdecfa9,0xf6bb4b60,0xbebfbc70,0x289b7ec6,0xeaa127fa,0xd4ef3085,0x04881d05,0xd9d4d039,0xe6db99e5,0x1fa27cf8,0xc4ac5665,0xf4292244,0x432aff97,0xab9423a7,0xfc93a039,0x655b59c3,0x8f0ccc92,0xffeff47d,0x85845dd1,0x6fa87e4f,0xfe2ce6e0,0xa3014314,0x4e0811a1,0xf7537e82,0xbd3af235,0x2ad7d2bb,0xeb86d391]
  const sArr = [7,12,17,22,7,12,17,22,7,12,17,22,7,12,17,22,5,9,14,20,5,9,14,20,5,9,14,20,5,9,14,20,4,11,16,23,4,11,16,23,4,11,16,23,4,11,16,23,6,10,15,21,6,10,15,21,6,10,15,21,6,10,15,21]
  for(let i=0;i<msg.length;i+=64){
    const chunk = msg.slice(i,i+64)
    const X:number[]=[]
    for(let j=0;j<64;j+=4) X.push((chunk[j]||0)|(chunk[j+1]<<8)|(chunk[j+2]<<16)|(chunk[j+3]<<24))
    let A=a,B=b,C=c,D=d
    for(let j=0;j<64;j++){
      let F:number,g:number
      if(j<16){F=(B&C)|(~B&D);g=j}
      else if(j<32){F=(D&B)|(~D&C);g=(5*j+1)%16}
      else if(j<48){F=B^C^D;g=(3*j+5)%16}
      else{F=C^(B|~D);g=(7*j)%16}
      const tmp=D;D=C;C=B
      const sum = (A + F + T[j] + X[g]) | 0
      B = (B + rotl(sum, sArr[j])) | 0
      A = tmp
    }
    a = (a + A) | 0; b = (b + B) | 0; c = (c + C) | 0; d = (d + D) | 0
  }
  function rotl(n:number,c:number){return (n<<c)|(n>>>(32-c))}
  function toHex(i:number){let s='';let v=i>>>0;for(let j=0;j<4;j++){s+=('0'+(v&0xff).toString(16)).slice(-2);v=v>>>8}return s}
  return toHex(a)+toHex(b)+toHex(c)+toHex(d)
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
