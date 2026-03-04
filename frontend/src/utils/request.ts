import axios, { type AxiosRequestConfig } from "axios";

const instance = axios.create({
  baseURL: (import.meta as any).env?.VITE_API_BASE_URL || "http://127.0.0.1:8000",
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

const request = {
  get<T = any>(url: string, config?: AxiosRequestConfig) {
    return instance.get<any, T>(url, config);
  },
  post<T = any>(url: string, data?: any, config?: AxiosRequestConfig) {
    return instance.post<any, T>(url, data, config);
  },
  put<T = any>(url: string, data?: any, config?: AxiosRequestConfig) {
    return instance.put<any, T>(url, data, config);
  },
  delete<T = any>(url: string, config?: AxiosRequestConfig) {
    return instance.delete<any, T>(url, config);
  },
  patch<T = any>(url: string, data?: any, config?: AxiosRequestConfig) {
    return instance.patch<any, T>(url, data, config);
  },
};

export function loginApi(url: string, data: { phone?: string; username?: string; password: string }) {
  return request.post(url, data);
}

export default request;

