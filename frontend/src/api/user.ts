import request from "@/utils/request";

export interface User {
  id?: number;
  username: string;
  nickname?: string;
  email?: string;
  avatar_url?: string;
}

export function getUsers() {
  return request.get<User[]>("/api/v1/users");
}

export function uploadAvatar(userId: number, file: File) {
  const fd = new FormData()
  fd.append('file', file)
  return request.post(`/api/v1/users/${userId}/avatar`, fd, { headers: { 'Content-Type': 'multipart/form-data' } })
}
