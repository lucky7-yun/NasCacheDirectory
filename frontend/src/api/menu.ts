import request from "@/utils/request";

export interface Menu {
  id?: number;
  name: string;
  parent_id?: number | null;
  path?: string;
  component?: string;
  type: string; // M: 目录, C: 菜单, F: 按钮
  perms?: string;
  icon?: string;
  order_num: number;
  visible: string; // 0: 显示, 1: 隐藏
  status: string; // 0: 正常, 1: 停用
  is_frame?: number;
  is_cache?: number;
  children?: Menu[];
}

export function getMenuList() {
  return request.get<Menu[]>("/api/v1/menus");
}

export function getMenuTree() {
  return request.get<Menu[]>("/api/v1/menus/tree");
}

export function addMenu(data: Partial<Menu>) {
  return request.post<Menu>("/api/v1/menus", data);
}

export function updateMenu(id: number, data: Partial<Menu>) {
  return request.put<Menu>(`/api/v1/menus/${id}`, data);
}

export function deleteMenu(id: number) {
  return request.delete(`/api/v1/menus/${id}`);
}
