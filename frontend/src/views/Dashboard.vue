<template>
  <div class="layout">
    <header class="layout__header">
      <div class="layout__brand">
        <div class="layout__logo">RB</div>
        <div class="layout__name">RBAC Admin</div>
      </div>

      <nav class="layout__nav">
        <router-link to="/dashboard/index" class="layout__link" active-class="is-active">控制台</router-link>
        <router-link to="/dashboard/menu" class="layout__link" active-class="is-active">菜单管理</router-link>
      </nav>

      <div class="layout__actions">
        <span class="layout__welcome">欢迎你，admin</span>
        <UiButton size="sm" variant="ghost" @click="handleLogout">退出</UiButton>
      </div>
    </header>

    <main class="layout__content">
      <router-view />
    </main>
  </div>
</template>

<script setup lang="ts">
import { useRouter } from "vue-router";
import { useUserStore } from "@/store/user";
import UiButton from "@/components/ui/UiButton.vue";

const router = useRouter();
const userStore = useUserStore();

const handleLogout = () => {
  userStore.logout();
  router.push("/login");
};
</script>

<style scoped>
.layout {
  min-height: 100vh;
  background-color: #f5f7fa;
}

.layout__header {
  height: 56px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  background: linear-gradient(180deg, #0b1220, #0b1220);
  color: rgba(255, 255, 255, 0.92);
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.layout__brand {
  display: flex;
  align-items: center;
  gap: 10px;
}

.layout__logo {
  width: 32px;
  height: 32px;
  border-radius: 10px;
  display: grid;
  place-items: center;
  font-weight: 700;
  background: linear-gradient(135deg, var(--primary), var(--primary-2));
}

.layout__name {
  font-weight: 650;
  letter-spacing: 0.2px;
}

.layout__nav {
  display: flex;
  gap: 8px;
}

.layout__link {
  padding: 8px 14px;
  color: rgba(255, 255, 255, 0.72);
  border-radius: 12px;
  transition: background-color 0.2s ease, color 0.2s ease;
}

.layout__link:hover {
  background-color: rgba(255, 255, 255, 0.08);
  color: rgba(255, 255, 255, 0.92);
}

.layout__link.is-active {
  background-color: rgba(37, 99, 235, 0.22);
  color: rgba(255, 255, 255, 0.98);
}

.layout__actions {
  display: flex;
  align-items: center;
  gap: 16px;
}

.layout__welcome {
  color: rgba(255, 255, 255, 0.72);
  font-size: 13px;
}

.layout__content {
  padding: 18px;
}
</style>

