<template>
  <div class="page">
    <div class="page__head">
      <div>
        <h2 class="page__title">用户管理</h2>
        <p class="page__sub">用户资料、角色分配与头像维护</p>
      </div>
      <UiButton v-if="canCreateUser" variant="primary" @click="openCreateDialog">创建用户</UiButton>
    </div>

    <UiCard>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>头像</th>
              <th>用户名</th>
              <th>邮箱</th>
              <th>所属部门</th>
              <th>角色</th>
              <th>数据权限</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="user in users" :key="user.id">
              <td><img :src="user.avatar_url || gravatar(user.email)" class="avatar-md" /></td>
              <td>
                <span>{{ user.nickname || user.username }}</span>
                <span v-if="loginStatusText(user.phone)" class="login-mark">{{ loginStatusText(user.phone) }}</span>
              </td>
              <td>{{ user.email || '-' }}</td>
              <td>{{ deptText(user.dept_id) }}</td>
              <td>{{ roleText(user.role_ids) }}</td>
              <td>{{ dataScopeText(user) }}</td>
              <td>
                <input :ref="(el) => setFileInputRef(user.id, el)" type="file" class="hidden" @change="onFile($event, user)" />
                <template v-if="canOperateUser(user) || (meId && meId === user.id)">
                  <div class="op-row">
                    <UiButton v-if="canAssignRole(user)" size="sm" variant="default" @click="openRoleDialog(user)">分配角色</UiButton>
                    <UiButton v-if="canEditUser(user)" size="sm" variant="default" @click="openEditDialog(user)">编辑</UiButton>
                    <UiButton v-if="canDeleteUser(user)" size="sm" variant="danger" @click="confirmDeleteUser(user)">删除</UiButton>
                    <UiButton v-if="canUploadAvatar(user)" size="sm" variant="default" @click="pickFile(user.id)">上传头像</UiButton>
                    <UiButton v-if="canUploadAvatar(user)" size="sm" variant="default" @click="openPresetDialog(user)">选择预设头像</UiButton>
                  </div>
                </template>
                <span v-else class="muted">无权限操作</span>
              </td>
            </tr>
            <tr v-if="users.length === 0">
              <td colspan="7" class="empty">暂无数据</td>
            </tr>
          </tbody>
        </table>
      </div>
    </UiCard>

    <UiModal v-if="createDialogVisible" @close="closeCreateDialog">
      <template #title>创建用户</template>
      <div class="form-grid">
        <label class="form-item">
          <span>用户名</span>
          <input v-model.trim="createForm.username" class="input" placeholder="请输入用户名" />
        </label>
        <label class="form-item">
          <span>密码</span>
          <input v-model="createForm.password" class="input" type="password" placeholder="请输入密码" />
        </label>
        <label class="form-item">
          <span>昵称</span>
          <input v-model.trim="createForm.nickname" class="input" placeholder="请输入昵称" />
        </label>
        <label class="form-item">
          <span>邮箱</span>
          <input v-model.trim="createForm.email" class="input" placeholder="请输入邮箱" />
        </label>
        <label class="form-item">
          <span>手机号</span>
          <input v-model.trim="createForm.phone" class="input" placeholder="请输入手机号" />
        </label>
        <label class="form-item">
          <span>所属部门（用户归属）</span>
          <select v-model.number="createForm.dept_id" class="input" :disabled="isAdmin">
            <option :value="0">请选择部门</option>
            <option v-for="d in activeDepts" :key="d.id" :value="d.id">{{ d.name }}</option>
          </select>
        </label>
        <label class="form-item">
          <span>数据权限</span>
          <select v-model="createForm.data_scope" class="input">
            <option v-for="opt in dataScopeOptions" :key="opt.value" :value="opt.value">{{ opt.label }}</option>
          </select>
        </label>
        <div v-if="createForm.data_scope === '2'" class="form-item full">
          <span>自定义可访问部门</span>
          <div class="checks-wrap">
            <label v-for="d in scopeDeptOptions" :key="`c-${d.id}`" class="check-item">
              <input type="checkbox" :value="d.id" v-model="createForm.scope_dept_ids" />
              <span>{{ d.name }}</span>
            </label>
          </div>
        </div>
        <div class="form-item full">
          <span>角色分配</span>
          <div class="level-bar">
            <UiButton size="sm" variant="default" :disabled="activeRoles.length === 0" @click="applyCreateLevel('super')">超管级</UiButton>
            <UiButton size="sm" variant="default" :disabled="activeRoles.length === 0" @click="applyCreateLevel('admin')">管理员级</UiButton>
            <UiButton size="sm" variant="default" :disabled="activeRoles.length === 0" @click="applyCreateLevel('user')">普通用户级</UiButton>
            <UiButton size="sm" variant="default" @click="createForm.role_ids = []">清空</UiButton>
            <UiButton v-if="isSuper && activeRoles.length === 0" size="sm" variant="primary" @click="initDefaultRoles">初始化默认角色</UiButton>
          </div>
          <div class="checks-wrap">
            <label v-for="r in activeRoles" :key="r.id" class="check-item">
              <input type="checkbox" :value="r.id" v-model="createForm.role_ids" />
              <span>{{ r.code }}</span>
            </label>
            <div v-if="activeRoles.length === 0" class="empty">暂无角色，请先初始化默认角色</div>
          </div>
        </div>
      </div>
      <template #footer>
        <UiButton variant="default" @click="closeCreateDialog">取消</UiButton>
        <UiButton variant="primary" :disabled="!canSubmitCreate" @click="submitCreate">创建</UiButton>
      </template>
    </UiModal>

    <UiModal v-if="roleDialogVisible" @close="closeRoleDialog">
      <template #title>分配角色 - {{ roleTargetUser?.nickname || roleTargetUser?.username || '' }}</template>
      <div class="level-bar" style="margin-bottom: 10px;">
        <UiButton size="sm" variant="default" :disabled="activeRoles.length === 0" @click="applyEditLevel('super')">超管级</UiButton>
        <UiButton size="sm" variant="default" :disabled="activeRoles.length === 0" @click="applyEditLevel('admin')">管理员级</UiButton>
        <UiButton size="sm" variant="default" :disabled="activeRoles.length === 0" @click="applyEditLevel('user')">普通用户级</UiButton>
        <UiButton size="sm" variant="default" @click="roleEditIds = []">清空</UiButton>
        <UiButton v-if="isSuper && activeRoles.length === 0" size="sm" variant="primary" @click="initDefaultRoles">初始化默认角色</UiButton>
      </div>
      <div class="checks-wrap">
        <label v-for="r in activeRoles" :key="r.id" class="check-item">
          <input type="checkbox" :value="r.id" v-model="roleEditIds" />
          <span>{{ r.code }}</span>
        </label>
        <div v-if="activeRoles.length === 0" class="empty">暂无角色，请先初始化默认角色</div>
      </div>
      <template #footer>
        <UiButton variant="default" @click="closeRoleDialog">取消</UiButton>
        <UiButton variant="primary" :disabled="!roleTargetUser" @click="submitRoleUpdate">保存</UiButton>
      </template>
    </UiModal>

    <UiModal v-if="editDialogVisible" @close="closeEditDialog">
      <template #title>修改用户 - {{ editTargetUser?.nickname || editTargetUser?.username || '' }}</template>
      <div class="form-grid">
        <label class="form-item">
          <span>昵称</span>
          <input v-model.trim="editForm.nickname" class="input" placeholder="请输入昵称" />
        </label>
        <label class="form-item">
          <span>邮箱</span>
          <input v-model.trim="editForm.email" class="input" placeholder="请输入邮箱" />
        </label>
        <label class="form-item">
          <span>手机号</span>
          <input v-model.trim="editForm.phone" class="input" placeholder="请输入手机号" />
        </label>
        <label class="form-item" v-if="canManageUsers">
          <span>所属部门（用户归属）</span>
          <select v-model.number="editForm.dept_id" class="input" :disabled="isAdmin">
            <option :value="0">请选择部门</option>
            <option v-for="d in activeDepts" :key="d.id" :value="d.id">{{ d.name }}</option>
          </select>
        </label>
        <label class="form-item" v-if="canManageUsers">
          <span>数据权限</span>
          <select v-model="editForm.data_scope" class="input">
            <option v-for="opt in dataScopeOptions" :key="`e-${opt.value}`" :value="opt.value">{{ opt.label }}</option>
          </select>
        </label>
        <div v-if="canManageUsers && editForm.data_scope === '2'" class="form-item full">
          <span>自定义可访问部门</span>
          <div class="checks-wrap">
            <label v-for="d in scopeDeptOptions" :key="`e-${d.id}`" class="check-item">
              <input type="checkbox" :value="d.id" v-model="editForm.scope_dept_ids" />
              <span>{{ d.name }}</span>
            </label>
          </div>
        </div>
        <label class="form-item" v-if="canManageUsers">
          <span>状态</span>
          <select v-model="editForm.status" class="input">
            <option value="0">正常</option>
            <option value="1">停用</option>
          </select>
        </label>
        <label class="form-item full">
          <span>新密码（留空则不修改）</span>
          <input v-model="editForm.password" class="input" type="password" placeholder="请输入新密码" />
        </label>
      </div>
      <template #footer>
        <UiButton variant="default" @click="closeEditDialog">取消</UiButton>
        <UiButton variant="primary" :disabled="!editTargetUser" @click="submitEditUser">保存</UiButton>
      </template>
    </UiModal>

    <UiModal v-if="presetDialogVisible" @close="closePresetDialog">
      <template #title>选择预设头像 - {{ presetTargetUser?.nickname || presetTargetUser?.username || '' }}</template>
      <div class="preset-grid-wrap">
        <div class="preset-search-wrap">
          <input v-model="presetSearch" class="preset-search" placeholder="搜索文件名，如 avatar1" />
        </div>
        <div v-if="avatarPresets.length === 0" class="empty">暂无预设头像，请先放入头像文件</div>
        <div v-else-if="filteredPresets.length > 0" class="preset-grid">
          <button
            v-for="p in filteredPresets"
            :key="p.name"
            class="preset-item"
            :class="{ 'is-selected': chosenPresetName === p.name }"
            @click="chosenPresetName = p.name"
          >
            <img :src="p.url" :alt="p.name" class="preset-item__img" />
            <div class="preset-item__name">{{ p.name }}</div>
          </button>
        </div>
        <div v-else class="empty">未找到匹配文件</div>
      </div>
      <template #footer>
        <UiButton variant="default" @click="closePresetDialog">取消</UiButton>
        <UiButton variant="primary" :disabled="!chosenPresetName || !presetTargetUser" @click="confirmApplyPreset">应用</UiButton>
      </template>
    </UiModal>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, type ComponentPublicInstance } from 'vue'
import { md5 } from '@/utils/md5'
import { createUser, deleteUser, getUsers, updateUser, uploadAvatar, getAvatarPresets, setAvatarPreset } from '@/api/user'
import { createRole, getRoleLevelMapping, getRoles, type Role } from '@/api/role'
import { getDepts, type Dept } from '@/api/dept'
import { getCurrentUserIdFromToken } from '@/utils/jwt'
import UiButton from '@/components/ui/UiButton.vue'
import UiCard from '@/components/ui/UiCard.vue'
import UiModal from '@/components/ui/UiModal.vue'

const users = ref<any[]>([])
const roles = ref<Role[]>([])
const depts = ref<Dept[]>([])
const isSuper = ref(false)
const isAdmin = ref(false)
const meDeptId = ref<number | null>(null)
const meId = ref<number | null>(null)
const fileInputRefs = ref<Record<number, HTMLInputElement | null>>({})
const avatarPresets = ref<{ name: string; url: string }[]>([])
const presetDialogVisible = ref(false)
const presetTargetUser = ref<any | null>(null)
const chosenPresetName = ref('')
const presetSearch = ref('')
const createDialogVisible = ref(false)
const roleDialogVisible = ref(false)
const roleTargetUser = ref<any | null>(null)
const roleEditIds = ref<number[]>([])
const editDialogVisible = ref(false)
const editTargetUser = ref<any | null>(null)
const editForm = ref({
  nickname: '',
  email: '',
  phone: '',
  dept_id: 0,
  data_scope: 'role',
  scope_dept_ids: [] as number[],
  status: '0',
  password: '',
})
const roleLevelMapping = ref<{ super: string[]; admin: string[]; user: string[] }>({
  super: [],
  admin: [],
  user: [],
})
const credentialStoreKey = 'user_mgmt_login_credentials'
const loginCredentials = ref<Record<string, string>>({})
const loginStatus = ref<Record<string, 'ok' | 'fail' | 'unknown' | 'checking'>>({})
const createForm = ref({
  username: '',
  password: '',
  nickname: '',
  email: '',
  phone: '',
  dept_id: 0,
  data_scope: 'role',
  scope_dept_ids: [] as number[],
  role_ids: [] as number[],
})

const activeRoles = computed(() => roles.value.filter((r) => String(r.status ?? '0') !== '1'))
const activeDepts = computed(() => depts.value.filter((d) => String(d.status ?? '0') !== '1'))
const canSubmitCreate = computed(() => {
  if (!createForm.value.username || !createForm.value.password || !createForm.value.phone || !createForm.value.dept_id) return false
  if (createForm.value.data_scope === '2' && createForm.value.scope_dept_ids.length === 0) return false
  return true
})
const canManageUsers = computed(() => isSuper.value || isAdmin.value)
const canCreateUser = computed(() => isSuper.value || isAdmin.value)
const dataScopeOptions = computed(() => {
  const opts = [
    { value: 'role', label: '跟随角色配置' },
    { value: '2', label: '自定义部门数据权限' },
    { value: '3', label: '本部门数据权限' },
    { value: '4', label: '本部门及以下数据权限' },
    { value: '5', label: '仅本人数据权限' },
  ]
  if (isSuper.value) opts.unshift({ value: '1', label: '全部数据权限' })
  return opts
})
const scopeDeptOptions = computed(() => {
  if (isAdmin.value && !isSuper.value) {
    return activeDepts.value.filter((d) => Number(d.id) === Number(meDeptId.value || 0))
  }
  return activeDepts.value
})

type RoleLevel = 'super' | 'admin' | 'user'

const filteredPresets = computed(() => {
  const key = presetSearch.value.trim().toLowerCase()
  if (!key) return avatarPresets.value
  return avatarPresets.value.filter((p) => p.name.toLowerCase().includes(key))
})

onMounted(async ()=>{
  loadLocalCredentials()
  await loadUsersAndRoles()
  try {
    avatarPresets.value = await getAvatarPresets()
  } catch (e) {
    avatarPresets.value = []
  }
})

function gravatar(email: string|undefined){
  if(!email) return ''
  return `https://www.gravatar.com/avatar/${md5((email||'').trim().toLowerCase())}?d=identicon&s=128`
}

async function loadUsersAndRoles() {
  const [userList, roleList, deptList] = await Promise.all([getUsers(), getRoles(), getDepts()])
  users.value = userList
  roles.value = roleList
  depts.value = deptList
  try {
    roleLevelMapping.value = await getRoleLevelMapping()
  } catch (e) {
    roleLevelMapping.value = { super: [], admin: [], user: [] }
  }

  try {
    const me = getCurrentUserIdFromToken()
    meId.value = me
    const cu = users.value.find((x: any) => Number(x.id) === Number(me))
    isSuper.value = !!(cu && cu.is_super)
    isAdmin.value = !isSuper.value && resolveLevelByRoleIds(cu?.role_ids || []) === 'admin'
    meDeptId.value = Number(cu?.dept_id || 0) || null
  } catch (e) {
    isSuper.value = false
    isAdmin.value = false
    meDeptId.value = null
  }

  await verifyUsersLoginStatus()
}

function loadLocalCredentials() {
  try {
    const raw = sessionStorage.getItem(credentialStoreKey)
    if (!raw) return
    const parsed = JSON.parse(raw)
    if (parsed && typeof parsed === 'object') {
      loginCredentials.value = parsed as Record<string, string>
    }
  } catch (e) {
    loginCredentials.value = {}
  }
}

function saveLocalCredentials() {
  sessionStorage.setItem(credentialStoreKey, JSON.stringify(loginCredentials.value))
}

function rememberUserCredential(phone: string, password: string) {
  if (!phone || !password) return
  loginCredentials.value[phone] = password
  saveLocalCredentials()
}

function defaultKnownPassword(phone: string): string | undefined {
  if (phone === '13800000000') return 'admin123'
  if (phone === '13800000001') return 'user123'
  return undefined
}

function resolveUserPassword(phone: string): string | undefined {
  return loginCredentials.value[phone] || defaultKnownPassword(phone)
}

async function verifySingleLogin(phone: string, password: string): Promise<boolean> {
  const apiBase = (import.meta as any).env?.VITE_API_BASE_URL || 'http://127.0.0.1:8000'
  const resp = await fetch(`${apiBase}/api/v1/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ phone, password }),
  })
  return resp.ok
}

async function verifyUsersLoginStatus() {
  for (const user of users.value) {
    const phone = String(user.phone || '')
    const password = resolveUserPassword(phone)
    if (!phone || !password) {
      loginStatus.value[phone] = 'unknown'
      continue
    }

    loginStatus.value[phone] = 'checking'
    try {
      const ok = await verifySingleLogin(phone, password)
      loginStatus.value[phone] = ok ? 'ok' : 'fail'
    } catch (e) {
      loginStatus.value[phone] = 'fail'
    }
  }
}

function loginStatusText(phone?: string): string {
  const state = loginStatus.value[String(phone || '')]
  if (state === 'ok') return '（可正常登录）'
  if (state === 'fail') return '（应无法正常登录）'
  if (state === 'checking') return '（登录校验中）'
  if (state === 'unknown') return '（未验证）'
  return ''
}

function normalizeCodes(codes?: string[]) {
  return (codes || []).map((x) => String(x || '').toLowerCase())
}

function resolveLevelByRoleIds(roleIds?: number[]): RoleLevel {
  const selectedCodes = (roleIds || [])
    .map((id) => (roles.value.find((r) => r.id === id)?.code || '').toLowerCase())
    .filter(Boolean)

  const superCodes = normalizeCodes(roleLevelMapping.value.super)
  const adminCodes = normalizeCodes(roleLevelMapping.value.admin)

  if (selectedCodes.some((code) => superCodes.includes(code) || code.includes('super') || code.includes('root'))) {
    return 'super'
  }
  if (selectedCodes.some((code) => adminCodes.includes(code) || code.includes('admin') || code.includes('manager'))) {
    return 'admin'
  }
  return 'user'
}

async function onFile(e: Event, u: any){
  const input = e.target as HTMLInputElement
  if(!input.files || input.files.length===0) return
  const f = input.files[0]
  const res:any = await uploadAvatar(u.id, f)
  if(res && res.avatar_url){
    // refresh users list
    users.value = await getUsers()
  }
}

function roleText(roleIds?: number[]) {
  if (!roleIds || roleIds.length === 0) return '-'
  const nameList = roleIds
    .map((id) => {
      const role = roles.value.find((r) => r.id === id)
      if (!role) return ''
      if ((role.code || '').toLowerCase().includes('super')) return '超级管理员'
      if ((role.code || '').toLowerCase().includes('admin')) return '管理员'
      if ((role.code || '').toLowerCase().includes('user')) return '普通用户'
      return role.code || role.name || ''
    })
    .filter(Boolean)
  return nameList.length ? nameList.join('、') : '-'
}

function deptText(deptId?: number | null) {
  if (!deptId) return '-'
  const dept = depts.value.find((d) => Number(d.id) === Number(deptId))
  return dept?.name || `#${deptId}`
}

function dataScopeText(user: any) {
  const ds = String(user?.data_scope || 'role')
  if (ds === '1') return '全部数据'
  if (ds === '2') {
    const names = (user?.scope_dept_ids || [])
      .map((id: number) => deptText(id))
      .filter(Boolean)
    return names.length ? `自定义(${names.join('、')})` : '自定义部门'
  }
  if (ds === '3') return '本部门'
  if (ds === '4') return '本部门及以下'
  if (ds === '5') return '仅本人'
  return '跟随角色'
}

function resolveRoleIdsByLevel(level: RoleLevel): number[] {
  const mappingCodes = roleLevelMapping.value[level] || []
  if (mappingCodes.length > 0) {
    const target = new Set(mappingCodes.map((x) => String(x || '').toLowerCase()))
    const idsByConfig = activeRoles.value
      .filter((r) => target.has((r.code || '').toLowerCase()))
      .map((r) => r.id)
    if (idsByConfig.length > 0) return Array.from(new Set(idsByConfig))
  }

  const byCode = (keywords: string[]) => activeRoles.value
    .filter((r) => {
      const code = (r.code || '').toLowerCase()
      return keywords.some((k) => code.includes(k))
    })
    .map((r) => r.id)

  if (level === 'super') {
    const ids = byCode(['super', 'root'])
    if (ids.length > 0) return Array.from(new Set(ids))
    return activeRoles.value.slice(0, 1).map((r) => r.id)
  }

  if (level === 'admin') {
    const ids = byCode(['admin', 'manager'])
    if (ids.length > 0) return Array.from(new Set(ids))
    return activeRoles.value.slice(0, Math.min(2, activeRoles.value.length)).map((r) => r.id)
  }

  const ids = byCode(['user', 'member', 'staff'])
  if (ids.length > 0) return Array.from(new Set(ids))
  return activeRoles.value.slice(-1).map((r) => r.id)
}

function applyCreateLevel(level: RoleLevel) {
  createForm.value.role_ids = resolveRoleIdsByLevel(level)
}

function applyEditLevel(level: RoleLevel) {
  roleEditIds.value = resolveRoleIdsByLevel(level)
}

function canOperateUser(user: any) {
  if (!user) return false
  if (isSuper.value) return true
  if (isAdmin.value) {
    if (user.is_super) return false
    return Number(user.dept_id || 0) === Number(meDeptId.value || 0)
  }
  return Number(user.id) === Number(meId.value)
}

function canAssignRole(user: any) {
  return canManageUsers.value && canOperateUser(user)
}

function canEditUser(user: any) {
  return canOperateUser(user)
}

function canDeleteUser(user: any) {
  if (!canManageUsers.value) return false
  if (!canOperateUser(user)) return false
  return Number(user.id) !== Number(meId.value)
}

function canUploadAvatar(user: any) {
  return canOperateUser(user) || Number(user.id) === Number(meId.value)
}

function openCreateDialog() {
  if (!canCreateUser.value) return
  createForm.value = {
    username: '',
    password: '',
    nickname: '',
    email: '',
    phone: '',
    dept_id: Number(meDeptId.value || 0),
    data_scope: isAdmin.value ? '3' : 'role',
    scope_dept_ids: [],
    role_ids: [],
  }
  createDialogVisible.value = true
}

function closeCreateDialog() {
  createDialogVisible.value = false
}

async function submitCreate() {
  if (!canCreateUser.value || !canSubmitCreate.value) return
  const createdPhone = createForm.value.phone
  const createdPassword = createForm.value.password
  await createUser({
    username: createForm.value.username,
    password: createdPassword,
    nickname: createForm.value.nickname || undefined,
    email: createForm.value.email || undefined,
    phone: createdPhone || undefined,
    dept_id: createForm.value.dept_id || undefined,
    data_scope: createForm.value.data_scope,
    scope_dept_ids: createForm.value.data_scope === '2' ? createForm.value.scope_dept_ids : [],
    role_ids: createForm.value.role_ids,
  })

  rememberUserCredential(createdPhone, createdPassword)
  await loadUsersAndRoles()
  closeCreateDialog()
}

function openRoleDialog(user: any) {
  roleTargetUser.value = user
  roleEditIds.value = [...(user.role_ids || [])]
  roleDialogVisible.value = true
}

function closeRoleDialog() {
  roleDialogVisible.value = false
  roleTargetUser.value = null
  roleEditIds.value = []
}

async function submitRoleUpdate() {
  if (!roleTargetUser.value) return
  await updateUser(roleTargetUser.value.id, { role_ids: roleEditIds.value })
  await loadUsersAndRoles()
  closeRoleDialog()
}

function openEditDialog(user: any) {
  editTargetUser.value = user
  editForm.value = {
    nickname: user.nickname || '',
    email: user.email || '',
    phone: user.phone || '',
    dept_id: Number(user.dept_id || 0),
    data_scope: String(user.data_scope || 'role'),
    scope_dept_ids: [...(user.scope_dept_ids || [])],
    status: String(user.status ?? '0'),
    password: '',
  }
  editDialogVisible.value = true
}

function closeEditDialog() {
  editDialogVisible.value = false
  editTargetUser.value = null
  editForm.value = { nickname: '', email: '', phone: '', dept_id: 0, data_scope: 'role', scope_dept_ids: [], status: '0', password: '' }
}

async function submitEditUser() {
  if (!editTargetUser.value) return
  const editedPhone = String(editTargetUser.value.phone || '')
  const newPassword = editForm.value.password || undefined
  await updateUser(editTargetUser.value.id, {
    nickname: editForm.value.nickname || undefined,
    email: editForm.value.email || undefined,
    phone: editForm.value.phone || undefined,
    dept_id: canManageUsers.value ? (editForm.value.dept_id || undefined) : undefined,
    data_scope: canManageUsers.value ? editForm.value.data_scope : undefined,
    scope_dept_ids: canManageUsers.value && editForm.value.data_scope === '2' ? editForm.value.scope_dept_ids : [],
    status: canManageUsers.value ? editForm.value.status : undefined,
    password: newPassword,
  })

  if (editedPhone && newPassword) {
    rememberUserCredential(editedPhone, newPassword)
  }
  await loadUsersAndRoles()
  closeEditDialog()
}

async function confirmDeleteUser(user: any) {
  const ok = window.confirm(`确认删除用户「${user.nickname || user.username}」吗？`)
  if (!ok) return
  await deleteUser(user.id)
  const phone = String(user.phone || '')
  if (phone) {
    delete loginCredentials.value[phone]
    delete loginStatus.value[phone]
    saveLocalCredentials()
  }
  await loadUsersAndRoles()
}

async function initDefaultRoles() {
  const defaults = [
    { name: '超级管理员', code: 'super_admin', status: '0' },
    { name: '管理员', code: 'admin', status: '0' },
    { name: '普通用户', code: 'user', status: '0' },
  ]
  for (const role of defaults) {
    await createRole(role)
  }
  await loadUsersAndRoles()
}

function setFileInputRef(id: number, el: Element | ComponentPublicInstance | null) {
  fileInputRefs.value[id] = el as HTMLInputElement | null
}

function pickFile(id: number) {
  fileInputRefs.value[id]?.click()
}

function openPresetDialog(user: any) {
  presetTargetUser.value = user
  chosenPresetName.value = ''
  presetSearch.value = ''
  presetDialogVisible.value = true
}

function closePresetDialog() {
  presetDialogVisible.value = false
  presetTargetUser.value = null
  chosenPresetName.value = ''
  presetSearch.value = ''
}

async function confirmApplyPreset() {
  if (!presetTargetUser.value || !chosenPresetName.value) return
  await setAvatarPreset(presetTargetUser.value.id, chosenPresetName.value)
  users.value = await getUsers()
  closePresetDialog()
}

// use shared md5
</script>

<style scoped>
.page__head {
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

.table-wrap {
  overflow-x: auto;
}

.page__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

table {
  width: 100%;
  border-collapse: collapse;
}

th,
td {
  padding: 10px;
  border-bottom: 1px solid var(--border);
  text-align: left;
}

th {
  color: var(--muted);
  font-size: 12px;
}

.hidden {
  display: none;
}

.muted {
  color: var(--muted);
  font-size: 13px;
}

.login-mark {
  margin-left: 6px;
  color: var(--muted);
  font-size: 12px;
}

.op-row {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.preset-grid-wrap {
  max-height: 56vh;
  overflow: auto;
}

.preset-search-wrap {
  margin-bottom: 10px;
}

.preset-search {
  width: 100%;
  height: 36px;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 0 10px;
}

.preset-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(130px, 1fr));
  gap: 10px;
}

.preset-item {
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  background: #fff;
  padding: 8px;
  cursor: pointer;
  text-align: left;
}

.preset-item.is-selected {
  border-color: rgba(37, 99, 235, 0.6);
  box-shadow: var(--ring);
}

.preset-item__img {
  width: 100%;
  aspect-ratio: 1 / 1;
  object-fit: cover;
  border-radius: 8px;
}

.preset-item__name {
  margin-top: 6px;
  font-size: 12px;
  color: var(--muted);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.empty {
  color: var(--muted);
  text-align: center;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.form-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 13px;
}

.form-item.full {
  grid-column: 1 / -1;
}

.input {
  height: 36px;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 0 10px;
}

.checks-wrap {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px;
  max-height: 42vh;
  overflow: auto;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 10px;
}

.check-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
}

.level-bar {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 8px;
}
</style>
