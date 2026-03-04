<template>
  <div class="layout">
    <aside class="layout__sidebar" :class="{ 'is-collapsed': collapsed }">
      <div class="layout__brand">
        <div class="layout__logo">RB</div>
        <div v-if="!collapsed" class="layout__name">RBAC Admin</div>
      </div>

      <nav class="layout__menu">
        <router-link
          v-for="item in navItems"
          :key="item.path"
          :to="item.path"
          class="layout__menu-item"
          active-class="is-active"
        >
          <span class="layout__menu-icon">{{ item.icon }}</span>
          <span v-if="!collapsed">{{ item.label }}</span>
        </router-link>
      </nav>
    </aside>

    <section class="layout__main">
      <header class="layout__header">
        <div class="layout__header-left">
          <button class="layout__collapse" @click="collapsed = !collapsed">
            {{ collapsed ? '☰' : '≡' }}
          </button>
          <div>
            <div class="layout__title">{{ currentTitle }}</div>
            <div class="layout__crumb">工作台 / {{ currentTitle }}</div>
          </div>
        </div>

        <div class="layout__actions">
          <span class="layout__welcome">欢迎你，{{ currentUsername }}</span>
          <UiButton size="sm" variant="ghost" @click="handleLogout">退出</UiButton>
        </div>
      </header>

      <main class="layout__content">
        <router-view />
      </main>
    </section>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useUserStore } from "@/store/user";
import { getUsers } from "@/api/user";
import { getMenuTree, type Menu } from "@/api/menu";
import { getCurrentUserIdFromToken } from "@/utils/jwt";
import UiButton from "@/components/ui/UiButton.vue";

const router = useRouter();
const route = useRoute();
const userStore = useUserStore();
const collapsed = ref(false);
const currentUsername = ref("-");
const isSuper = ref(false);
const allowedPaths = ref<Set<string>>(new Set());

const baseNavItems = [
  { path: "/dashboard/index", label: "控制台", icon: "🏠" },
  { path: "/dashboard/menu", label: "菜单管理", icon: "🧭" },
  { path: "/dashboard/users", label: "用户管理", icon: "👤" },
  { path: "/dashboard/projects", label: "项目管理", icon: "📁" },
  { path: "/dashboard/tasks/board", label: "任务看板", icon: "✅" },
  { path: "/dashboard/approvals", label: "审批流程", icon: "📝" },
  { path: "/dashboard/knowledge", label: "知识库", icon: "📚" },
  { path: "/dashboard/logs", label: "操作日志", icon: "📜" },
  { path: "/dashboard/codegen", label: "代码生成", icon: "⚙️" },
];

function collectMenuPaths(nodes: Menu[]): string[] {
  const paths: string[] = [];
  const walk = (items: Menu[]) => {
    for (const item of items || []) {
      if (item.path && item.type !== "F") {
        paths.push(item.path.startsWith("/") ? item.path : `/${item.path}`);
      }
      if (item.children?.length) walk(item.children);
    }
  };
  walk(nodes || []);
  return paths;
}

const navItems = computed(() => {
  let result = [...baseNavItems];

  result = result.filter((item) => item.path !== "/dashboard/roles/data-scope" || isSuper.value);

  if (allowedPaths.value.size > 0 && !isSuper.value) {
    result = result.filter((item) => item.path === "/dashboard/index" || allowedPaths.value.has(item.path));
  }

  return result;
});

const currentTitle = computed(() => (route.meta?.title as string) || "控制台");

onMounted(async () => {
  try {
    const meId = getCurrentUserIdFromToken();
    const [users, menuTree] = await Promise.all([getUsers(), getMenuTree()]);
    const me = users.find((u: any) => Number(u.id) === Number(meId));
    currentUsername.value = me?.username || "-";
    isSuper.value = !!me?.is_super;
    allowedPaths.value = new Set(collectMenuPaths(menuTree || []));
  } catch (e) {
    currentUsername.value = "-";
    isSuper.value = false;
    allowedPaths.value = new Set();
  }
});

const handleLogout = () => {
  userStore.logout();
  router.push("/login");
};
</script>

<style scoped>
.layout {
  min-height: 100vh;
  display: flex;
  background-color: #f5f7fa;
}

.layout__sidebar {
  width: 220px;
  background: #0b1220;
  color: rgba(255, 255, 255, 0.86);
  border-right: 1px solid rgba(255, 255, 255, 0.08);
  transition: width 0.2s ease;
  display: flex;
  flex-direction: column;
}

.layout__sidebar.is-collapsed {
  width: 64px;
}

.layout__brand {
  height: 56px;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 0 14px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.layout__logo {
  width: 32px;
  height: 32px;
  border-radius: 10px;
  display: grid;
  place-items: center;
  font-weight: 700;
  background: linear-gradient(135deg, var(--primary), var(--primary-2));
  flex-shrink: 0;
}

.layout__name {
  font-weight: 650;
  letter-spacing: 0.2px;
  white-space: nowrap;
}

.layout__menu {
  padding: 10px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.layout__menu-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 9px 10px;
  border-radius: 10px;
  color: rgba(255, 255, 255, 0.75);
}

.layout__menu-item:hover {
  background: rgba(255, 255, 255, 0.08);
  color: #fff;
}

.layout__menu-item.is-active {
  background: rgba(37, 99, 235, 0.26);
  color: #fff;
}

.layout__menu-icon {
  width: 20px;
  text-align: center;
  flex-shrink: 0;
}

.layout__main {
  min-width: 0;
  flex: 1;
  display: flex;
  flex-direction: column;
}

.layout__header {
  height: 56px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 16px;
  background: #fff;
  border-bottom: 1px solid var(--border);
}

.layout__header-left {
  display: flex;
  align-items: center;
  gap: 10px;
}

.layout__collapse {
  border: 1px solid var(--border);
  background: #fff;
  border-radius: 8px;
  width: 30px;
  height: 30px;
  cursor: pointer;
}

.layout__title {
  font-weight: 650;
  font-size: 15px;
}

.layout__crumb {
  color: var(--muted);
  font-size: 12px;
  margin-top: 2px;
}

.layout__actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.layout__welcome {
  color: var(--muted);
  font-size: 13px;
}

.layout__content {
  padding: 16px;
}
</style>

