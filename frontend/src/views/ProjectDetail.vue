<template>
  <div class="page">
    <div class="page__head">
      <div>
        <h2 class="page__title">项目详情</h2>
        <p class="page__sub">查看项目信息并维护任务</p>
      </div>
      <UiButton variant="default" @click="goBack">返回项目列表</UiButton>
    </div>

    <UiCard v-if="project" class="project-card">
      <template #header>项目信息</template>
      <div class="project-meta">
        <div><span class="label">项目名称</span><span>{{ project.name }}</span></div>
        <div><span class="label">项目描述</span><span>{{ project.description || '-' }}</span></div>
        <div><span class="label">成员数量</span><span>{{ project.member_ids?.length || 0 }}</span></div>
      </div>
    </UiCard>

    <UiCard>
      <template #header>
        <div class="task-head">
          <span>任务列表</span>
          <UiButton variant="primary" size="sm" @click="openCreateTask">新建任务</UiButton>
        </div>
      </template>

      <div class="table-wrap">
        <table class="task-table">
          <thead>
            <tr>
              <th>标题</th>
              <th>状态</th>
              <th>优先级</th>
              <th>负责人</th>
              <th>截止日期</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="task in tasks" :key="task.id">
              <td class="title-cell">{{ task.title }}</td>
              <td><span class="tag">{{ statusText(task.status) }}</span></td>
              <td>{{ priorityText(task.priority) }}</td>
              <td>{{ assigneeName(task.assignee_id) }}</td>
              <td>{{ task.due_date ? String(task.due_date).slice(0, 10) : '-' }}</td>
              <td class="ops">
                <UiButton size="sm" variant="default" @click="editTask(task)">编辑</UiButton>
                <UiButton size="sm" variant="danger" @click="delTask(task.id)">删除</UiButton>
              </td>
            </tr>
            <tr v-if="tasks.length === 0">
              <td colspan="6" class="empty">暂无数据</td>
            </tr>
          </tbody>
        </table>
      </div>
    </UiCard>

    <UiModal v-if="taskDialog" @close="taskDialog = false">
      <template #title>{{ taskTitle }}</template>
      <form class="form-grid" @submit.prevent="submitTask">
        <label class="form-item">
          <span>标题</span>
          <input v-model="taskForm.title" type="text" required />
        </label>
        <label class="form-item">
          <span>描述</span>
          <textarea v-model="taskForm.description" rows="3" />
        </label>
        <label class="form-item">
          <span>指派给</span>
          <select v-model="taskForm.assignee_id">
            <option :value="null">未指派</option>
            <option v-for="user in users" :key="user.id" :value="user.id">{{ user.nickname || user.username }}</option>
          </select>
        </label>
        <label class="form-item">
          <span>优先级</span>
          <select v-model="taskForm.priority">
            <option value="low">低</option>
            <option value="normal">普通</option>
            <option value="high">高</option>
          </select>
        </label>
        <label class="form-item">
          <span>截止日期</span>
          <input v-model="taskForm.due_date" type="date" />
        </label>
      </form>
      <template #footer>
        <UiButton variant="default" @click="taskDialog = false">取消</UiButton>
        <UiButton variant="primary" @click="submitTask">保存</UiButton>
      </template>
    </UiModal>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import UiButton from "@/components/ui/UiButton.vue";
import UiCard from "@/components/ui/UiCard.vue";
import UiModal from "@/components/ui/UiModal.vue";
import { getProjects } from "@/api/project";
import { createTask, deleteTask, getTasks, updateTask } from "@/api/task";

const route = useRoute();
const router = useRouter();
const project = ref<any>(null);
const tasks = ref<any[]>([]);
const users = ref<any[]>([]);
const taskDialog = ref(false);
const taskTitle = ref("");
const taskForm = ref<any>({ title: "", description: "", project_id: null, assignee_id: null, priority: "normal", due_date: null });

onMounted(load);

async function load() {
  const projectId = Number(route.params.id);
  const projects = await getProjects();
  project.value = projects.find((item: any) => Number(item.id) === projectId) || null;
  tasks.value = await getTasks(projectId);
  try {
    const allUsers = await (await import("@/api/user")).getUsers();
    users.value = allUsers.filter((item: any) => (project.value?.member_ids || []).includes(item.id));
  } catch {
    users.value = [];
  }
}

function goBack() {
  router.push({ name: "ProjectList" });
}

function openCreateTask() {
  taskTitle.value = "新建任务";
  taskForm.value = { title: "", description: "", project_id: Number(route.params.id), assignee_id: null, priority: "normal", due_date: null };
  taskDialog.value = true;
}

function editTask(task: any) {
  taskTitle.value = "编辑任务";
  taskForm.value = { ...task };
  taskDialog.value = true;
}

async function submitTask() {
  if (taskForm.value.id) {
    await updateTask(taskForm.value.id, taskForm.value);
  } else {
    await createTask(taskForm.value);
  }
  taskDialog.value = false;
  tasks.value = await getTasks(Number(route.params.id));
}

async function delTask(id?: number) {
  if (!id) return;
  if (!confirm("确定删除任务？")) return;
  await deleteTask(id);
  tasks.value = await getTasks(Number(route.params.id));
}

function assigneeName(id?: number | null) {
  if (!id) return "-";
  const user = users.value.find((item: any) => Number(item.id) === Number(id));
  return user ? user.nickname || user.username : String(id);
}

function statusText(status?: string) {
  if (status === "in-progress") return "进行中";
  if (status === "done") return "已完成";
  return "待处理";
}

function priorityText(priority?: string) {
  if (priority === "high") return "高";
  if (priority === "low") return "低";
  return "普通";
}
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

.project-card {
  margin-bottom: 12px;
}

.project-meta {
  display: grid;
  gap: 8px;
}

.project-meta .label {
  display: inline-block;
  width: 84px;
  color: var(--muted);
}

.task-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.table-wrap {
  overflow-x: auto;
}

.task-table {
  width: 100%;
  border-collapse: collapse;
}

.task-table th,
.task-table td {
  padding: 10px;
  border-bottom: 1px solid var(--border);
  text-align: left;
  white-space: nowrap;
}

.task-table th {
  color: var(--muted);
  font-size: 12px;
}

.title-cell {
  min-width: 180px;
}

.tag {
  display: inline-flex;
  border: 1px solid var(--border);
  border-radius: 999px;
  padding: 1px 8px;
  font-size: 12px;
}

.ops {
  display: flex;
  gap: 8px;
}

.empty {
  text-align: center;
  color: var(--muted);
}

.form-grid {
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
.form-item textarea,
.form-item select {
  width: 100%;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 8px 10px;
}

@media (max-width: 1100px) {
  .page__head {
    flex-direction: column;
    gap: 10px;
  }
}
</style>
