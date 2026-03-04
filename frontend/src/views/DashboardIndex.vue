<template>
  <div class="page">
    <div class="page__head">
      <div>
        <h2 class="page__title">控制台</h2>
        <p class="page__sub">欢迎使用 RBAC 管理系统。</p>
      </div>
    </div>

    <div class="grid">
      <UiCard>
        <template #header>系统概览</template>
        <div class="metric">
          <div class="metric__value">运行中</div>
          <div class="metric__hint">服务可用性与运行状态</div>
        </div>
      </UiCard>

      <UiCard>
        <template #header>功能模块</template>
        <div class="metric">
          <div class="metric__value">企业后台</div>
          <div class="metric__hint">统一导航、模块直达、审批协同</div>
        </div>
      </UiCard>
    </div>

    <UiCard class="entry-card">
      <template #header>功能入口</template>
      <div class="entries">
        <router-link v-for="item in entries" :key="item.path" :to="item.path" class="entry">
          <div class="entry__title">{{ item.title }}</div>
          <div class="entry__desc">{{ item.desc }}</div>
        </router-link>
      </div>
    </UiCard>
  </div>
</template>

<script setup lang="ts">
import UiCard from "@/components/ui/UiCard.vue";

const entries = [
  { title: "菜单管理", desc: "维护目录、页面路由与权限点", path: "/dashboard/menu" },
  { title: "用户管理", desc: "用户信息、头像与账号状态", path: "/dashboard/users" },
  { title: "项目管理", desc: "项目维护与导入导出", path: "/dashboard/projects" },
  { title: "任务看板", desc: "任务分配、状态推进与协作", path: "/dashboard/tasks/board" },
  { title: "审批流程", desc: "审批单、状态变更与评论", path: "/dashboard/approvals" },
  { title: "知识库", desc: "文档沉淀与经验复用", path: "/dashboard/knowledge" },
  { title: "操作日志", desc: "关键行为审计与回溯", path: "/dashboard/logs" },
  { title: "代码生成", desc: "快速生成后端模型代码", path: "/dashboard/codegen" },
];
</script>

<style scoped>
.page__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  margin-bottom: 14px;
}

.page__title {
  margin: 0;
  font-size: 20px;
  letter-spacing: 0.2px;
}

.page__sub {
  margin: 6px 0 0;
  color: var(--muted);
  font-size: 13px;
}

.grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 16px;
}

.metric__value {
  font-size: 18px;
  font-weight: 650;
}

.metric__hint {
  margin-top: 6px;
  color: var(--muted);
  font-size: 12px;
}

.entry-card {
  margin-top: 16px;
}

.entries {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 12px;
}

.entry {
  padding: 12px;
  border: 1px solid var(--border);
  border-radius: 10px;
  background: #fff;
  transition: border-color 0.2s ease, transform 0.2s ease;
}

.entry:hover {
  border-color: rgba(37, 99, 235, 0.4);
  transform: translateY(-1px);
}

.entry__title {
  font-weight: 600;
}

.entry__desc {
  margin-top: 6px;
  font-size: 12px;
  color: var(--muted);
}
</style>
