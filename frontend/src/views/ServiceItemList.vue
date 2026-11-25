<template>
  <div class="page-container">
    <div class="page-header">
      <span class="page-title">服务项目管理</span>
      <el-button type="primary" @click="openDialog()">新增</el-button>
    </div>
    <div class="filter-bar">
      <el-input v-model="filters.keyword" placeholder="关键字搜索" clearable style="width: 200px" />
      <el-select v-model="filters.service_type" placeholder="服务类型" clearable style="width: 160px">
        <el-option label="家政保洁" value="家政保洁" />
        <el-option label="送餐服务" value="送餐服务" />
        <el-option label="医疗护理" value="医疗护理" />
        <el-option label="康复理疗" value="康复理疗" />
        <el-option label="心理咨询" value="心理咨询" />
        <el-option label="陪伴聊天" value="陪伴聊天" />
        <el-option label="代办跑腿" value="代办跑腿" />
        <el-option label="紧急救援" value="紧急救援" />
      </el-select>
      <el-button type="primary" @click="loadData">查询</el-button>
      <el-button @click="resetFilters">重置</el-button>
    </div>
    <div class="table-card">
      <el-table :data="tableData" stripe>
        <el-table-column prop="service_type" label="服务类型" />
        <el-table-column prop="item_name" label="项目名称" />
        <el-table-column prop="unit_price" label="单价(元)" />
        <el-table-column prop="duration_estimate" label="预估时长" />
        <el-table-column prop="is_active" label="启用" align="center">
          <template #default="{ row }">
            {{ row.is_active === 1 ? '是' : '否' }}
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
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="服务类型" prop="service_type">
          <el-select v-model="form.service_type" placeholder="请选择" style="width: 100%">
            <el-option label="家政保洁" value="家政保洁" />
            <el-option label="送餐服务" value="送餐服务" />
            <el-option label="医疗护理" value="医疗护理" />
            <el-option label="康复理疗" value="康复理疗" />
            <el-option label="心理咨询" value="心理咨询" />
            <el-option label="陪伴聊天" value="陪伴聊天" />
            <el-option label="代办跑腿" value="代办跑腿" />
            <el-option label="紧急救援" value="紧急救援" />
          </el-select>
        </el-form-item>
        <el-form-item label="项目名称" prop="item_name">
          <el-input v-model="form.item_name" placeholder="请输入项目名称" />
        </el-form-item>
        <el-form-item label="单价(元)" prop="unit_price">
          <el-input-number v-model="form.unit_price" :min="0" :precision="2" style="width: 100%" />
        </el-form-item>
        <el-form-item label="预估时长" prop="duration_estimate">
          <el-input v-model="form.duration_estimate" placeholder="如：1小时" />
        </el-form-item>
        <el-form-item label="启用" prop="is_active">
          <el-switch v-model="form.is_active" :active-value="1" :inactive-value="0" />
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
import { serviceItemApi } from '@/api'

const tableData = ref([])
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref(null)
const filters = ref({
  keyword: '',
  service_type: ''
})
const form = ref({
  service_type: '',
  item_name: '',
  unit_price: 0,
  duration_estimate: '',
  is_active: 1
})
const rules = {
  service_type: [{ required: true, message: '请选择服务类型', trigger: 'change' }],
  item_name: [{ required: true, message: '请输入项目名称', trigger: 'blur' }]
}

const loadData = async () => {
  try {
    const res = await serviceItemApi.list({
      page: page.value,
      pageSize: pageSize.value,
      keyword: filters.value.keyword || undefined,
      service_type: filters.value.service_type || undefined
    })
    tableData.value = res.data?.list ?? res.data ?? []
    total.value = res.data?.total ?? res.total ?? 0
  } catch (e) {
    ElMessage.error(e.message || '加载失败')
  }
}

const resetFilters = () => {
  filters.value = { keyword: '', service_type: '' }
  page.value = 1
  loadData()
}

const openDialog = (row) => {
  isEdit.value = !!row
  form.value = row
    ? { ...row }
    : {
        service_type: '',
        item_name: '',
        unit_price: 0,
        duration_estimate: '',
        is_active: 1
      }
  dialogVisible.value = true
}

const handleSubmit = async () => {
  await formRef.value?.validate()
  try {
    if (isEdit.value) {
      await serviceItemApi.update(form.value.id, form.value)
      ElMessage.success('更新成功')
    } else {
      await serviceItemApi.add(form.value)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    loadData()
  } catch (e) {
    ElMessage.error(e.message || '操作失败')
  }
}

const handleDelete = async (row) => {
  await ElMessageBox.confirm('确定要删除该服务项目吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  })
  try {
    await serviceItemApi.del(row.id)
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
