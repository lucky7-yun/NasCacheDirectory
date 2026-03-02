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
          <div class="metric__value">基础功能</div>
          <div class="metric__hint">用户 / 角色 / 菜单（示例）</div>
        </div>
      </UiCard>
    </div>
  </div>
</template>

<script setup lang="ts">
import UiCard from "@/components/ui/UiCard.vue";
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
</style>
