import { createRouter, createWebHistory, RouteRecordRaw } from "vue-router";
import { useUserStore } from "@/store/user";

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
  },
  {
    path: "/",
    redirect: "/dashboard/index",
  },
  {
    path: "/dashboard",
    name: "Dashboard",
    component: Dashboard,
    meta: { requiresAuth: true },
    children: [
      {
        path: "index",
        name: "DashboardIndex",
        component: () => import("@/views/DashboardIndex.vue"),
      },
      {
        path: "menu",
        name: "MenuManagement",
        component: MenuManagement,
      },
      {
        path: "knowledge",
        name: "KnowledgeList",
        component: () => import("@/views/KnowledgeList.vue"),
      },
      {
        path: "knowledge/:id",
        name: "KnowledgeView",
        component: () => import("@/views/KnowledgeView.vue"),
      },
      {
        path: "projects",
        name: "ProjectList",
        component: ProjectList,
      },
      {
        path: "projects/:id",
        name: "ProjectDetail",
        component: ProjectDetail,
      },
      {
        path: "approvals",
        name: "ApprovalList",
        component: () => import("@/views/ApprovalList.vue"),
      },
      {
        path: "approvals/:id",
        name: "ApprovalDetail",
        component: () => import("@/views/ApprovalDetail.vue"),
      },
      {
        path: "logs",
        name: "OperationLogs",
        component: () => import("@/views/OperationLogs.vue"),
      },
      {
        path: "codegen",
        name: "CodeGen",
        component: () => import("@/views/CodeGen.vue"),
      },
      {
        path: "users",
        name: "UserManagement",
        component: () => import("@/views/UserManagement.vue"),
      },
      {
        path: "tasks/board",
        name: "TaskBoard",
        component: TaskBoard,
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
    next();
  }
});

export default router;

