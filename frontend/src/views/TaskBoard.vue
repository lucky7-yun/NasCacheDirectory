<template>
  <div class="page">
    <div class="page__head">
      <h2>任务看板</h2>
    </div>

    <div class="columns">
          <div class="col" v-for="col in cols" :key="col.key" @dragover.prevent @drop="onDrop(col.key, $event)">
            <h3>{{ col.label }}</h3>
            <div class="card" v-for="t in grouped[col.key] || []" :key="t.id" draggable="true" @dragstart="onDragStart(t, $event)" @click="openTask(t)">
              <div class="title">{{ t.title }}</div>
              <div class="meta">{{ t.priority }} <span v-if="t.due_date">| 截止: {{ formatDate(t.due_date) }}</span></div>
              <div class="meta">负责人: <strong>{{ t.assignee?.nickname || '-' }}</strong></div>
            </div>
          </div>
        </div>
    </div>

    <UiModal v-if="showModal" @close="closeModal">
      <template #title>编辑任务与分配</template>
      <div>
        <div style="margin-bottom:8px"><strong>标题：</strong>{{ selectedTask?.title }}</div>
        <div style="margin-bottom:8px">
          <label>负责人:</label>
          <select v-model="selectedTask.assignee_id">
            <option :value="null">- 无 -</option>
            <option v-for="u in users" :key="u.id" :value="u.id">{{ u.nickname || u.username }}</option>
          </select>
        </div>
      </div>
      <template #footer>
        <UiButton variant="default" @click="closeModal">取消</UiButton>
        <UiButton variant="primary" @click="saveAssignment">保存</UiButton>
      </template>
    </UiModal>

  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue';
import { getTasks, updateTask } from '@/api/task';
import { getUsers } from '@/api/user';
import UiModal from '@/components/ui/UiModal.vue';
import UiButton from '@/components/ui/UiButton.vue';

let dragItem: any = null;

const onDragStart = (task: any, ev: DragEvent) => {
  dragItem = task;
  try { ev.dataTransfer?.setData('text/plain', String(task.id)); } catch (e) {}
};

const onDrop = async (status: string, ev: DragEvent) => {
  if (!dragItem) return;
  const t = dragItem;
  if (t.status === status) { dragItem = null; return; }
  try {
    await updateTask(t.id, { status });
    // refresh tasks
    tasks.value = await getTasks();
  } catch (e) {
    console.error('更新任务状态失败', e);
  }
  dragItem = null;
};

const formatDate = (s: string) => {
  if (!s) return '';
  return s.split('T')[0];
};

const cols = [
  { key: 'todo', label: '待处理' },
  { key: 'in-progress', label: '进行中' },
  { key: 'done', label: '已完成' },
];

const tasks = ref<any[]>([]);
const users = ref<any[]>([]);
const showModal = ref(false);
const selectedTask = ref<any | null>(null);

onMounted(async () => {
  tasks.value = await getTasks();
  users.value = await getUsers();
});

const grouped = computed(() => {
  const map: Record<string, any[]> = {};
  for (const c of cols) map[c.key] = [];
  for (const t of tasks.value) {
    const k = t.status || 'todo';
    if (!map[k]) map[k] = [];
    map[k].push(t);
  }
  return map;
});

const openTask = (t: any) => {
  selectedTask.value = { ...t };
  showModal.value = true;
};

const closeModal = () => {
  showModal.value = false;
  selectedTask.value = null;
};

const saveAssignment = async () => {
  if (!selectedTask.value) return;
  try {
    await updateTask(selectedTask.value.id, { assignee_id: selectedTask.value.assignee_id });
    tasks.value = await getTasks();
    closeModal();
  } catch (e) {
    console.error('保存负责人失败', e);
    alert('保存失败');
  }
};
</script>

<template v-if="showModal">
  <UiModal @close="closeModal">
    <template #title>编辑任务与分配</template>
    <div>
      <div style="margin-bottom:8px"><strong>标题：</strong>{{ selectedTask?.title }}</div>
      <div style="margin-bottom:8px">
        <label>负责人:</label>
        <select v-model="selectedTask.assignee_id">
          <option :value="null">- 无 -</option>
          <option v-for="u in users" :key="u.id" :value="u.id">{{ u.nickname || u.username }}</option>
        </select>
      </div>
    </div>
    <template #footer>
      <UiButton variant="default" @click="closeModal">取消</UiButton>
      <UiButton variant="primary" @click="saveAssignment">保存</UiButton>
    </template>
  </UiModal>
</template>

<style scoped>
.columns { display:flex; gap:12px }
.col { flex:1; background:#fafafa; padding:8px; border-radius:6px }
.card { padding:8px; background:#fff; margin-bottom:8px; border-radius:4px; box-shadow:0 1px 2px rgba(0,0,0,0.04) }
.title { font-weight:600 }
</style>
