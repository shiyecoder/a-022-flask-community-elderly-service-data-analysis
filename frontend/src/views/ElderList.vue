<template>
  <div class="page-container">
    <div class="page-header">
      <span class="page-title">老人管理</span>
      <el-button type="primary" @click="openDialog()">新增</el-button>
    </div>
    <div class="filter-bar">
      <el-input v-model="filters.keyword" placeholder="关键字搜索" clearable style="width: 200px" />
      <el-select v-model="filters.community_id" placeholder="所属社区" clearable style="width: 160px">
        <el-option v-for="c in communityOptions" :key="c.id" :label="c.community_name" :value="c.id" />
      </el-select>
      <el-select v-model="filters.health_level" placeholder="健康状况" clearable style="width: 120px">
        <el-option label="健康" value="健康" />
        <el-option label="亚健康" value="亚健康" />
        <el-option label="慢性病" value="慢性病" />
        <el-option label="失能" value="失能" />
        <el-option label="半失能" value="半失能" />
      </el-select>
      <el-select v-model="filters.living_status" placeholder="居住状态" clearable style="width: 140px">
        <el-option label="独居" value="独居" />
        <el-option label="与子女同住" value="与子女同住" />
        <el-option label="与配偶同住" value="与配偶同住" />
        <el-option label="养老院" value="养老院" />
      </el-select>
      <el-button type="primary" @click="loadData">查询</el-button>
      <el-button @click="resetFilters">重置</el-button>
    </div>
    <div class="table-card">
      <el-table :data="tableData" stripe>
        <el-table-column prop="name" label="姓名" />
        <el-table-column prop="gender" label="性别" />
        <el-table-column prop="age" label="年龄" />
        <el-table-column prop="community_name" label="所属社区" />
        <el-table-column prop="health_level" label="健康状况" />
        <el-table-column prop="living_status" label="居住状态" />
        <el-table-column prop="education" label="学历" />
        <el-table-column prop="has_medical_insurance" label="医保" align="center">
          <template #default="{ row }">
            {{ row.has_medical_insurance === 1 ? '是' : '否' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" align="center">
          <template #default="{ row }">
            <el-button link type="primary" @click="openDialog(row)">编辑</el-button>
            <el-button link type="danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
    <div class="pagination-bar">
      <el-pagination
        v-model:current-page="page"
        v-model:page-size="pageSize"
        :total="total"
        :page-sizes="[10, 20, 50]"
        layout="total, sizes, prev, pager, next"
        @current-change="loadData"
        @size-change="loadData"
      />
    </div>
    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑' : '新增'" width="500px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="110px">
        <el-form-item label="姓名" prop="name">
          <el-input v-model="form.name" placeholder="请输入姓名" />
        </el-form-item>
        <el-form-item label="性别" prop="gender">
          <el-select v-model="form.gender" placeholder="请选择" style="width: 100%">
            <el-option label="男" value="男" />
            <el-option label="女" value="女" />
          </el-select>
        </el-form-item>
        <el-form-item label="年龄" prop="age">
          <el-input-number v-model="form.age" :min="1" :max="150" style="width: 100%" />
        </el-form-item>
        <el-form-item label="所属社区" prop="community_id">
          <el-select v-model="form.community_id" placeholder="请选择社区" style="width: 100%">
            <el-option v-for="c in communityOptions" :key="c.id" :label="c.community_name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="健康状况" prop="health_level">
          <el-select v-model="form.health_level" placeholder="请选择" style="width: 100%">
            <el-option label="健康" value="健康" />
            <el-option label="亚健康" value="亚健康" />
            <el-option label="慢性病" value="慢性病" />
            <el-option label="失能" value="失能" />
            <el-option label="半失能" value="半失能" />
          </el-select>
        </el-form-item>
        <el-form-item label="居住状态" prop="living_status">
          <el-select v-model="form.living_status" placeholder="请选择" style="width: 100%">
            <el-option label="独居" value="独居" />
            <el-option label="与子女同住" value="与子女同住" />
            <el-option label="与配偶同住" value="与配偶同住" />
            <el-option label="养老院" value="养老院" />
          </el-select>
        </el-form-item>
        <el-form-item label="学历" prop="education">
          <el-select v-model="form.education" placeholder="请选择" style="width: 100%">
            <el-option label="小学" value="小学" />
            <el-option label="初中" value="初中" />
            <el-option label="高中" value="高中" />
            <el-option label="大专" value="大专" />
            <el-option label="本科及以上" value="本科及以上" />
          </el-select>
        </el-form-item>
        <el-form-item label="医保" prop="has_medical_insurance">
          <el-switch v-model="form.has_medical_insurance" :active-value="1" :inactive-value="0" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { communityApi, elderApi } from '@/api'

const tableData = ref([])
const communityOptions = ref([])
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref(null)
const filters = ref({
  keyword: '',
  community_id: '',
  health_level: '',
  living_status: ''
})
const form = ref({
  name: '',
  gender: '',
  age: null,
  community_id: '',
  health_level: '',
  living_status: '',
  education: '',
  has_medical_insurance: 0
})
const rules = {
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  gender: [{ required: true, message: '请选择性别', trigger: 'change' }],
  community_id: [{ required: true, message: '请选择所属社区', trigger: 'change' }]
}

const loadData = async () => {
  try {
    const res = await elderApi.list({
      page: page.value,
      pageSize: pageSize.value,
      keyword: filters.value.keyword || undefined,
      community_id: filters.value.community_id || undefined,
      health_level: filters.value.health_level || undefined,
      living_status: filters.value.living_status || undefined
    })
    tableData.value = res.data?.list ?? res.data ?? []
    total.value = res.data?.total ?? res.total ?? 0
  } catch (e) {
    ElMessage.error(e.message || '加载失败')
  }
}

const resetFilters = () => {
  filters.value = { keyword: '', community_id: '', health_level: '', living_status: '' }
  page.value = 1
  loadData()
}

const openDialog = (row) => {
  isEdit.value = !!row
  form.value = row
    ? { ...row }
    : {
        name: '',
        gender: '',
        age: null,
        community_id: '',
        health_level: '',
        living_status: '',
        education: '',
        has_medical_insurance: 0
      }
  dialogVisible.value = true
}

const handleSubmit = async () => {
  await formRef.value?.validate()
  try {
    if (isEdit.value) {
      await elderApi.update(form.value.id, form.value)
      ElMessage.success('更新成功')
    } else {
      await elderApi.add(form.value)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    loadData()
  } catch (e) {
    ElMessage.error(e.message || '操作失败')
  }
}

const handleDelete = async (row) => {
  await ElMessageBox.confirm('确定要删除该老人记录吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  })
  try {
    await elderApi.del(row.id)
    ElMessage.success('删除成功')
    loadData()
  } catch (e) {
    ElMessage.error(e.message || '删除失败')
  }
}

onMounted(async () => {
  const res = await communityApi.all()
  communityOptions.value = res.data ?? []
  loadData()
})
</script>

<style scoped lang="scss">
.page-container {
  :deep(.el-button--primary) {
    background-color: #2563eb !important;
    border-color: #2563eb !important;
  }
}
</style>
