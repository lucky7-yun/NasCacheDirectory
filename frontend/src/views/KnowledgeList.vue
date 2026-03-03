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
              <th>作者</th>
              <th>更新时间</th>
              <th>附件</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in items" :key="item.id">
              <td class="title-cell">{{ item.title }}</td>
              <td>{{ item.creator_id || '-' }}</td>
              <td>{{ item.update_time || '-' }}</td>
              <td>{{ item.file_path ? '有' : '无' }}</td>
              <td class="ops">
                <UiButton size="sm" variant="default" @click="view(item.id)">查看</UiButton>
                <UiButton v-if="item.file_path" size="sm" variant="default" @click="download(item.file_path)">下载</UiButton>
              </td>
            </tr>
            <tr v-if="items.length === 0">
              <td colspan="5" class="empty">暂无数据</td>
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
      </form>
      <template #footer>
        <UiButton variant="default" @click="showUpload = false">取消</UiButton>
        <UiButton variant="primary" :disabled="!form.title.trim()" @click="submit">上传</UiButton>
      </template>
    </UiModal>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { getKnowledgeList, uploadKnowledge } from '@/api/knowledge'
import { useRouter } from 'vue-router'
import UiCard from '@/components/ui/UiCard.vue'
import UiButton from '@/components/ui/UiButton.vue'
import UiModal from '@/components/ui/UiModal.vue'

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
.form-item textarea {
  width: 100%;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 8px 10px;
}
</style>
