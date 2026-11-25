<template>
  <div class="page-container">
    <div class="page-header">
      <span class="page-title">服务评价管理</span>
      <el-button type="primary" @click="openDialog()">新增</el-button>
    </div>
    <div class="filter-bar">
      <el-select v-model="filters.service_type" placeholder="服务类型" clearable style="width: 140px">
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
      <el-button @click="resetFilter">重置</el-button>
    </div>
    <div class="table-card">
      <el-table :data="tableData" stripe>
        <el-table-column prop="eval_id" label="评价ID" />
        <el-table-column prop="elder_name" label="老人姓名" />
        <el-table-column prop="staff_name" label="服务人员" />
        <el-table-column prop="service_type" label="服务类型" />
        <el-table-column prop="score" label="综合评分" />
        <el-table-column prop="attitude_score" label="态度评分" />
        <el-table-column prop="quality_score" label="质量评分" />
        <el-table-column prop="timeliness_score" label="及时性评分" />
        <el-table-column prop="eval_time" label="评价时间" />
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
        <el-form-item label="订单ID" prop="order_id">
          <el-input-number v-model="form.order_id" :min="1" placeholder="请输入订单ID" style="width: 100%" />
        </el-form-item>
        <el-form-item label="老人ID" prop="elder_id">
          <el-input-number v-model="form.elder_id" :min="1" placeholder="请输入老人ID" style="width: 100%" />
        </el-form-item>
        <el-form-item label="服务人员ID" prop="staff_id">
          <el-input-number v-model="form.staff_id" :min="0" placeholder="请输入服务人员ID" style="width: 100%" />
        </el-form-item>
        <el-form-item label="服务类型" prop="service_type">
          <el-select v-model="form.service_type" placeholder="请选择服务类型" style="width: 100%">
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
        <el-form-item label="综合评分" prop="score">
          <el-rate v-model="form.score" :max="5" show-score />
        </el-form-item>
        <el-form-item label="态度评分" prop="attitude_score">
          <el-rate v-model="form.attitude_score" :max="5" show-score />
        </el-form-item>
        <el-form-item label="质量评分" prop="quality_score">
          <el-rate v-model="form.quality_score" :max="5" show-score />
        </el-form-item>
        <el-form-item label="及时性评分" prop="timeliness_score">
          <el-rate v-model="form.timeliness_score" :max="5" show-score />
        </el-form-item>
        <el-form-item label="评价时间" prop="eval_time">
          <el-date-picker v-model="form.eval_time" type="datetime" placeholder="选择评价时间" value-format="YYYY-MM-DD HH:mm:ss" style="width: 100%" />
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
import { evaluationApi } from '@/api'

const tableData = ref([])
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref(null)
const filters = ref({
  service_type: ''
})
const form = ref({
  order_id: null,
  elder_id: null,
  staff_id: null,
  service_type: '',
  score: 0,
  attitude_score: 0,
  quality_score: 0,
  timeliness_score: 0,
  eval_time: ''
})
const rules = {
  order_id: [{ required: true, message: '请输入订单ID', trigger: 'blur' }],
  elder_id: [{ required: true, message: '请输入老人ID', trigger: 'blur' }],
  staff_id: [{ required: true, message: '请输入服务人员ID', trigger: 'blur' }],
  service_type: [{ required: true, message: '请选择服务类型', trigger: 'change' }]
}

const loadData = async () => {
  try {
    const res = await evaluationApi.list({
      page: page.value,
      pageSize: pageSize.value,
      service_type: filters.value.service_type || undefined
    })
    tableData.value = res.data?.list ?? res.data ?? []
    total.value = res.data?.total ?? res.total ?? 0
  } catch (e) {
    ElMessage.error(e.message || '加载失败')
  }
}

const resetFilter = () => {
  filters.value = { service_type: '' }
  page.value = 1
  loadData()
}

const openDialog = (row) => {
  isEdit.value = !!row
  form.value = row
    ? {
        ...row,
        score: row.score ?? 0,
        attitude_score: row.attitude_score ?? 0,
        quality_score: row.quality_score ?? 0,
        timeliness_score: row.timeliness_score ?? 0
      }
    : {
        order_id: null,
        elder_id: null,
        staff_id: null,
        service_type: '',
        score: 0,
        attitude_score: 0,
        quality_score: 0,
        timeliness_score: 0,
        eval_time: ''
      }
  dialogVisible.value = true
}

const getRowId = (row) => row.eval_id ?? row.id

const handleSubmit = async () => {
  await formRef.value?.validate()
  try {
    if (isEdit.value) {
      await evaluationApi.update(getRowId(form.value), form.value)
      ElMessage.success('更新成功')
    } else {
      await evaluationApi.add(form.value)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    loadData()
  } catch (e) {
    ElMessage.error(e.message || '操作失败')
  }
}

const handleDelete = async (row) => {
  await ElMessageBox.confirm('确定要删除该评价吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  })
  try {
    await evaluationApi.del(getRowId(row))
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
