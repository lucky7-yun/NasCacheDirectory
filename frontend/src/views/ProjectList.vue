<template>
  <div class="page">
    <div class="page__head">
      <div>
        <h2 class="page__title">项目管理</h2>
        <p class="page__sub">项目维护、成员分配与导入导出</p>
      </div>
      <div class="page__actions">
        <UiButton variant="primary" @click="openCreate">新建项目</UiButton>
        <UiButton v-if="isSuper" variant="default" @click="exportCsv">导出 CSV</UiButton>
        <input ref="fileInput" type="file" class="hidden" @change="importCsv" />
        <UiButton v-if="isSuper" :disabled="isImporting" variant="default" @click="triggerImport">
          {{ isImporting ? `导入中 ${importProgress}%` : '导入 CSV' }}
        </UiButton>
      </div>
    </div>

    <UiCard>
      <div class="list">
        <table>
          <thead>
            <tr>
              <th>名称</th>
              <th>描述</th>
              <th>成员数</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="project in projects" :key="project.id">
              <td class="name-cell" @click="goDetail(project.id)">{{ project.name }}</td>
              <td>{{ project.description || '-' }}</td>
              <td>
                <div class="members">
                  <template v-if="project.member_ids && project.member_ids.length">
                    <img
                      v-for="member in visibleMembers(project)"
                      :key="member.id"
                      :src="member.avatar_url || defaultAvatar"
                      :alt="member.nickname || member.username || 'avatar'"
                      :title="member.nickname || member.username || ''"
                      @error="onAvatarError"
                      class="avatar-sm"
                    />
                    <span class="member-count">{{ project.member_ids.length }}</span>
                  </template>
                  <span v-else>0</span>
                </div>
              </td>
              <td class="ops">
                <UiButton size="sm" variant="default" @click="edit(project)">编辑</UiButton>
                <UiButton size="sm" variant="danger" @click="remove(project.id)">删除</UiButton>
              </td>
            </tr>
            <tr v-if="projects.length === 0">
              <td colspan="4" class="empty">暂无数据</td>
            </tr>
          </tbody>
        </table>
      </div>
    </UiCard>

    <UiModal v-if="dialogVisible" @close="dialogVisible = false">
      <template #title>{{ dialogTitle }}</template>
      <form class="form" @submit.prevent="submit">
        <div class="form-group">
          <label>名称</label>
          <input v-model="form.name" required />
        </div>
        <div class="form-group">
          <label>描述</label>
          <textarea v-model="form.description" rows="3" />
        </div>
        <div class="form-group">
          <label>成员</label>
          <div class="members-list">
            <label v-for="user in users" :key="user.id" class="member-item">
              <input v-model="form.member_ids" type="checkbox" :value="user.id" />
              <span>{{ user.nickname || user.username }}</span>
            </label>
          </div>
        </div>
      </form>
      <template #footer>
        <UiButton variant="default" @click="dialogVisible = false">取消</UiButton>
        <UiButton variant="primary" @click="submit">确定</UiButton>
      </template>
    </UiModal>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import { md5 } from '@/utils/md5'
import UiButton from "@/components/ui/UiButton.vue";
import UiModal from "@/components/ui/UiModal.vue";
import { getProjects, createProject, updateProject, deleteProject } from "@/api/project";
import { getUsers } from "@/api/user";
import { useRouter } from "vue-router";
import { getCurrentUserIdFromToken } from '@/utils/jwt'

const projects = ref<any[]>([]);
const dialogVisible = ref(false);
const dialogTitle = ref("");
const isEdit = ref(false);
const form = ref<any>({ name: "", description: "", member_ids: [] });
const users = ref<any[]>([]);
const usersMap = ref<Record<string, any>>({});
const router = useRouter();
const fileInput = ref<HTMLInputElement | null>(null);
const isSuper = ref(false)
const isImporting = ref(false)
const importProgress = ref(0)
const API_BASE_URL = ((import.meta as any).env?.VITE_API_BASE_URL || "http://127.0.0.1:8000").replace(/\/$/, "")
const defaultAvatar = `${API_BASE_URL}/static/avatars/avatar1.png`

const loadProjects = async () => {
  projects.value = await getProjects();
};

const fetchUsers = async () => {
  try {
    users.value = await getUsers();
    // build users map for quick lookup
    const m: Record<string, any> = {}
    for (const u of users.value) m[String(u.id)] = u
    ;(window as any).__usersMap = m
    usersMap.value = m
    // determine if current user is super
    try {
      const me = getCurrentUserIdFromToken()
      const cu = users.value.find((x:any)=>Number(x.id)===Number(me))
      isSuper.value = !!(cu && cu.is_super)
    } catch(e) { isSuper.value = false }
  } catch (e) {
    users.value = [];
  }
};

onMounted(() => { loadProjects(); fetchUsers(); });

const openCreate = () => {
  isEdit.value = false;
  dialogTitle.value = "新建项目";
  form.value = { name: "", description: "", member_ids: [] };
  dialogVisible.value = true;
};

const edit = (p: any) => {
  isEdit.value = true;
  dialogTitle.value = "编辑项目";
  form.value = { ...p, member_ids: p.member_ids ? [...p.member_ids] : [] };
  dialogVisible.value = true;
};

const submit = async () => {
  if (!form.value.name) return alert("请输入名称");
  try {
    if (isEdit.value) {
      await updateProject(form.value.id, form.value);
    } else {
      await createProject(form.value);
    }
    dialogVisible.value = false;
    loadProjects();
  } catch (e) {
    alert("操作失败");
  }
};

const remove = async (id?: number) => {
  if (!id) return;
  if (!confirm("确定删除？")) return;
  await deleteProject(id);
  loadProjects();
};

const goDetail = (id?: number) => {
  if (!id) return;
  router.push(`/dashboard/projects/${id}`);
};

const exportCsv = async () => {
  try {
    const token = localStorage.getItem('token')
    const headers: any = {}
    if (token) headers['Authorization'] = 'Bearer ' + token
    const resp = await window.fetch(`${API_BASE_URL}/api/v1/export/projects`, { method: 'GET', headers })
    if (!resp.ok) {
      const txt = await resp.text()
      alert('导出失败: ' + resp.status + '\n' + txt)
      return
    }
    const blob = await resp.blob()
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'projects.csv'
    document.body.appendChild(a)
    a.click()
    a.remove()
    URL.revokeObjectURL(url)
  } catch (e) {
    alert('导出失败')
  }
};

const importCsv = async (ev: Event) => {
  const input = ev.target as HTMLInputElement;
  const f = input.files?.[0];
  if (!f) return;
  const fd = new FormData();
  fd.append('file', f);
  isImporting.value = true;
  importProgress.value = 0;
  try {
    // 使用XHR以便获取进度
    await new Promise((resolve, reject) => {
      const xhr = new XMLHttpRequest();
      xhr.open('POST', `${API_BASE_URL}/api/v1/import/projects`);
      const token = localStorage.getItem('token');
      if (token) xhr.setRequestHeader('Authorization', 'Bearer ' + token);
      xhr.upload.onprogress = (e) => {
        if (e.lengthComputable) {
          importProgress.value = Math.round(e.loaded / e.total * 100);
        }
      };
      xhr.onload = () => {
        isImporting.value = false;
        importProgress.value = 100;
        if (xhr.status === 403) {
          alert('无权限：仅超级管理员可导入');
          resolve(null);
          return;
        }
        if (xhr.status !== 200) {
          alert('导入失败: ' + xhr.status + '\n' + xhr.responseText);
          resolve(null);
          return;
        }
        try {
          const j = JSON.parse(xhr.responseText);
          if (j.errors && j.errors.length) {
            // 批量错误展示
            const errBlob = new Blob([JSON.stringify(j.errors, null, 2)], {type:'application/json'});
            const url = URL.createObjectURL(errBlob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'import_errors.json';
            a.textContent = '下载错误明细';
            document.body.appendChild(a);
            a.click();
            a.remove();
            URL.revokeObjectURL(url);
            alert('部分导入失败，已生成错误明细文件。成功创建 ' + (j.created || 0) + ' 条');
          } else {
            alert('导入完成，创建 ' + (j.created || 0) + ' 条');
          }
          loadProjects();
        } catch(e) {
          alert('导入完成，但解析返回内容失败');
        }
        resolve(null);
      };
      xhr.onerror = () => {
        isImporting.value = false;
        alert('导入失败');
        resolve(null);
      };
      xhr.send(fd);
    });
  } catch (e) {
    isImporting.value = false;
    alert('导入失败');
  }
  input.value = '';
};

const triggerImport = () => {
  fileInput.value?.click()
}
function gravatar(email: string|undefined){
  if(!email) return ''
  return `https://www.gravatar.com/avatar/${md5((email||'').trim().toLowerCase())}?d=identicon&s=64`
}

function visibleMembers(project: any) {
  const list = Array.isArray(project?.member_users) ? project.member_users : []
  return list.slice(0, 4).map((m: any) => ({
    ...m,
    avatar_url: m.avatar_url || gravatar(m.email) || defaultAvatar,
  }))
}

function onAvatarError(e: Event) {
  const img = e.target as HTMLImageElement
  if (img && img.src !== defaultAvatar) {
    img.src = defaultAvatar
  }
}
// use shared md5
</script>

<style scoped>
.hidden {
  display: none;
}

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

.page__actions {
  display: flex;
  gap: 8px;
  align-items: center;
}

.list table {
  width: 100%;
  border-collapse: collapse;
}

.list th,
.list td {
  padding: 10px;
  border-bottom: 1px solid var(--border);
  text-align: left;
}

.name-cell {
  color: var(--primary);
  cursor: pointer;
}

.members {
  display: flex;
  gap: 6px;
  align-items: center;
}

.member-count {
  margin-left: 6px;
}

.ops {
  display: flex;
  gap: 8px;
}

.empty {
  color: var(--muted);
  text-align: center;
}

.form {
  display: grid;
  gap: 10px;
}

.form-group {
  display: grid;
  gap: 6px;
}

.form-group input,
.form-group textarea {
  width: 100%;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 8px 10px;
}

.members-list {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 6px;
}

.member-item {
  display: flex;
  align-items: center;
  gap: 8px;
}
</style>
