<template>
  <div class="page">
    <div class="page__head">
      <h2>项目详情</h2>
    </div>

    <div v-if="project">
      <h3>{{ project.name }}</h3>
      <p>{{ project.description }}</p>

      <h4>任务</h4>
      <UiButton variant="primary" @click="openCreateTask">新建任务</UiButton>
      <table class="task-table">
        <thead>
          <tr><th>标题</th><th>状态</th><th>优先级</th><th>操作</th></tr>
        </thead>
        <tbody>
          <tr v-for="t in tasks" :key="t.id">
            <td>{{ t.title }}</td>
            <td>{{ t.status }}</td>
            <td>{{ t.priority }}</td>
            <td>
              <UiButton size="sm" @click="editTask(t)">编辑</UiButton>
              <UiButton size="sm" variant="danger" @click="delTask(t.id)">删除</UiButton>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <UiModal v-if="taskDialog" @close="taskDialog=false">
      <template #title>{{ taskTitle }}</template>
      <form @submit.prevent="submitTask">
        <div class="form-group"><label>标题</label><input v-model="taskForm.title" required /></div>
        <div class="form-group"><label>描述</label><textarea v-model="taskForm.description" /></div>
        <div class="form-group">
          <label>指派给</label>
          <select v-model="taskForm.assignee_id">
            <option :value="null">未指派</option>
            <option v-for="u in users" :key="u.id" :value="u.id">{{ u.nickname || u.username }}</option>
          </select>
        </div>
        <div class="form-group">
          <label>优先级</label>
          <select v-model="taskForm.priority">
            <option value="low">低</option>
            <option value="normal">普通</option>
            <option value="high">高</option>
          </select>
        </div>
        <div class="form-group">
          <label>截止日期</label>
          <input type="date" v-model="taskForm.due_date" />
        </div>
      </form>
      <template #footer>
        <UiButton variant="default" @click="taskDialog=false">取消</UiButton>
        <UiButton variant="primary" @click="submitTask">保存</UiButton>
      </template>
    </UiModal>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import { useRoute } from "vue-router";
import UiButton from "@/components/ui/UiButton.vue";
import UiModal from "@/components/ui/UiModal.vue";
import { getProjects } from "@/api/project";
import { getTasks, createTask, updateTask, deleteTask } from "@/api/task";

const route = useRoute();
const project = ref<any>(null);
const tasks = ref<any[]>([]);
const users = ref<any[]>([]);
const taskDialog = ref(false);
const taskTitle = ref("");
const taskForm = ref<any>({ title: "", description: "", project_id: null });

const fetch = async () => {
  const id = Number(route.params.id);
  const ps = await getProjects();
  project.value = ps.find((p:any) => p.id === id);
  tasks.value = await getTasks(id);
  // load users and filter to project members for assignee select
  try {
    const all = await (await import("@/api/user")).getUsers();
    users.value = all.filter((u:any) => (project.value?.member_ids || []).includes(u.id));
  } catch (e) {
    users.value = [];
  }
};

onMounted(fetch);

const openCreateTask = () => {
  taskTitle.value = "新建任务";
  taskForm.value = { title: "", description: "", project_id: Number(route.params.id), assignee_id: null };
  taskDialog.value = true;
};

const editTask = (t:any) => {
  taskTitle.value = "编辑任务";
  taskForm.value = { ...t };
  taskDialog.value = true;
};

const submitTask = async () => {
  try {
    if (taskForm.value.id) {
      await updateTask(taskForm.value.id, taskForm.value);
    } else {
      await createTask(taskForm.value);
    }
    taskDialog.value = false;
    tasks.value = await getTasks(Number(route.params.id));
  } catch (e) {
    alert('保存失败');
  }
};

const delTask = async (id?: number) => {
  if (!id) return;
  if (!confirm('确定删除任务？')) return;
  await deleteTask(id);
  tasks.value = await getTasks(Number(route.params.id));
};
</script>

<style scoped>
.task-table { width:100%; border-collapse:collapse }
.task-table th, .task-table td { padding:8px; border:1px solid #eee }
</style>
