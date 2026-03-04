import { createRouter, createWebHistory, RouteRecordRaw } from "vue-router";
import { useUserStore } from "@/store/user";
import { getUsers } from "@/api/user";
import { getCurrentUserIdFromToken } from "@/utils/jwt";

const Login = () => import("@/views/Login.vue");
const Dashboard = () => import("@/views/Dashboard.vue");
const MenuManagement = () => import("@/views/MenuManagement.vue");
const ProjectList = () => import("@/views/ProjectList.vue");
const ProjectDetail = () => import("@/views/ProjectDetail.vue");
const TaskBoard = () => import("@/views/TaskBoard.vue");

const routes: RouteRecordRaw[] = [
  {
    path: "/login",
    name: "Login",
    component: Login,
    meta: { title: "登录" },
  },
  {
    path: "/",
    redirect: "/dashboard/index",
  },
  {
    path: "/dashboard",
    name: "Dashboard",
    component: Dashboard,
    meta: { requiresAuth: true, title: "工作台" },
    children: [
      {
        path: "index",
        name: "DashboardIndex",
        component: () => import("@/views/DashboardIndex.vue"),
        meta: { title: "控制台" },
      },
      {
        path: "menu",
        name: "MenuManagement",
        component: MenuManagement,
        meta: { title: "菜单管理" },
      },
      {
        path: "knowledge",
        name: "KnowledgeList",
        component: () => import("@/views/KnowledgeList.vue"),
        meta: { title: "知识库" },
      },
      {
        path: "knowledge/:id",
        name: "KnowledgeView",
        component: () => import("@/views/KnowledgeView.vue"),
        meta: { title: "知识详情" },
      },
      {
        path: "projects",
        name: "ProjectList",
        component: ProjectList,
        meta: { title: "项目管理" },
      },
      {
        path: "projects/:id",
        name: "ProjectDetail",
        component: ProjectDetail,
        meta: { title: "项目详情" },
      },
      {
        path: "approvals",
        name: "ApprovalList",
        component: () => import("@/views/ApprovalList.vue"),
        meta: { title: "审批列表" },
      },
      {
        path: "approvals/:id",
        name: "ApprovalDetail",
        component: () => import("@/views/ApprovalDetail.vue"),
        meta: { title: "审批详情" },
      },
      {
        path: "logs",
        name: "OperationLogs",
        component: () => import("@/views/OperationLogs.vue"),
        meta: { title: "操作日志" },
      },
      {
        path: "codegen",
        name: "CodeGen",
        component: () => import("@/views/CodeGen.vue"),
        meta: { title: "代码生成" },
      },
      {
        path: "users",
        name: "UserManagement",
        component: () => import("@/views/UserManagement.vue"),
        meta: { title: "用户管理" },
      },
      {
        path: "roles/data-scope",
        name: "RoleDataScope",
        component: () => import("@/views/RoleDataScope.vue"),
        meta: { title: "角色数据权限", requiresSuper: true },
      },
      {
        path: "tasks/board",
        name: "TaskBoard",
        component: TaskBoard,
        meta: { title: "任务看板" },
      },
    ],
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

router.beforeEach(async (to, _from, next) => {
  const userStore = useUserStore();
  const token = userStore.token;

  if (to.meta.requiresAuth && !token) {
    next({ name: "Login" });
  } else if (to.path === "/login" && token) {
    next({ path: "/dashboard/index" });
  } else {
    if (to.meta.requiresSuper) {
      try {
        const meId = getCurrentUserIdFromToken();
        const users = await getUsers();
        const me = users.find((u: any) => Number(u.id) === Number(meId));
        if (!me?.is_super) {
          next({ path: "/dashboard/index" });
          return;
        }
      } catch {
        next({ path: "/dashboard/index" });
        return;
      }
    }
    next();
  }
});

export default router;

