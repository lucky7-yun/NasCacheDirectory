import request from '@/utils/request'

export interface Knowledge {
  id?: number
  title: string
  content?: string
  file_path?: string
  version?: number
  creator_id?: number
  scope_type?: 'dept' | 'project'
  dept_id?: number | null
  project_id?: number | null
  create_time?: string
  update_time?: string
}

export function getKnowledgeList() {
  return request.get<Knowledge[]>(`/api/v1/knowledge`)
}

export function uploadKnowledge(data: FormData) {
  return request.post(`/api/v1/knowledge`, data, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

export function getKnowledge(id: number) {
  return request.get<Knowledge>(`/api/v1/knowledge/${id}`)
}

export function deleteKnowledge(id: number) {
  return request.delete(`/api/v1/knowledge/${id}`)
}
