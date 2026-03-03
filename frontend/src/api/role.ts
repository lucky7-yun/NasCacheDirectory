import request from "@/utils/request";

export interface Role {
  id: number;
  name: string;
  code: string;
  status: string;
}

export interface RoleCreatePayload {
  name: string;
  code: string;
  status?: string;
}

export interface RoleLevelMapping {
  super: string[];
  admin: string[];
  user: string[];
}

export function getRoles() {
  return request.get<Role[]>("/api/v1/roles");
}

export function createRole(data: RoleCreatePayload) {
  return request.post<Role>("/api/v1/roles", data);
}

export function getRoleLevelMapping() {
  return request.get<RoleLevelMapping>("/api/v1/roles/level-mapping");
}
