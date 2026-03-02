import request from "@/utils/request";

export interface Task {
  id?: number;
  project_id: number;
  title: string;
  description?: string;
  creator_id?: number;
  assignee_id?: number | null;
  status?: string;
  priority?: string;
  due_date?: string | null;
  create_time?: string;
  update_time?: string;
}

export function getTasks(project_id?: number) {
  const params: any = {};
  if (project_id) params.project_id = project_id;
  return request.get<Task[]>(`/api/v1/tasks`, { params });
}

export function createTask(data: Partial<Task>) {
  return request.post<Task>(`/api/v1/tasks`, data);
}

export function updateTask(id: number, data: Partial<Task>) {
  return request.put<Task>(`/api/v1/tasks/${id}`, data);
}

export function deleteTask(id: number) {
  return request.delete(`/api/v1/tasks/${id}`);
}
