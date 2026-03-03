<template>
  <div class="menu-management">
    <!-- 操作栏 -->
    <div class="operation-bar">
      <UiButton v-if="isSuper" variant="primary" @click="handleAdd">
        <span class="icon">+</span> 新增菜单
      </UiButton>
      <UiButton variant="default" @click="toggleExpandAll">
        <span class="icon">{{ isExpandAll ? "▼" : "▶" }}</span>
        {{ isExpandAll ? "折叠全部" : "展开全部" }}
      </UiButton>
    </div>

    <!-- 菜单表格（树形） -->
    <div class="table-container">
      <div v-if="loading" class="loading-mask" aria-label="loading">
        <div class="loading-spinner" />
        <div class="loading-text">加载中...</div>
      </div>
      <table class="menu-table">
        <thead>
          <tr>
            <th width="200">菜单名称</th>
            <th>路由路径</th>
            <th>组件路径</th>
            <th width="80">类型</th>
            <th width="70">排序</th>
            <th width="70">状态</th>
            <th width="250">操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="menuList.length === 0">
            <td colspan="7" class="empty-text">暂无数据</td>
          </tr>
          <template v-else>
            <tr
              v-for="menu in flattenedMenus"
              :key="menu.id"
              :style="{ paddingLeft: menu.level * 20 + 'px' }"
              class="menu-row"
            >
              <td>
                <span class="menu-icon">{{ getIcon(menu.type) }}</span>
                <span class="menu-name">{{ menu.name }}</span>
                <span
                  v-if="menu.hasChildren"
                  class="expand-icon"
                  @click="toggleExpand(menu.id)"
                >
                  {{ menu.expanded ? "▼" : "▶" }}
                </span>
              </td>
              <td>{{ menu.path || "-" }}</td>
              <td>{{ menu.component || "-" }}</td>
              <td><span class="tag" :class="'tag-' + menu.type.toLowerCase()">{{ getTypeName(menu.type) }}</span></td>
              <td>{{ menu.order_num }}</td>
              <td>
                <span class="status" :class="'status-' + menu.status">
                  {{ menu.status === "0" ? "正常" : "停用" }}
                </span>
              </td>
              <td>
                <template v-if="isSuper">
                  <UiButton size="sm" variant="default" @click="handleAddChild(menu)">新增子项</UiButton>
                  <UiButton size="sm" variant="default" @click="handleEdit(menu)">编辑</UiButton>
                  <UiButton size="sm" variant="danger" @click="handleDelete(menu.id)">删除</UiButton>
                </template>
                <template v-else>
                  <span style="color:#888">无权限</span>
                </template>
              </td>
            </tr>
          </template>
        </tbody>
      </table>
    </div>

    <UiModal v-if="dialogVisible" @close="dialogVisible = false">
      <template #title>{{ dialogTitle }}</template>
      <form @submit.prevent="handleSubmit">
            <div class="form-group">
              <label>上级菜单</label>
              <select v-model="form.parent_id">
                <option :value="0">顶级菜单</option>
                <option v-for="menu in menuOptions" :key="menu.id" :value="menu.id">
                  {{ "-".repeat(menu.level) }} {{ menu.name }}
                </option>
              </select>
            </div>
            <div class="form-group">
              <label>菜单类型 <span class="required">*</span></label>
              <div class="radio-group">
                <label><input type="radio" v-model="form.type" value="M" /> 目录</label>
                <label><input type="radio" v-model="form.type" value="C" /> 菜单</label>
                <label><input type="radio" v-model="form.type" value="F" /> 按钮</label>
              </div>
            </div>
            <div class="form-group">
              <label>菜单名称 <span class="required">*</span></label>
              <input type="text" v-model="form.name" placeholder="请输入菜单名称" />
            </div>
            <div class="form-group" v-if="form.type !== 'F'">
              <label>路由路径</label>
              <input type="text" v-model="form.path" placeholder="如 /system/user" />
            </div>
            <div class="form-group" v-if="form.type === 'C'">
              <label>组件路径</label>
              <input type="text" v-model="form.component" placeholder="如 system/user/index" />
            </div>
            <div class="form-group" v-if="form.type !== 'F'">
              <label>图标</label>
              <input type="text" v-model="form.icon" placeholder="如 User" />
              <small class="tip">图标名称</small>
            </div>
            <div class="form-group">
              <label>排序</label>
              <input type="number" v-model="form.order_num" min="0" />
            </div>
            <div class="form-group">
              <label>状态</label>
              <div class="radio-group">
                <label><input type="radio" v-model="form.status" value="0" /> 正常</label>
                <label><input type="radio" v-model="form.status" value="1" /> 停用</label>
              </div>
            </div>
            <div class="form-group">
              <label>可见性</label>
              <div class="radio-group">
                <label><input type="radio" v-model="form.visible" value="0" /> 显示</label>
                <label><input type="radio" v-model="form.visible" value="1" /> 隐藏</label>
              </div>
            </div>
            <div class="form-group" v-if="form.type === 'C'">
              <label>是否外链</label>
              <div class="radio-group">
                <label><input type="radio" v-model="form.is_frame" :value="0" /> 否</label>
                <label><input type="radio" v-model="form.is_frame" :value="1" /> 是</label>
              </div>
            </div>
            <div class="form-group" v-if="form.type === 'C'">
              <label>缓存</label>
              <div class="radio-group">
                <label><input type="radio" v-model="form.is_cache" :value="0" /> 不缓存</label>
                <label><input type="radio" v-model="form.is_cache" :value="1" /> 缓存</label>
              </div>
            </div>
            <div class="form-group" v-if="form.type === 'F'">
              <label>权限标识</label>
              <input type="text" v-model="form.perms" placeholder="如 system:user:add" />
            </div>
      </form>

      <template #footer>
        <UiButton variant="default" @click="dialogVisible = false">取消</UiButton>
        <UiButton variant="primary" @click="handleSubmit">确定</UiButton>
      </template>
    </UiModal>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from "vue";
import { getMenuTree, addMenu, updateMenu, deleteMenu, type Menu } from "@/api/menu";
import UiButton from "@/components/ui/UiButton.vue";
import UiModal from "@/components/ui/UiModal.vue";
import { getUsers } from '@/api/user'
import { getCurrentUserIdFromToken } from '@/utils/jwt'

const loading = ref(false);
const menuList = ref<Menu[]>([]);
const expandedKeys = ref<Set<number>>(new Set());
const dialogVisible = ref(false);
const dialogTitle = ref("");
const isEdit = ref(false);
const isExpandAll = ref(true);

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
  perms: ""
});

const flattenedMenus = computed(() => {
  const result: (Menu & { level: number; hasChildren: boolean; expanded: boolean })[] = [];

  const flatten = (menus: Menu[], level: number = 0) => {
    for (const menu of menus) {
      const hasChildren = menu.children && menu.children.length > 0;
      const expanded = expandedKeys.value.has(menu.id!);

      result.push({
        ...menu,
        level,
        hasChildren,
        expanded
      });

      if (hasChildren && expanded) {
        flatten(menu.children!, level + 1);
      }
    }
  };

  flatten(menuList.value);
  return result;
});

const menuOptions = computed(() => {
  const result: (Menu & { level: number })[] = [{ id: 0, name: "顶级菜单", level: 0 } as any];

  const flatten = (menus: Menu[], level: number = 0) => {
    for (const menu of menus) {
      result.push({ ...menu, level });
      if (menu.children && menu.children.length > 0) {
        flatten(menu.children, level + 1);
      }
    }
  };

  flatten(menuList.value);
  return result;
});

const fetchMenuList = async () => {
  loading.value = true;
  try {
    const res = await getMenuTree();
    menuList.value = res || [];
    // 默认展开所有
    expandedKeys.value = new Set(menuList.value.map((m) => m.id));
  } catch (error) {
    console.error("获取菜单列表失败:", error);
  } finally {
    loading.value = false;
  }
};

const toggleExpand = (id: number) => {
  if (expandedKeys.value.has(id)) {
    expandedKeys.value.delete(id);
  } else {
    expandedKeys.value.add(id);
  }
};

const toggleExpandAll = () => {
  isExpandAll.value = !isExpandAll.value;
  if (isExpandAll.value) {
    expandedKeys.value = new Set(menuList.value.map((m) => m.id));
  } else {
    expandedKeys.value = new Set();
  }
};

const handleAdd = () => {
  dialogTitle.value = "新增菜单";
  isEdit.value = false;
  Object.assign(form, {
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
    perms: ""
  });
  dialogVisible.value = true;
};

const handleAddChild = (row: Menu) => {
  dialogTitle.value = "新增子菜单";
  isEdit.value = false;
  Object.assign(form, {
    name: "",
    parent_id: row.id,
    path: "",
    component: "",
    icon: "",
    type: "C",
    order_num: 0,
    status: "0",
    visible: "0",
    is_frame: 0,
    is_cache: 0,
    perms: ""
  });
  dialogVisible.value = true;
};

const handleEdit = (row: Menu) => {
  dialogTitle.value = "编辑菜单";
  isEdit.value = true;
  Object.assign(form, row);
  dialogVisible.value = true;
};

const handleDelete = async (id: number) => {
  if (!confirm("确定删除该菜单吗？")) return;

  try {
    await deleteMenu(id);
    alert("删除成功");
    await fetchMenuList();
  } catch (error) {
    alert("删除失败");
  }
};

const handleSubmit = async () => {
  if (!form.name) {
    alert("请输入菜单名称");
    return;
  }

  try {
    if (isEdit.value) {
      await updateMenu(form.id!, form);
      alert("更新成功");
    } else {
      await addMenu(form);
      alert("新增成功");
    }
    dialogVisible.value = false;
    await fetchMenuList();
  } catch (error) {
    alert("操作失败");
  }
};

const getIcon = (type: string) => {
  switch (type) {
    case "M":
      return "📁";
    case "C":
      return "📄";
    case "F":
      return "🔘";
    default:
      return "•";
  }
};

const getTypeName = (type: string) => {
  switch (type) {
    case "M":
      return "目录";
    case "C":
      return "菜单";
    case "F":
      return "按钮";
    default:
      return "";
  }
};

onMounted(() => {
  fetchMenuList();
  // determine if current user is super
  (async ()=>{
    try{
      const ulist = await getUsers()
      const me = getCurrentUserIdFromToken()
      const cu = ulist.find((x:any)=>Number(x.id)===Number(me))
      isSuper.value = !!(cu && cu.is_super)
    }catch(e){ isSuper.value = false }
  })()
});

const isSuper = ref(false);
</script>

<style scoped>
.operation-bar {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
}

.btn {
  padding: 8px 16px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  display: flex;
  align-items: center;
  gap: 6px;
  transition: all 0.3s;
}

.btn-primary {
  background: linear-gradient(135deg, #2563eb, #1d4ed8);
  color: white;
}

.btn-primary:hover {
  opacity: 0.9;
}

.btn-default {
  background-color: white;
  color: #333;
  border: 1px solid #d1d5db;
}

.btn-default:hover {
  background-color: #f9fafb;
}

.btn-small {
  padding: 4px 10px;
  margin-right: 5px;
  font-size: 12px;
}

.btn-danger {
  background-color: #fee2e2;
  color: #dc2626;
}

.btn-danger:hover {
  background-color: #fecaca;
}

.icon {
  font-weight: bold;
}

.table-container {
  background: white;
  border-radius: 8px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  overflow: hidden;
  position: relative;
}

.loading-mask {
  position: absolute;
  inset: 0;
  background: rgba(255, 255, 255, 0.7);
  display: grid;
  place-items: center;
  gap: 10px;
  z-index: 10;
  backdrop-filter: blur(2px);
}

.loading-spinner {
  width: 22px;
  height: 22px;
  border-radius: 999px;
  border: 3px solid rgba(15, 23, 42, 0.15);
  border-top-color: rgba(37, 99, 235, 0.75);
  animation: spin 0.8s linear infinite;
}

.loading-text {
  font-size: 13px;
  color: #475569;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.menu-table {
  width: 100%;
  border-collapse: collapse;
}

.menu-table thead {
  background-color: #f9fafb;
}

.menu-table th {
  padding: 12px;
  text-align: left;
  font-weight: 600;
  color: #374151;
  border-bottom: 1px solid #e5e7eb;
  font-size: 14px;
}

.menu-table td {
  padding: 12px;
  border-bottom: 1px solid #e5e7eb;
  font-size: 14px;
  color: #6b7280;
}

.menu-table tbody tr:hover {
  background-color: #f9fafb;
}

.empty-text {
  text-align: center;
  padding: 40px;
  color: #9ca3af;
}

.menu-row td:first-child {
  display: flex;
  align-items: center;
  gap: 8px;
}

.menu-icon {
  font-size: 16px;
}

.menu-name {
  font-weight: 500;
  color: #374151;
}

.expand-icon {
  cursor: pointer;
  font-size: 10px;
  color: #9ca3af;
  margin-left: 4px;
}

.expand-icon:hover {
  color: #2563eb;
}

.tag {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
}

.tag-m {
  background-color: #dbeafe;
  color: #1e40af;
}

.tag-c {
  background-color: #d1fae5;
  color: #065f46;
}

.tag-f {
  background-color: #fef3c7;
  color: #92400e;
}

.status {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
}

.status-0 {
  background-color: #d1fae5;
  color: #065f46;
}

.status-1 {
  background-color: #fee2e2;
  color: #991b1b;
}

/* dialog moved to UiModal */

.form-group {
  margin-bottom: 16px;
}

.form-group label {
  display: block;
  margin-bottom: 6px;
  font-size: 14px;
  color: #374151;
  font-weight: 500;
}

.required {
  color: #dc2626;
}

.form-group input,
.form-group select {
  width: 100%;
  padding: 8px 12px;
  border: 1px solid #d1d5db;
  border-radius: 4px;
  font-size: 14px;
  outline: none;
  transition: border-color 0.3s;
}

.form-group input:focus,
.form-group select:focus {
  border-color: #2563eb;
  box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.1);
}

.radio-group {
  display: flex;
  gap: 20px;
}

.radio-group label {
  display: flex;
  align-items: center;
  gap: 4px;
  cursor: pointer;
  font-weight: normal;
}

.radio-group input[type="radio"] {
  cursor: pointer;
}

.tip {
  color: #9ca3af;
  font-size: 12px;
  display: block;
  margin-top: 4px;
}

/* v-loading removed */
</style>
