<template>
  <div class="page-container">
    <div class="page-header">
      <span class="page-title">服务人员管理</span>
      <el-button type="primary" @click="openDialog()">新增</el-button>
    </div>
    <div class="filter-bar">
      <el-input v-model="filters.keyword" placeholder="关键字搜索" clearable style="width: 200px" />
      <el-select v-model="filters.community_id" placeholder="所属社区" clearable style="width: 160px">
        <el-option v-for="c in communityOptions" :key="c.id" :label="c.community_name" :value="c.id" />
      </el-select>
      <el-select v-model="filters.service_category" placeholder="服务类型" clearable style="width: 120px">
        <el-option label="家政" value="家政" />
        <el-option label="医疗" value="医疗" />
        <el-option label="康复" value="康复" />
        <el-option label="心理" value="心理" />
        <el-option label="综合" value="综合" />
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
        <el-table-column prop="service_category" label="服务类型" />
        <el-table-column prop="skill_level" label="技能等级" />
        <el-table-column prop="hire_date" label="入职日期" />
        <el-table-column prop="status" label="状态" />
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
      <el-form ref="formRef" :model="form" :rules="rules" label-width="90px">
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
        <el-form-item label="服务类型" prop="service_category">
          <el-select v-model="form.service_category" placeholder="请选择" style="width: 100%">
            <el-option label="家政" value="家政" />
            <el-option label="医疗" value="医疗" />
            <el-option label="康复" value="康复" />
            <el-option label="心理" value="心理" />
            <el-option label="综合" value="综合" />
          </el-select>
        </el-form-item>
        <el-form-item label="技能等级" prop="skill_level">
          <el-select v-model="form.skill_level" placeholder="请选择" style="width: 100%">
            <el-option label="初级" value="初级" />
            <el-option label="中级" value="中级" />
            <el-option label="高级" value="高级" />
          </el-select>
        </el-form-item>
        <el-form-item label="入职日期" prop="hire_date">
          <el-date-picker v-model="form.hire_date" type="date" placeholder="选择日期" value-format="YYYY-MM-DD" style="width: 100%" />
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-select v-model="form.status" placeholder="请选择" style="width: 100%">
            <el-option label="在岗" value="在岗" />
            <el-option label="休假" value="休假" />
            <el-option label="离职" value="离职" />
          </el-select>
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
import { communityApi, staffApi } from '@/api'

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
  service_category: ''
})
const form = ref({
  name: '',
  gender: '',
  age: null,
  community_id: '',
  service_category: '',
  skill_level: '',
  hire_date: '',
  status: ''
})
const rules = {
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  gender: [{ required: true, message: '请选择性别', trigger: 'change' }],
  community_id: [{ required: true, message: '请选择所属社区', trigger: 'change' }]
}

const loadData = async () => {
  try {
    const res = await staffApi.list({
      page: page.value,
      pageSize: pageSize.value,
      keyword: filters.value.keyword || undefined,
      community_id: filters.value.community_id || undefined,
      service_category: filters.value.service_category || undefined
    })
    tableData.value = res.data?.list ?? res.data ?? []
    total.value = res.data?.total ?? res.total ?? 0
  } catch (e) {
    ElMessage.error(e.message || '加载失败')
  }
}

const resetFilters = () => {
  filters.value = { keyword: '', community_id: '', service_category: '' }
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
        service_category: '',
        skill_level: '',
        hire_date: '',
        status: ''
      }
  dialogVisible.value = true
}

const handleSubmit = async () => {
  await formRef.value?.validate()
  try {
    if (isEdit.value) {
      await staffApi.update(form.value.id, form.value)
      ElMessage.success('更新成功')
    } else {
      await staffApi.add(form.value)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    loadData()
  } catch (e) {
    ElMessage.error(e.message || '操作失败')
  }
}

const handleDelete = async (row) => {
  await ElMessageBox.confirm('确定要删除该服务人员吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  })
  try {
    await staffApi.del(row.id)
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
