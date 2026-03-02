# 项目说明与本地启动

这是一个示例后台（FastAPI）+ 前端（Vue 3 + Vite）仓库，包含审批流、操作日志、导入导出等功能。

本地快速启动（Windows）：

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

测试与脚本

- 我在 `scripts/` 下保留了多个便捷脚本：
  - `scripts/test_approvals.py`：审批流创建与批准的脚本。
  - `scripts/test_approval_comments.py`：审批评论的创建与读取。
  - `scripts/create_project_and_check_logs.py`：创建项目并检查操作日志。
  - `scripts/api_tests.py`：端到端冒烟测试（审批 + 评论 + 日志），可直接运行。

示例：运行端到端测试：

```powershell
cd d:\NasCacheDirectory
D:/NasCacheDirectory/.venv/Scripts/python.exe scripts/api_tests.py
```

开发提示

- 避免将 `frontend/node_modules` 提交到仓库（已添加 `.gitignore`）。
- 若要推送到远程，请先创建分支并提交改动，然后添加远程并推送。
