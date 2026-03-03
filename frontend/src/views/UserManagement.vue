<template>
  <div class="page">
    <div class="page__head"><h2>用户管理（头像上传示例）</h2></div>
    <div class="content">
      <table style="width:100%">
        <tr v-for="u in users" :key="u.id">
          <td style="width:48px"><img :src="u.avatar_url || gravatar(u.email)" style="width:40px;height:40px;border-radius:50%"/></td>
          <td>{{ u.nickname || u.username }}</td>
          <td>{{ u.email }}</td>
          <td>
            <template v-if="isSuper || (meId && meId === u.id)">
              <input type="file" @change="onFile($event, u)" />
            </template>
            <template v-else>
              <span style="color:#888">无权限上传</span>
            </template>
          </td>
        </tr>
      </table>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { getUsers, uploadAvatar } from '@/api/user'
import { getCurrentUserIdFromToken } from '@/utils/jwt'

const users = ref<any[]>([])
const isSuper = ref(false)
const meId = ref<number | null>(null)

onMounted(async ()=>{
  users.value = await getUsers()
  try{
    const ulist = users.value
    const me = getCurrentUserIdFromToken()
    meId.value = me
    const cu = ulist.find((x:any)=>Number(x.id)===Number(me))
    isSuper.value = !!(cu && cu.is_super)
  }catch(e){ isSuper.value = false }
})

function gravatar(email: string|undefined){
  if(!email) return ''
  return `https://www.gravatar.com/avatar/${md5((email||'').trim().toLowerCase())}?d=identicon&s=128`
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

function md5(str:string){
  // small inline md5 implementation for gravatar
  function rotl(n:number,c:number){return (n<<c)|(n>>>(32-c))}
  function toHex(i:number){let s='';let v=i>>>0;for(let j=0;j<4;j++){s+=('0'+(v&0xff).toString(16)).slice(-2);v=v>>>8}return s}
  const utf8 = unescape(encodeURIComponent(str))
  const msg:number[]=[]
  for(let i=0;i<utf8.length;i++) msg.push(utf8.charCodeAt(i))
  const l = msg.length*8
  msg.push(0x80)
  while((msg.length*8)%512 !== 448) msg.push(0)
  for(let i=0;i<8;i++) msg.push((l>>>(8*i))&0xff)
  let a=1732584193,b=-271733879,c=-1732584194,d=271733878
  const T = [0xd76aa478,0xe8c7b756,0x242070db,0xc1bdceee,0xf57c0faf,0x4787c62a,0xa8304613,0xfd469501,0x698098d8,0x8b44f7af,0xffff5bb1,0x895cd7be,0x6b901122,0xfd987193,0xa679438e,0x49b40821,0xf61e2562,0xc040b340,0x265e5a51,0xe9b6c7aa,0xd62f105d,0x02441453,0xd8a1e681,0xe7d3fbc8,0x21e1cde6,0xc33707d6,0xf4d50d87,0x455a14ed,0xa9e3e905,0xfcefa3f8,0x676f02d9,0x8d2a4c8a,0xfffa3942,0x8771f681,0x6d9d6122,0xfde5380c,0xa4beea44,0x4bdecfa9,0xf6bb4b60,0xbebfbc70,0x289b7ec6,0xeaa127fa,0xd4ef3085,0x04881d05,0xd9d4d039,0xe6db99e5,0x1fa27cf8,0xc4ac5665,0xf4292244,0x432aff97,0xab9423a7,0xfc93a039,0x655b59c3,0x8f0ccc92,0xffeff47d,0x85845dd1,0x6fa87e4f,0xfe2ce6e0,0xa3014314,0x4e0811a1,0xf7537e82,0xbd3af235,0x2ad7d2bb,0xeb86d391]
  const sArr = [7,12,17,22,7,12,17,22,7,12,17,22,7,12,17,22,5,9,14,20,5,9,14,20,5,9,14,20,5,9,14,20,4,11,16,23,4,11,16,23,4,11,16,23,4,11,16,23,6,10,15,21,6,10,15,21,6,10,15,21,6,10,15,21]
  for(let i=0;i<msg.length;i+=64){
    const chunk = msg.slice(i,i+64)
    const X:number[]=[]
    for(let j=0;j<64;j+=4) X.push((chunk[j]||0)|(chunk[j+1]<<8)|(chunk[j+2]<<16)|(chunk[j+3]<<24))
    let A=a,B=b,C=c,D=d
    for(let j=0;j<64;j++){
      let F:number,g:number
      if(j<16){F=(B&C)|(~B&D);g=j}
      else if(j<32){F=(D&B)|(~D&C);g=(5*j+1)%16}
      else if(j<48){F=B^C^D;g=(3*j+5)%16}
      else{F=C^(B|~D);g=(7*j)%16}
      const tmp=D;D=C;C=B
      const sum = (A + F + T[j] + X[g]) | 0
      B = (B + rotl(sum, sArr[j])) | 0
      A = tmp
    }
    a = (a + A) | 0; b = (b + B) | 0; c = (c + C) | 0; d = (d + D) | 0
  }
  function rotl(n:number,c:number){return (n<<c)|(n>>>(32-c))}
  return toHex(a)+toHex(b)+toHex(c)+toHex(d)
  function toHex(i:number){let s='';let v=i>>>0;for(let j=0;j<4;j++){s+=('0'+(v&0xff).toString(16)).slice(-2);v=v>>>8}return s}
}
</script>

<style scoped>
.content{padding:12px;background:#fff;border-radius:6px}
</style>
