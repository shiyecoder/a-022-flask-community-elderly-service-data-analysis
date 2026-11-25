<template>
  <div class="page-container">
    <div class="page-header">
      <span class="page-title">健康监测管理</span>
      <el-button type="primary" @click="openDialog()">新增</el-button>
    </div>
    <div class="filter-bar">
      <el-input-number v-model="filters.elder_id" placeholder="老人ID" controls-position="right" style="width: 140px" />
      <el-select v-model="filters.is_abnormal" placeholder="是否异常" clearable style="width: 120px">
        <el-option label="全部" value="" />
        <el-option label="正常" :value="0" />
        <el-option label="异常" :value="1" />
      </el-select>
      <el-button type="primary" @click="loadData">查询</el-button>
      <el-button @click="resetFilter">重置</el-button>
    </div>
    <div class="table-card">
      <el-table :data="tableData" stripe>
        <el-table-column prop="monitor_id" label="监测ID" />
        <el-table-column prop="elder_name" label="老人姓名" />
        <el-table-column prop="heart_rate" label="心率" />
        <el-table-column prop="systolic_bp" label="收缩压" />
        <el-table-column prop="diastolic_bp" label="舒张压" />
        <el-table-column prop="blood_sugar" label="血糖" />
        <el-table-column prop="body_temperature" label="体温" />
        <el-table-column prop="spo2" label="血氧" />
        <el-table-column prop="is_abnormal" label="是否异常">
          <template #default="{ row }">
            <el-tag :type="row.is_abnormal === 0 || row.is_abnormal === false ? 'success' : 'danger'">
              {{ row.is_abnormal === 0 || row.is_abnormal === false ? '正常' : '异常' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="monitor_time" label="监测时间" />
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
        <el-form-item label="心率" prop="heart_rate">
          <el-input-number v-model="form.heart_rate" :min="0" placeholder="心率(次/分)" style="width: 100%" />
        </el-form-item>
        <el-form-item label="收缩压" prop="systolic_bp">
          <el-input-number v-model="form.systolic_bp" :min="0" placeholder="收缩压(mmHg)" style="width: 100%" />
        </el-form-item>
        <el-form-item label="舒张压" prop="diastolic_bp">
          <el-input-number v-model="form.diastolic_bp" :min="0" placeholder="舒张压(mmHg)" style="width: 100%" />
        </el-form-item>
        <el-form-item label="血糖" prop="blood_sugar">
          <el-input-number v-model="form.blood_sugar" :min="0" :precision="2" placeholder="血糖(mmol/L)" style="width: 100%" />
        </el-form-item>
        <el-form-item label="体温" prop="body_temperature">
          <el-input-number v-model="form.body_temperature" :min="30" :max="45" :precision="1" placeholder="体温(℃)" style="width: 100%" />
        </el-form-item>
        <el-form-item label="血氧" prop="spo2">
          <el-input-number v-model="form.spo2" :min="0" :max="100" placeholder="血氧饱和度(%)" style="width: 100%" />
        </el-form-item>
        <el-form-item label="是否异常" prop="is_abnormal">
          <el-switch v-model="form.is_abnormal" :active-value="1" :inactive-value="0" active-text="异常" inactive-text="正常" />
        </el-form-item>
        <el-form-item label="监测时间" prop="monitor_time">
          <el-date-picker v-model="form.monitor_time" type="datetime" placeholder="选择监测时间" value-format="YYYY-MM-DD HH:mm:ss" style="width: 100%" />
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
import { healthMonitorApi } from '@/api'

const tableData = ref([])
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref(null)
const filters = ref({
  elder_id: null,
  is_abnormal: ''
})
const form = ref({
  elder_id: null,
  heart_rate: null,
  systolic_bp: null,
  diastolic_bp: null,
  blood_sugar: null,
  body_temperature: null,
  spo2: null,
  is_abnormal: 0,
  monitor_time: ''
})
const rules = {
  elder_id: [{ required: true, message: '请输入老人ID', trigger: 'blur' }]
}

const loadData = async () => {
  try {
    const res = await healthMonitorApi.list({
      page: page.value,
      pageSize: pageSize.value,
      elder_id: filters.value.elder_id ?? undefined,
      is_abnormal: filters.value.is_abnormal !== '' ? filters.value.is_abnormal : undefined
    })
    tableData.value = res.data?.list ?? res.data ?? []
    total.value = res.data?.total ?? res.total ?? 0
  } catch (e) {
    ElMessage.error(e.message || '加载失败')
  }
}

const resetFilter = () => {
  filters.value = { elder_id: null, is_abnormal: '' }
  page.value = 1
  loadData()
}

const openDialog = (row) => {
  isEdit.value = !!row
  form.value = row
    ? {
        ...row,
        is_abnormal: row.is_abnormal === 1 || row.is_abnormal === true ? 1 : 0
      }
    : {
        elder_id: null,
        heart_rate: null,
        systolic_bp: null,
        diastolic_bp: null,
        blood_sugar: null,
        body_temperature: null,
        spo2: null,
        is_abnormal: 0,
        monitor_time: ''
      }
  dialogVisible.value = true
}

const getRowId = (row) => row.monitor_id ?? row.id

const handleSubmit = async () => {
  await formRef.value?.validate()
  try {
    if (isEdit.value) {
      await healthMonitorApi.update(getRowId(form.value), form.value)
      ElMessage.success('更新成功')
    } else {
      await healthMonitorApi.add(form.value)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    loadData()
  } catch (e) {
    ElMessage.error(e.message || '操作失败')
  }
}

const handleDelete = async (row) => {
  await ElMessageBox.confirm('确定要删除该监测记录吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  })
  try {
    await healthMonitorApi.del(getRowId(row))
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
