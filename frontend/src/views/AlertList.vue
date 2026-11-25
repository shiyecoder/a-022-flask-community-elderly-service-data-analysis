<template>
  <div class="page-container">
    <div class="page-header">
      <span class="page-title">告警记录管理</span>
      <el-button type="primary" @click="openDialog()">新增</el-button>
    </div>
    <div class="filter-bar">
      <el-select v-model="filters.alert_level" placeholder="告警级别" clearable style="width: 120px">
        <el-option label="一般" value="一般" />
        <el-option label="严重" value="严重" />
        <el-option label="紧急" value="紧急" />
      </el-select>
      <el-select v-model="filters.handle_status" placeholder="处理状态" clearable style="width: 120px">
        <el-option label="待处理" value="待处理" />
        <el-option label="处理中" value="处理中" />
        <el-option label="已处理" value="已处理" />
        <el-option label="已忽略" value="已忽略" />
      </el-select>
      <el-select v-model="filters.alert_type" placeholder="告警类型" clearable style="width: 140px">
        <el-option label="心率异常" value="心率异常" />
        <el-option label="血压异常" value="血压异常" />
        <el-option label="血糖异常" value="血糖异常" />
        <el-option label="体温异常" value="体温异常" />
        <el-option label="血氧异常" value="血氧异常" />
        <el-option label="跌倒检测" value="跌倒检测" />
        <el-option label="SOS求助" value="SOS求助" />
      </el-select>
      <el-button type="primary" @click="loadData">查询</el-button>
      <el-button @click="resetFilter">重置</el-button>
    </div>
    <div class="table-card">
      <el-table :data="tableData" stripe>
        <el-table-column prop="alert_id" label="告警ID" />
        <el-table-column prop="elder_name" label="老人姓名" />
        <el-table-column prop="community_name" label="所属社区" />
        <el-table-column prop="alert_type" label="告警类型" />
        <el-table-column prop="alert_level" label="告警级别">
          <template #default="{ row }">
            <el-tag v-if="row.alert_level === '一般'" type="success">一般</el-tag>
            <el-tag v-else-if="row.alert_level === '严重'" type="warning">严重</el-tag>
            <el-tag v-else-if="row.alert_level === '紧急'" type="danger">紧急</el-tag>
            <el-tag v-else>{{ row.alert_level }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="handle_status" label="处理状态">
          <template #default="{ row }">
            <el-tag v-if="row.handle_status === '待处理'" type="danger">待处理</el-tag>
            <el-tag v-else-if="row.handle_status === '处理中'" type="warning">处理中</el-tag>
            <el-tag v-else-if="row.handle_status === '已处理'" type="success">已处理</el-tag>
            <el-tag v-else-if="row.handle_status === '已忽略'" type="info">已忽略</el-tag>
            <el-tag v-else>{{ row.handle_status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="alert_time" label="告警时间" />
        <el-table-column prop="handle_time" label="处理时间" />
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
        <el-form-item label="社区" prop="community_id">
          <el-select v-model="form.community_id" placeholder="请选择社区" style="width: 100%">
            <el-option v-for="c in communityOptions" :key="c.id" :label="c.community_name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="告警类型" prop="alert_type">
          <el-select v-model="form.alert_type" placeholder="请选择告警类型" style="width: 100%">
            <el-option label="心率异常" value="心率异常" />
            <el-option label="血压异常" value="血压异常" />
            <el-option label="血糖异常" value="血糖异常" />
            <el-option label="体温异常" value="体温异常" />
            <el-option label="血氧异常" value="血氧异常" />
            <el-option label="跌倒检测" value="跌倒检测" />
            <el-option label="SOS求助" value="SOS求助" />
          </el-select>
        </el-form-item>
        <el-form-item label="告警级别" prop="alert_level">
          <el-select v-model="form.alert_level" placeholder="请选择告警级别" style="width: 100%">
            <el-option label="一般" value="一般" />
            <el-option label="严重" value="严重" />
            <el-option label="紧急" value="紧急" />
          </el-select>
        </el-form-item>
        <el-form-item label="处理状态" prop="handle_status">
          <el-select v-model="form.handle_status" placeholder="请选择处理状态" style="width: 100%">
            <el-option label="待处理" value="待处理" />
            <el-option label="处理中" value="处理中" />
            <el-option label="已处理" value="已处理" />
            <el-option label="已忽略" value="已忽略" />
          </el-select>
        </el-form-item>
        <el-form-item label="告警时间" prop="alert_time">
          <el-date-picker v-model="form.alert_time" type="datetime" placeholder="选择告警时间" value-format="YYYY-MM-DD HH:mm:ss" style="width: 100%" />
        </el-form-item>
        <el-form-item label="处理时间" prop="handle_time">
          <el-date-picker v-model="form.handle_time" type="datetime" placeholder="选择处理时间" value-format="YYYY-MM-DD HH:mm:ss" style="width: 100%" />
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
import { alertApi, communityApi } from '@/api'

const tableData = ref([])
const communityOptions = ref([])
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref(null)
const filters = ref({
  alert_level: '',
  handle_status: '',
  alert_type: ''
})
const form = ref({
  elder_id: null,
  community_id: '',
  alert_type: '',
  alert_level: '',
  handle_status: '',
  alert_time: '',
  handle_time: ''
})
const rules = {
  elder_id: [{ required: true, message: '请输入老人ID', trigger: 'blur' }],
  community_id: [{ required: true, message: '请选择社区', trigger: 'change' }],
  alert_type: [{ required: true, message: '请选择告警类型', trigger: 'change' }],
  alert_level: [{ required: true, message: '请选择告警级别', trigger: 'change' }],
  handle_status: [{ required: true, message: '请选择处理状态', trigger: 'change' }]
}

const loadData = async () => {
  try {
    const res = await alertApi.list({
      page: page.value,
      pageSize: pageSize.value,
      alert_level: filters.value.alert_level || undefined,
      handle_status: filters.value.handle_status || undefined,
      alert_type: filters.value.alert_type || undefined
    })
    tableData.value = res.data?.list ?? res.data ?? []
    total.value = res.data?.total ?? res.total ?? 0
  } catch (e) {
    ElMessage.error(e.message || '加载失败')
  }
}

const resetFilter = () => {
  filters.value = { alert_level: '', handle_status: '', alert_type: '' }
  page.value = 1
  loadData()
}

const getRowId = (row) => row.alert_id ?? row.id

const openDialog = (row) => {
  isEdit.value = !!row
  form.value = row
    ? { ...row }
    : {
        elder_id: null,
        community_id: '',
        alert_type: '',
        alert_level: '',
        handle_status: '',
        alert_time: '',
        handle_time: ''
      }
  dialogVisible.value = true
}

const handleSubmit = async () => {
  await formRef.value?.validate()
  try {
    if (isEdit.value) {
      await alertApi.update(getRowId(form.value), form.value)
      ElMessage.success('更新成功')
    } else {
      await alertApi.add(form.value)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    loadData()
  } catch (e) {
    ElMessage.error(e.message || '操作失败')
  }
}

const handleDelete = async (row) => {
  await ElMessageBox.confirm('确定要删除该告警记录吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  })
  try {
    await alertApi.del(getRowId(row))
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
