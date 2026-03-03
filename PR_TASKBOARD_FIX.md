TaskBoard.vue 修复说明

- 问题：`src/views/TaskBoard.vue` 中存在重复与未闭合的 `<template>` 块，导致在生产构建（`vite build`）时 Vue 编译器报错："Invalid end tag" / "Element is missing end tag"。
- 变更：已在本地修复 SFC，保留单一顶层 `<template>`，将模态窗 (`UiModal`) 放在该模板内部，接着为组件保留一个 `script setup` 和 `style` 区块，确保模板/脚本/样式顺序正确。
- 验证：在 `frontend` 目录执行了 `npm ci` 并运行 `npm run build`，现在构建成功（vite 输出：`✓ built in 928ms`）。
- 建议：请在 PR 描述中加入上述说明（或直接复制本文件内容），以便审阅者了解修复原因与验证步骤。
