import request from '@/utils/request'

export interface Approval {
  id?: number
  title: string
  description?: string
  initiator_id?: number
  approver_id?: number | null
  status?: string
  scope_type?: 'dept' | 'project'
  dept_id?: number | null
  project_id?: number | null
  target_type?: string
  target_id?: number
  create_time?: string
  update_time?: string
}

export function getApprovals() {
  return request.get<Approval[]>(`/api/v1/approvals`)
}

export function createApproval(data: Partial<Approval>) {
  return request.post<Approval>(`/api/v1/approvals`, data)
}

export function getApproval(id: number) {
  return request.get<Approval>(`/api/v1/approvals/${id}`)
}

export function updateApproval(id: number, data: Partial<Approval>) {
  return request.put<Approval>(`/api/v1/approvals/${id}`, data)
}

export function deleteApproval(id: number) {
  return request.delete(`/api/v1/approvals/${id}`)
}

export function getComments(id: number) {
  return request.get(`/api/v1/approvals/${id}/comments`)
}

export function postComment(id: number, data: { content: string }) {
  return request.post(`/api/v1/approvals/${id}/comments`, data)
}
