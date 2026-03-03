<template>
  <div class="page">
    <div class="page__head">
      <div>
        <h2 class="page__title">任务看板</h2>
        <p class="page__sub">拖拽任务推进状态，支持负责人调整</p>
      </div>
      <UiButton size="sm" variant="default" @click="reload">刷新</UiButton>
    </div>

    <div class="columns">
      <UiCard
        v-for="column in columns"
        :key="column.key"
        class="column"
        @dragover.prevent
        @drop="onDrop(column.key, $event)"
      >
        <template #header>
          <div class="column__header">
            <span>{{ column.label }}</span>
            <span class="column__count">{{ (grouped[column.key] || []).length }}</span>
          </div>
        </template>

        <div class="column__body">
          <div
            v-for="task in grouped[column.key] || []"
            :key="task.id"
            class="task-card"
            draggable="true"
            @dragstart="onDragStart(task, $event)"
            @click="openTask(task)"
          >
            <div class="task-card__title">{{ task.title }}</div>
            <div class="task-card__meta">
              <span class="tag">{{ priorityText(task.priority) }}</span>
              <span v-if="task.due_date">截止: {{ formatDate(task.due_date) }}</span>
            </div>
            <div class="task-card__meta">负责人: <strong>{{ assigneeName(task.assignee_id) }}</strong></div>
          </div>

          <div v-if="(grouped[column.key] || []).length === 0" class="empty">暂无数据</div>
        </div>
      </UiCard>
    </div>

    <UiModal v-if="showModal" @close="closeModal">
      <template #title>编辑任务与分配</template>
      <div class="form-grid" v-if="selectedTask">
        <div class="form-item">
          <span>标题</span>
          <div class="readonly">{{ selectedTask.title }}</div>
        </div>
        <label class="form-item">
          <span>负责人</span>
          <select v-model="selectedTask.assignee_id">
            <option :value="null">- 无 -</option>
            <option v-for="user in users" :key="user.id" :value="user.id">{{ user.nickname || user.username }}</option>
          </select>
        </label>
      </div>
      <template #footer>
        <UiButton variant="default" @click="closeModal">取消</UiButton>
        <UiButton variant="primary" @click="saveAssignment">保存</UiButton>
      </template>
    </UiModal>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { getTasks, updateTask } from "@/api/task";
import { getUsers } from "@/api/user";
import UiButton from "@/components/ui/UiButton.vue";
import UiCard from "@/components/ui/UiCard.vue";
import UiModal from "@/components/ui/UiModal.vue";

const dragItem = ref<any | null>(null);
const tasks = ref<any[]>([]);
const users = ref<any[]>([]);
const showModal = ref(false);
const selectedTask = ref<any | null>(null);

const columns = [
  { key: "todo", label: "待处理" },
  { key: "in-progress", label: "进行中" },
  { key: "done", label: "已完成" },
];

const grouped = computed(() => {
  const map: Record<string, any[]> = {};
  for (const col of columns) map[col.key] = [];
  for (const task of tasks.value) {
    const key = task.status || "todo";
    if (!map[key]) map[key] = [];
    map[key].push(task);
  }
  return map;
});

onMounted(async () => {
  await reload();
  users.value = await getUsers();
});

async function reload() {
  tasks.value = await getTasks();
}

function formatDate(raw: string) {
  return raw ? raw.split("T")[0] : "";
}

function priorityText(priority?: string) {
  if (priority === "high") return "高优";
  if (priority === "low") return "低优";
  return "普通";
}

function assigneeName(assigneeId?: number | null) {
  if (!assigneeId) return "-";
  const user = users.value.find((item: any) => Number(item.id) === Number(assigneeId));
  return user ? user.nickname || user.username : String(assigneeId);
}

function onDragStart(task: any, ev: DragEvent) {
  dragItem.value = task;
  try {
    ev.dataTransfer?.setData("text/plain", String(task.id));
  } catch {
    // ignore
  }
}

async function onDrop(status: string, ev: DragEvent) {
  let task = dragItem.value;
  if (!task) {
    try {
      const id = ev.dataTransfer?.getData("text/plain") || "";
      if (id) task = tasks.value.find((item: any) => String(item.id) === id) || null;
    } catch {
      task = null;
    }
  }
  if (!task) return;
  if (task.status === status) {
    dragItem.value = null;
    return;
  }
  await updateTask(task.id, { status });
  await reload();
  dragItem.value = null;
}

function openTask(task: any) {
  selectedTask.value = { ...task, assignee_id: task.assignee_id ?? null };
  showModal.value = true;
}

function closeModal() {
  showModal.value = false;
  selectedTask.value = null;
}

async function saveAssignment() {
  if (!selectedTask.value) return;
  await updateTask(selectedTask.value.id, { assignee_id: selectedTask.value.assignee_id });
  await reload();
  closeModal();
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

.columns {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
}

.column__header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.column__count {
  color: var(--muted);
  font-size: 12px;
}

.column__body {
  display: grid;
  gap: 10px;
}

.task-card {
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  background: #fff;
  padding: 10px;
  cursor: pointer;
}

.task-card__title {
  font-weight: 600;
}

.task-card__meta {
  margin-top: 6px;
  color: var(--muted);
  font-size: 12px;
  display: flex;
  gap: 8px;
  align-items: center;
}

.tag {
  display: inline-flex;
  border: 1px solid var(--border);
  border-radius: 999px;
  padding: 1px 8px;
}

.empty {
  color: var(--muted);
  text-align: center;
  padding: 12px 0;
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

.form-item select {
  height: 38px;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 0 10px;
}

.readonly {
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 8px 10px;
}

@media (max-width: 1200px) {
  .columns {
    grid-template-columns: 1fr;
  }
}
</style>
