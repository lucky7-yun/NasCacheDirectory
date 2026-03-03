# 项目说明与本地启动

## 主要特性
- RBAC 权限控制（超级管理员、普通用户）
- 审批流、操作日志、用户/角色/菜单管理
- 支持项目批量导入/导出（仅超级管理员可见/可用）
- 前端导入支持进度条、批量错误明细下载、权限提示


这是一个示例后台（FastAPI）+ 前端（Vue 3 + Vite）仓库，包含审批流、操作日志、导入导出等功能。


## 本地快速启动（Windows）：

1. 后端

```powershell
cd d:\NasCacheDirectory\backend
# 激活虚拟环境（如果已创建）
.\.venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --host 127.0.0.1 --port 8080 --reload
```

2. 前端

```powershell
cd d:\NasCacheDirectory\frontend
npm install
npm run dev
```


## 导入/导出与权限说明

- 仅超级管理员可见“导入/导出”按钮，普通用户不可见。
- 导入时支持进度条，导入失败的行会生成 `import_errors.json` 可下载。
- 导入/导出接口后端均有权限校验，非超级管理员访问会返回 403。

## 测试与脚本

`scripts/` 下包含：
  - `test_approvals.py`：审批流创建与批准
  - `test_approval_comments.py`：审批评论
  - `create_project_and_check_logs.py`：项目与日志
  - `api_tests.py`：端到端冒烟测试

运行端到端测试：
```powershell
cd d:\NasCacheDirectory
D:/NasCacheDirectory/.venv/Scripts/python.exe scripts/api_tests.py
```

## 单元/接口/e2e 测试

后端 `backend/tests/` 目录下包含 RBAC 权限相关自动化测试（pytest）。
前端建议使用 Playwright/Vitest 进行 e2e 测试。

## 贡献与 PR 流程

1. 新建分支（如 feature/xxx）
2. 提交代码（含测试）
3. 推送到远程仓库
4. 在 GitHub 上发起 Pull Request，描述变更内容
5. 通过 CI 检查与代码评审后合并

开发提示

- 避免将 `frontend/node_modules` 提交到仓库（已添加 `.gitignore`）。
- 若要推送到远程，请先创建分支并提交改动，然后添加远程并推送。
