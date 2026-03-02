import axios from "axios";

const instance = axios.create({
  baseURL: (import.meta as any).env?.VITE_API_BASE_URL || "http://127.0.0.1:8002",
  timeout: 10000,
});

// 请求拦截器 - 添加 token
instance.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("token");
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// 响应拦截器
instance.interceptors.response.use(
  (response) => response.data,
  (error) => {
    if (error.response?.status === 401) {
      // Token 过期或无效，跳转到登录页
      localStorage.removeItem("token");
      window.location.href = "/login";
    }
    return Promise.reject(error);
  }
);

export function loginApi(url: string, data: { username: string; password: string }) {
  return instance.post(url, data);
}

export default instance;

