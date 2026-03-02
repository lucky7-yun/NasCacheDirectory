import request from "@/utils/request";

export interface User {
  id?: number;
  username: string;
  nickname?: string;
  email?: string;
}

export function getUsers() {
  return request.get<User[]>("/api/v1/users");
}
