<template>
  <div class="page-container">
    <div class="page-header">
      <span class="page-title">健康档案管理</span>
      <el-button type="primary" @click="openDialog()">新增</el-button>
    </div>
    <div class="filter-bar">
      <el-input v-model="filters.keyword" placeholder="老人姓名搜索" clearable style="width: 200px" />
      <el-button type="primary" @click="loadData">查询</el-button>
      <el-button @click="resetFilter">重置</el-button>
    </div>
    <div class="table-card">
      <el-table :data="tableData" stripe>
        <el-table-column prop="record_id" label="档案ID" />
        <el-table-column prop="elder_name" label="老人姓名" />
        <el-table-column prop="age" label="年龄" />
        <el-table-column prop="gender" label="性别" />
        <el-table-column prop="chronic_disease" label="慢性病" />
        <el-table-column prop="disability_type" label="残疾类型" />
        <el-table-column prop="disability_level" label="残疾等级" />
        <el-table-column prop="blood_type" label="血型" />
        <el-table-column prop="update_time" label="更新时间" />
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
    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑' : '新增'" width="600px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="老人ID" prop="elder_id">
          <el-input-number v-model="form.elder_id" :min="1" placeholder="请输入老人ID" style="width: 100%" />
        </el-form-item>
        <el-form-item label="慢性病" prop="chronic_disease">
          <el-select v-model="form.chronic_disease" placeholder="请选择慢性病" style="width: 100%">
            <el-option label="无" value="无" />
            <el-option label="高血压" value="高血压" />
            <el-option label="糖尿病" value="糖尿病" />
            <el-option label="冠心病" value="冠心病" />
            <el-option label="脑卒中" value="脑卒中" />
            <el-option label="高血压,糖尿病" value="高血压,糖尿病" />
            <el-option label="高血压,冠心病" value="高血压,冠心病" />
          </el-select>
        </el-form-item>
        <el-form-item label="残疾类型" prop="disability_type">
          <el-select v-model="form.disability_type" placeholder="请选择残疾类型" style="width: 100%">
            <el-option label="无" value="无" />
            <el-option label="视力" value="视力" />
            <el-option label="听力" value="听力" />
            <el-option label="肢体" value="肢体" />
            <el-option label="智力" value="智力" />
          </el-select>
        </el-form-item>
        <el-form-item label="残疾等级" prop="disability_level">
          <el-select v-model="form.disability_level" placeholder="请选择残疾等级" style="width: 100%">
            <el-option label="无" value="无" />
            <el-option label="轻度" value="轻度" />
            <el-option label="中度" value="中度" />
            <el-option label="重度" value="重度" />
          </el-select>
        </el-form-item>
        <el-form-item label="血型" prop="blood_type">
          <el-select v-model="form.blood_type" placeholder="请选择血型" style="width: 100%">
            <el-option label="A" value="A" />
            <el-option label="B" value="B" />
            <el-option label="O" value="O" />
            <el-option label="AB" value="AB" />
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
import { healthRecordApi } from '@/api'

const tableData = ref([])
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref(null)
const filters = ref({
  keyword: ''
})
const form = ref({
  elder_id: null,
  chronic_disease: '',
  disability_type: '',
  disability_level: '',
  blood_type: ''
})
const rules = {
  elder_id: [{ required: true, message: '请输入老人ID', trigger: 'blur' }]
}

const loadData = async () => {
  try {
    const res = await healthRecordApi.list({
      page: page.value,
      pageSize: pageSize.value,
      keyword: filters.value.keyword || undefined
    })
    tableData.value = res.data?.list ?? res.data ?? []
    total.value = res.data?.total ?? res.total ?? 0
  } catch (e) {
    ElMessage.error(e.message || '加载失败')
  }
}

const resetFilter = () => {
  filters.value = { keyword: '' }
  page.value = 1
  loadData()
}

const openDialog = (row) => {
  isEdit.value = !!row
  form.value = row
    ? { ...row }
    : {
        elder_id: null,
        chronic_disease: '',
        disability_type: '',
        disability_level: '',
        blood_type: ''
      }
  dialogVisible.value = true
}

const getRowId = (row) => row.record_id ?? row.id

const handleSubmit = async () => {
  await formRef.value?.validate()
  try {
    if (isEdit.value) {
      await healthRecordApi.update(getRowId(form.value), form.value)
      ElMessage.success('更新成功')
    } else {
      await healthRecordApi.add(form.value)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    loadData()
  } catch (e) {
    ElMessage.error(e.message || '操作失败')
  }
}

const handleDelete = async (row) => {
  await ElMessageBox.confirm('确定要删除该健康档案吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  })
  try {
    await healthRecordApi.del(getRowId(row))
    ElMessage.success('删除成功')
    loadData()
  } catch (e) {
    ElMessage.error(e.message || '删除失败')
  }
}

onMounted(() => loadData())
</script>

<style scoped lang="scss">
.page-container {
  :deep(.el-button--primary) {
    background-color: #2563eb !important;
    border-color: #2563eb !important;
  }
}
</style>
