import request from "@/utils/request";

export interface Dept {
  id: number;
  parent_id?: number | null;
  name: string;
  status: string;
}

export function getDepts() {
  return request.get<Dept[]>("/api/v1/depts");
}
