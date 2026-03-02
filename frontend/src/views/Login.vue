<template>
  <div class="auth">
    <UiCard class="auth__card">
      <template #header>
        <div class="auth__brand">
          <div class="auth__logo">RB</div>
          <div>
            <div class="auth__title">RBAC Admin</div>
            <div class="auth__subtitle">FastAPI + Vue3 + Pinia</div>
          </div>
        </div>
      </template>

      <form class="auth__form" @submit.prevent="handleSubmit">
        <UiFormField label="用户名" required>
          <UiInput v-model="username" placeholder="请输入用户名" autocomplete="username" />
        </UiFormField>

        <UiFormField label="密码" required>
          <UiInput
            v-model="password"
            type="password"
            placeholder="请输入密码"
            autocomplete="current-password"
            @enter="handleSubmit"
          />
        </UiFormField>

        <UiButton class="auth__submit" variant="primary" type="submit" :loading="loading">
          {{ loading ? "登录中..." : "登录" }}
        </UiButton>

        <UiAlert v-if="errorMsg" type="error">{{ errorMsg }}</UiAlert>
      </form>
    </UiCard>
  </div>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { useRouter } from "vue-router";
import { useUserStore } from "@/store/user";
import UiCard from "@/components/ui/UiCard.vue";
import UiFormField from "@/components/ui/UiFormField.vue";
import UiInput from "@/components/ui/UiInput.vue";
import UiButton from "@/components/ui/UiButton.vue";
import UiAlert from "@/components/ui/UiAlert.vue";

const router = useRouter();
const userStore = useUserStore();

const username = ref("admin");
const password = ref("admin123");
const loading = ref(false);
const errorMsg = ref("");

const handleSubmit = async () => {
  loading.value = true;
  errorMsg.value = "";
  try {
    await userStore.login(username.value, password.value);
    router.push("/dashboard/index");
  } catch (error: any) {
    errorMsg.value = error.response?.data?.detail || "登录失败，请检查用户名和密码";
  } finally {
    loading.value = false;
  }
};
</script>

<style scoped>
.auth {
  min-height: 100vh;
  display: grid;
  place-items: center;
  padding: 28px 16px;
  background: radial-gradient(1200px 600px at 30% 20%, rgba(37, 99, 235, 0.35), transparent 55%),
    radial-gradient(900px 600px at 80% 70%, rgba(29, 78, 216, 0.35), transparent 55%),
    linear-gradient(135deg, #0b1220, #101a33);
}

.auth__card {
  width: min(420px, 100%);
  box-shadow: var(--shadow-md);
  border: 1px solid rgba(255, 255, 255, 0.16);
  background: var(--surface);
}

.auth__brand {
  display: flex;
  align-items: center;
  gap: 12px;
}

.auth__logo {
  width: 38px;
  height: 38px;
  border-radius: 12px;
  display: grid;
  place-items: center;
  color: #fff;
  font-weight: 700;
  letter-spacing: 0.5px;
  background: linear-gradient(135deg, var(--primary), var(--primary-2));
}

.auth__title {
  font-size: 18px;
  font-weight: 650;
  line-height: 1.2;
}

.auth__subtitle {
  font-size: 12px;
  color: var(--muted);
  margin-top: 2px;
}

.auth__form {
  display: grid;
  gap: 14px;
}

.auth__submit {
  width: 100%;
  margin-top: 2px;
}
</style>

