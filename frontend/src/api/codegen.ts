import request from '@/utils/request'

export function generateCode(model: string) {
  return request.post(`/api/v1/codegen/generate`, { model_name: model })
}
