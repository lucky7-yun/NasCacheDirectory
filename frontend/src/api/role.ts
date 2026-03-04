import request from "@/utils/request";

export interface Role {
  id: number;
  name: string;
  code: string;
  data_scope?: string;
  status: string;
  dept_ids?: number[];
}

export interface RoleCreatePayload {
  name: string;
  code: string;
  data_scope?: string;
  status?: string;
  dept_ids?: number[];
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

export function updateRole(id: number, data: RoleCreatePayload) {
  return request.put<Role>(`/api/v1/roles/${id}`, data);
}

export function getRoleLevelMapping() {
  return request.get<RoleLevelMapping>("/api/v1/roles/level-mapping");
}
