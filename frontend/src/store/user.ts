import { defineStore } from "pinia";
import { loginApi } from "@/utils/request";

interface UserState {
  token: string;
}

export const useUserStore = defineStore("user", {
  state: (): UserState => ({
    token: localStorage.getItem("token") || "",
  }),
  actions: {
    async login(username: string, password: string) {
      const res = await loginApi("/api/v1/auth/login", { username, password });
      this.token = res.access_token;
      localStorage.setItem("token", res.access_token);
    },
    logout() {
      this.token = "";
      localStorage.removeItem("token");
    },
  },
});

