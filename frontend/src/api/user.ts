import request from "@/utils/request";

export interface User {
  id?: number;
  username: string;
  nickname?: string;
  email?: string;
  avatar_url?: string;
  phone?: string;
  dept_id?: number;
  data_scope?: string;
  scope_dept_ids?: number[];
  status?: string;
  creator_id?: number;
  is_super?: boolean;
  role_ids?: number[];
}

export function getUsers() {
  return request.get<User[]>("/api/v1/users");
}

export interface UserCreatePayload {
  username: string;
  password: string;
  nickname?: string;
  email?: string;
  phone?: string;
  dept_id?: number;
  data_scope?: string;
  scope_dept_ids?: number[];
  status?: string;
  role_ids?: number[];
}

export interface UserUpdatePayload {
  nickname?: string;
  email?: string;
  phone?: string;
  dept_id?: number;
  data_scope?: string;
  scope_dept_ids?: number[];
  status?: string;
  password?: string;
  role_ids?: number[];
}

export function createUser(data: UserCreatePayload) {
  return request.post<User>("/api/v1/users", data);
}

export function updateUser(userId: number, data: UserUpdatePayload) {
  return request.put<User>(`/api/v1/users/${userId}`, data);
}

export function deleteUser(userId: number) {
  return request.delete<{ success: boolean }>(`/api/v1/users/${userId}`);
}

export function uploadAvatar(userId: number, file: File) {
  const fd = new FormData()
  fd.append('file', file)
  return request.post(`/api/v1/users/${userId}/avatar`, fd, { headers: { 'Content-Type': 'multipart/form-data' } })
}

export interface AvatarPreset {
  name: string;
  url: string;
}

export function getAvatarPresets() {
  return request.get<AvatarPreset[]>("/api/v1/users/avatar/presets");
}

export function setAvatarPreset(userId: number, avatarName: string) {
  return request.post(`/api/v1/users/${userId}/avatar/preset`, { avatar_name: avatarName });
}
