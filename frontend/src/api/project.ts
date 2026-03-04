import request from "@/utils/request";

export interface Project {
  id?: number;
  name: string;
  description?: string;
  dept_id?: number | null;
  status?: string;
  creator_id?: number;
  create_time?: string;
  member_ids?: number[];
  member_users?: Array<{
    id: number;
    username: string;
    nickname?: string;
    email?: string;
    avatar_url?: string;
  }>;
}

export function getProjects() {
  return request.get<Project[]>('/api/v1/projects');
}

export function createProject(data: Partial<Project>) {
  return request.post<Project>('/api/v1/projects', data);
}

export function updateProject(id: number, data: Partial<Project>) {
  return request.put<Project>(`/api/v1/projects/${id}`, data);
}

export function deleteProject(id: number) {
  return request.delete(`/api/v1/projects/${id}`);
}
