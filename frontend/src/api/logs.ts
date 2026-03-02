import request from '@/utils/request'

export interface OperationLog {
  id?: number
  user_id?: number
  path?: string
  method?: string
  status_code?: number
  detail?: string
  create_time?: string
}

export function getLogs(params?: Record<string, any>) {
  return request.get<OperationLog[]>(`/api/v1/logs`, { params })
}

export function exportLogsCsv(params?: Record<string, any>) {
  // fetch logs then return array for client-side CSV export
  return request.get<OperationLog[]>(`/api/v1/logs`, { params })
}
