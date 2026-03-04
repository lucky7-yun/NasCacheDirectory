<template>
  <div class="page">
    <div class="page__head">
      <div>
        <h2 class="page__title">角色数据权限</h2>
        <p class="page__sub">配置角色的数据可见范围（不是用户归属部门）：全部/自定义部门/本部门/本部门及子部门/本人</p>
      </div>
    </div>

    <UiCard>
      <div class="form-grid">
        <label class="form-item">
          <span>选择角色</span>
          <select v-model.number="activeRoleId" class="input" @change="onRoleChange">
            <option :value="0">请选择角色</option>
            <option v-for="r in roles" :key="r.id" :value="r.id">{{ roleLabel(r) }} ({{ r.code }})</option>
          </select>
        </label>

        <label class="form-item">
          <span>数据范围</span>
          <select v-model="form.data_scope" class="input">
            <option value="1">全部数据权限</option>
            <option value="2">自定义部门数据权限</option>
            <option value="3">本部门数据权限</option>
            <option value="4">本部门及以下数据权限</option>
            <option value="5">仅本人数据权限</option>
          </select>
        </label>

        <div v-if="form.data_scope === '2'" class="form-item full">
          <span>角色可访问部门组（数据权限）</span>
          <div class="dept-box">
            <label v-for="d in deptTreeRows" :key="d.id" class="dept-item" :style="{ paddingLeft: `${d.level * 20 + 8}px` }">
              <input type="checkbox" :value="d.id" v-model="form.dept_ids" />
              <span>{{ d.name }}</span>
            </label>
            <div v-if="deptTreeRows.length === 0" class="empty">暂无部门数据</div>
          </div>
        </div>
      </div>

      <div class="actions">
        <UiButton variant="default" @click="reload">刷新</UiButton>
        <UiButton variant="primary" :disabled="!canSave" @click="save">保存配置</UiButton>
      </div>
      <p class="tip">说明：用户归属部门在“用户管理”中设置；本页只定义该角色可看哪些部门数据。</p>
      <p v-if="!isSuper" class="tip">当前账号非超管，仅可查看，不可保存。</p>
    </UiCard>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import UiCard from '@/components/ui/UiCard.vue'
import UiButton from '@/components/ui/UiButton.vue'
import { getRoles, updateRole, type Role } from '@/api/role'
import { getDepts, type Dept } from '@/api/dept'
import { getUsers } from '@/api/user'
import { getCurrentUserIdFromToken } from '@/utils/jwt'

const roles = ref<Role[]>([])
const depts = ref<Dept[]>([])
const activeRoleId = ref(0)
const isSuper = ref(false)

const form = ref<{ data_scope: string; dept_ids: number[] }>({
  data_scope: '1',
  dept_ids: [],
})

const activeRole = computed(() => roles.value.find((r) => r.id === activeRoleId.value) || null)

const deptTreeRows = computed(() => {
  const rows: { id: number; name: string; level: number }[] = []
  const byParent = new Map<number, Dept[]>()
  for (const d of depts.value) {
    if (String(d.status) === '1') continue
    const parent = d.parent_id ?? 0
    const arr = byParent.get(parent) || []
    arr.push(d)
    byParent.set(parent, arr)
  }
  const walk = (parentId: number, level: number) => {
    const children = byParent.get(parentId) || []
    for (const child of children) {
      rows.push({ id: child.id, name: child.name, level })
      walk(child.id, level + 1)
    }
  }
  walk(0, 0)
  return rows
})

const canSave = computed(() => !!activeRole.value && isSuper.value)

function roleLabel(role: Role): string {
  const code = String(role.code || '').toLowerCase()
  if (code.includes('super')) return '超级管理员'
  if (code.includes('admin')) return '管理员'
  if (code.includes('user') || code.includes('member') || code.includes('staff')) return '普通用户'

  const name = String(role.name || '').trim()
  if (!name || /^\?+$/.test(name) || name.includes('???')) return role.code || '未命名角色'
  return name
}

function onRoleChange() {
  const role = activeRole.value
  if (!role) {
    form.value = { data_scope: '1', dept_ids: [] }
    return
  }
  form.value = {
    data_scope: role.data_scope || '1',
    dept_ids: [...(role.dept_ids || [])],
  }
}

async function reload() {
  const [roleList, deptList, users] = await Promise.all([getRoles(), getDepts(), getUsers()])
  roles.value = roleList || []
  depts.value = deptList || []

  const meId = getCurrentUserIdFromToken()
  const me = (users || []).find((u: any) => Number(u.id) === Number(meId))
  isSuper.value = !!me?.is_super

  if (activeRoleId.value) onRoleChange()
}

async function save() {
  const role = activeRole.value
  if (!role || !isSuper.value) return

  await updateRole(role.id, {
    name: role.name,
    code: role.code,
    status: role.status,
    data_scope: form.value.data_scope,
    dept_ids: form.value.data_scope === '2' ? form.value.dept_ids : [],
  })
  await reload()
  onRoleChange()
  alert('保存成功')
}

onMounted(reload)
</script>

<style scoped>
.page__head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
}

.page__title {
  margin: 0;
  font-size: 20px;
}

.page__sub {
  margin: 6px 0 0;
  color: var(--muted);
  font-size: 13px;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.form-item {
  display: grid;
  gap: 6px;
}

.form-item.full {
  grid-column: 1 / -1;
}

.form-item span {
  color: var(--muted);
  font-size: 13px;
}

.input {
  width: 100%;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 8px 10px;
  background: #fff;
}

.dept-box {
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  max-height: 280px;
  overflow-y: auto;
  padding: 6px 0;
}

.dept-item {
  display: flex;
  align-items: center;
  gap: 8px;
  min-height: 32px;
  border-bottom: 1px solid var(--border);
}

.dept-item:last-child {
  border-bottom: 0;
}

.actions {
  margin-top: 12px;
  display: flex;
  gap: 8px;
}

.tip {
  margin: 10px 0 0;
  color: var(--muted);
  font-size: 13px;
}

.empty {
  color: var(--muted);
  padding: 10px;
}
</style>
