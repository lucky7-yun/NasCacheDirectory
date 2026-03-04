<template>
  <div class="page">
    <div class="page__head">
      <div>
        <h2 class="page__title">菜单管理</h2>
        <p class="page__sub">树形维护目录、菜单与按钮权限点</p>
      </div>
      <div class="page__actions">
        <UiButton v-if="isSuper" variant="primary" @click="handleAdd">新增菜单</UiButton>
        <UiButton variant="default" @click="toggleExpandAll">{{ isExpandAll ? "折叠全部" : "展开全部" }}</UiButton>
      </div>
    </div>

    <UiCard>
      <div class="table-wrap">
        <table class="menu-table">
          <thead>
            <tr>
              <th>菜单名称</th>
              <th>路由路径</th>
              <th>组件路径</th>
              <th>类型</th>
              <th>排序</th>
              <th>状态</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="loading">
              <td colspan="7" class="empty">加载中...</td>
            </tr>
            <tr v-else-if="flattenedMenus.length === 0">
              <td colspan="7" class="empty">暂无数据</td>
            </tr>
            <tr v-else v-for="menu in flattenedMenus" :key="menu.id">
              <td>
                <div class="menu-cell" :style="{ paddingLeft: `${menu.level * 18}px` }">
                  <button v-if="menu.hasChildren" class="toggle" @click="toggleExpand(menu.id || 0)">{{ menu.expanded ? "▼" : "▶" }}</button>
                  <span v-else class="toggle-placeholder"></span>
                  <span class="menu-icon">{{ getIcon(menu.type) }}</span>
                  <span>{{ menu.name }}</span>
                </div>
              </td>
              <td>{{ menu.path || "-" }}</td>
              <td>{{ menu.component || "-" }}</td>
              <td><span class="tag" :class="`tag-${menu.type.toLowerCase()}`">{{ getTypeName(menu.type) }}</span></td>
              <td>{{ menu.order_num }}</td>
              <td><span class="status" :class="`status-${menu.status}`">{{ menu.status === "0" ? "正常" : "停用" }}</span></td>
              <td>
                <div class="ops">
                  <template v-if="isSuper">
                    <UiButton size="sm" variant="default" @click="handleAddChild(menu)">新增子项</UiButton>
                    <UiButton size="sm" variant="default" @click="handleEdit(menu)">编辑</UiButton>
                    <UiButton size="sm" variant="danger" @click="menu.id && handleDelete(menu.id)">删除</UiButton>
                  </template>
                  <span v-else class="muted">无权限</span>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </UiCard>

    <UiModal v-if="dialogVisible" @close="dialogVisible = false">
      <template #title>{{ dialogTitle }}</template>
      <form class="form-grid" @submit.prevent="handleSubmit">
        <label class="form-item">
          <span>上级菜单</span>
          <select v-model="form.parent_id">
            <option :value="0">顶级菜单</option>
            <option v-for="menu in menuOptions" :key="menu.id" :value="menu.id">{{ "-".repeat(menu.level) }} {{ menu.name }}</option>
          </select>
        </label>

        <label class="form-item">
          <span>菜单类型</span>
          <div class="radio-group">
            <label><input v-model="form.type" type="radio" value="M" />目录</label>
            <label><input v-model="form.type" type="radio" value="C" />菜单</label>
            <label><input v-model="form.type" type="radio" value="F" />按钮</label>
          </div>
        </label>

        <label class="form-item">
          <span>菜单名称</span>
          <input v-model="form.name" type="text" placeholder="请输入菜单名称" />
        </label>

        <label v-if="form.type !== 'F'" class="form-item">
          <span>路由路径</span>
          <input v-model="form.path" type="text" placeholder="如 /system/user" />
        </label>

        <label v-if="form.type === 'C'" class="form-item">
          <span>组件路径</span>
          <input v-model="form.component" type="text" placeholder="如 system/user/index" />
        </label>

        <label v-if="form.type !== 'F'" class="form-item">
          <span>图标</span>
          <input v-model="form.icon" type="text" placeholder="如 User" />
        </label>

        <label class="form-item">
          <span>排序</span>
          <input v-model="form.order_num" type="number" min="0" />
        </label>

        <label class="form-item">
          <span>状态</span>
          <div class="radio-group">
            <label><input v-model="form.status" type="radio" value="0" />正常</label>
            <label><input v-model="form.status" type="radio" value="1" />停用</label>
          </div>
        </label>

        <label class="form-item">
          <span>可见性</span>
          <div class="radio-group">
            <label><input v-model="form.visible" type="radio" value="0" />显示</label>
            <label><input v-model="form.visible" type="radio" value="1" />隐藏</label>
          </div>
        </label>

        <label v-if="form.type === 'C'" class="form-item">
          <span>是否外链</span>
          <div class="radio-group">
            <label><input v-model="form.is_frame" :value="0" type="radio" />否</label>
            <label><input v-model="form.is_frame" :value="1" type="radio" />是</label>
          </div>
        </label>

        <label v-if="form.type === 'C'" class="form-item">
          <span>缓存</span>
          <div class="radio-group">
            <label><input v-model="form.is_cache" :value="0" type="radio" />不缓存</label>
            <label><input v-model="form.is_cache" :value="1" type="radio" />缓存</label>
          </div>
        </label>

        <label v-if="form.type === 'F'" class="form-item">
          <span>权限标识</span>
          <input v-model="form.perms" type="text" placeholder="如 system:user:add" />
        </label>
      </form>
      <template #footer>
        <UiButton variant="default" @click="dialogVisible = false">取消</UiButton>
        <UiButton variant="primary" @click="handleSubmit">确定</UiButton>
      </template>
    </UiModal>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from "vue";
import { addMenu, deleteMenu, getMenuTree, type Menu, updateMenu } from "@/api/menu";
import UiButton from "@/components/ui/UiButton.vue";
import UiCard from "@/components/ui/UiCard.vue";
import UiModal from "@/components/ui/UiModal.vue";
import { getUsers } from "@/api/user";
import { getCurrentUserIdFromToken } from "@/utils/jwt";

const loading = ref(false);
const menuList = ref<Menu[]>([]);
const expandedKeys = ref<Set<number>>(new Set());
const dialogVisible = ref(false);
const dialogTitle = ref("");
const isEdit = ref(false);
const isExpandAll = ref(true);
const isSuper = ref(false);

const form = reactive<Partial<Menu>>({
  name: "",
  parent_id: 0,
  path: "",
  component: "",
  icon: "",
  type: "M",
  order_num: 0,
  status: "0",
  visible: "0",
  is_frame: 0,
  is_cache: 0,
  perms: "",
});

const flattenedMenus = computed(() => {
  const result: (Menu & { level: number; hasChildren: boolean; expanded: boolean })[] = [];
  const flatten = (menus: Menu[], level = 0) => {
    for (const menu of menus) {
      const hasChildren = !!menu.children?.length;
      const expanded = expandedKeys.value.has(menu.id!);
      result.push({ ...menu, level, hasChildren, expanded });
      if (hasChildren && expanded) flatten(menu.children!, level + 1);
    }
  };
  flatten(menuList.value);
  return result;
});

const menuOptions = computed(() => {
  const options: (Menu & { level: number })[] = [{ id: 0, name: "顶级菜单", level: 0, type: "M", order_num: 0, visible: "0", status: "0" } as any];
  const flatten = (menus: Menu[], level = 0) => {
    for (const menu of menus) {
      options.push({ ...menu, level });
      if (menu.children?.length) flatten(menu.children, level + 1);
    }
  };
  flatten(menuList.value);
  return options;
});

const collectAllIds = (menus: Menu[]) => {
  const ids: number[] = [];
  const walk = (nodes: Menu[]) => {
    for (const node of nodes) {
      if (node.id) ids.push(node.id);
      if (node.children?.length) walk(node.children);
    }
  };
  walk(menus);
  return ids;
};

const fetchMenuList = async () => {
  loading.value = true;
  try {
    menuList.value = (await getMenuTree()) || [];
    expandedKeys.value = new Set(collectAllIds(menuList.value));
  } finally {
    loading.value = false;
  }
};

const toggleExpand = (id: number) => {
  const next = new Set(expandedKeys.value);
  if (next.has(id)) next.delete(id);
  else next.add(id);
  expandedKeys.value = next;
};

const toggleExpandAll = () => {
  isExpandAll.value = !isExpandAll.value;
  expandedKeys.value = isExpandAll.value ? new Set(collectAllIds(menuList.value)) : new Set();
};

const resetForm = () => {
  Object.assign(form, {
    id: undefined,
    name: "",
    parent_id: 0,
    path: "",
    component: "",
    icon: "",
    type: "M",
    order_num: 0,
    status: "0",
    visible: "0",
    is_frame: 0,
    is_cache: 0,
    perms: "",
  });
};

const handleAdd = () => {
  dialogTitle.value = "新增菜单";
  isEdit.value = false;
  resetForm();
  dialogVisible.value = true;
};

const handleAddChild = (menu: Menu) => {
  dialogTitle.value = "新增子菜单";
  isEdit.value = false;
  resetForm();
  form.parent_id = menu.id;
  form.type = "C";
  dialogVisible.value = true;
};

const handleEdit = (menu: Menu) => {
  dialogTitle.value = "编辑菜单";
  isEdit.value = true;
  Object.assign(form, menu);
  dialogVisible.value = true;
};

const handleDelete = async (id: number) => {
  if (!confirm("确定删除该菜单吗？")) return;
  await deleteMenu(id);
  await fetchMenuList();
};

const handleSubmit = async () => {
  if (!form.name) {
    alert("请输入菜单名称");
    return;
  }
  if (isEdit.value) {
    await updateMenu(form.id!, form);
  } else {
    await addMenu(form);
  }
  dialogVisible.value = false;
  await fetchMenuList();
};

const getIcon = (type: string) => {
  if (type === "M") return "📁";
  if (type === "C") return "📄";
  if (type === "F") return "🔘";
  return "•";
};

const getTypeName = (type: string) => {
  if (type === "M") return "目录";
  if (type === "C") return "菜单";
  if (type === "F") return "按钮";
  return "";
};

onMounted(async () => {
  await fetchMenuList();
  try {
    const users = await getUsers();
    const currentUserId = getCurrentUserIdFromToken();
    const currentUser = users.find((item: any) => Number(item.id) === Number(currentUserId));
    isSuper.value = !!(currentUser && currentUser.is_super);
  } catch {
    isSuper.value = false;
  }
});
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

.page__actions {
  display: flex;
  gap: 8px;
}

.table-wrap {
  overflow-x: auto;
}

.menu-table {
  width: 100%;
  border-collapse: collapse;
}

.menu-table th,
.menu-table td {
  border-bottom: 1px solid var(--border);
  padding: 10px;
  text-align: left;
  white-space: nowrap;
}

.menu-table th {
  color: var(--muted);
  font-size: 12px;
}

.menu-cell {
  display: inline-flex;
  align-items: center;
  gap: 8px;
}

.toggle {
  width: 20px;
  height: 20px;
  border: 1px solid var(--border);
  border-radius: 6px;
  background: #fff;
  cursor: pointer;
}

.toggle-placeholder {
  display: inline-block;
  width: 20px;
}

.menu-icon {
  width: 16px;
  text-align: center;
}

.tag {
  display: inline-flex;
  padding: 2px 8px;
  border-radius: 999px;
  font-size: 12px;
}

.tag-m {
  background: #eaf2ff;
  color: #1d4ed8;
}

.tag-c {
  background: #ecfdf5;
  color: #059669;
}

.tag-f {
  background: #fff7ed;
  color: #ea580c;
}

.status {
  display: inline-flex;
  padding: 2px 8px;
  border-radius: 999px;
  font-size: 12px;
}

.status-0 {
  background: #e6ffed;
  color: #15803d;
}

.status-1 {
  background: #ffe4e6;
  color: #be123c;
}

.ops {
  display: flex;
  gap: 8px;
}

.muted {
  color: var(--muted);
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
.form-item select {
  height: 38px;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 0 10px;
}

.radio-group {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.radio-group label {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

@media (max-width: 1100px) {
  .page__head {
    flex-direction: column;
    gap: 10px;
  }

  .ops {
    flex-wrap: wrap;
  }
}
</style>
