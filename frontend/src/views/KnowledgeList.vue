<template>
  <div class="page">
    <div class="page__head">
      <h2>知识库</h2>
      <button @click="showUpload = true">上传文档</button>
    </div>

    <div class="kb-list">
      <div v-for="k in items" :key="k.id" class="kb-item">
        <h3>{{ k.title }}</h3>
        <div class="meta">作者: {{ k.creator_id }} | 更新时间: {{ k.update_time }}</div>
        <div class="actions">
          <button @click="view(k.id)">查看</button>
          <button @click="download(k.file_path)" v-if="k.file_path">下载</button>
        </div>
      </div>
    </div>

    <div v-if="showUpload" class="modal">
      <div class="modal-content">
        <h3>上传文档</h3>
        <label>标题 <input v-model="form.title" /></label>
        <label>内容 <textarea v-model="form.content"></textarea></label>
        <label>文件 <input type="file" ref="fileInput" /></label>
        <div class="actions">
          <button @click="submit">上传</button>
          <button @click="showUpload = false">取消</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { getKnowledgeList, uploadKnowledge } from '@/api/knowledge'
import { useRouter } from 'vue-router'

const items = ref<any[]>([])
const showUpload = ref(false)
const form = ref({ title: '', content: '' })
const fileInput = ref<HTMLInputElement | null>(null)
const router = useRouter()

async function load() {
  items.value = await getKnowledgeList()
}

function view(id: number) {
  router.push({ name: 'KnowledgeView', params: { id } })
}

function download(path: string) {
  if (!path) return
  // open raw file path
  window.open(path.replace(/\\/g, '/'))
}

async function submit() {
  const fd = new FormData()
  fd.append('title', form.value.title)
  fd.append('content', form.value.content)
  const f = fileInput.value?.files?.[0]
  if (f) fd.append('file', f)
  await uploadKnowledge(fd)
  showUpload.value = false
  form.value.title = ''
  form.value.content = ''
  await load()
}

onMounted(load)
</script>

<style scoped>
.kb-list { margin-top: 12px }
.kb-item { padding:8px; border-bottom:1px solid #eee }
.modal { position:fixed; inset:0; display:flex; align-items:center; justify-content:center; background:rgba(0,0,0,0.3) }
.modal-content { background:#fff; padding:16px; border-radius:6px; width:480px }
</style>
