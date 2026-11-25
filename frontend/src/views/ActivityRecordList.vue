<template>
  <div class="page-container">
    <div class="page-header">
      <span class="page-title">活动参与记录管理</span>
      <el-button type="primary" @click="openDialog()">新增</el-button>
    </div>
    <div class="filter-bar">
      <el-input-number v-model="filters.activity_id" placeholder="活动ID" controls-position="right" style="width: 140px" />
      <el-button type="primary" @click="loadData">查询</el-button>
      <el-button @click="resetFilter">重置</el-button>
    </div>
    <div class="table-card">
      <el-table :data="tableData" stripe>
        <el-table-column prop="record_id" label="记录ID" />
        <el-table-column prop="activity_name" label="活动名称" />
        <el-table-column prop="elder_name" label="老人姓名" />
        <el-table-column prop="community_name" label="所属社区" />
        <el-table-column prop="sign_in_time" label="签到时间" />
        <el-table-column prop="duration" label="时长">
          <template #default="{ row }">
            {{ row.duration != null ? row.duration + '分钟' : '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="rating" label="评分">
          <template #default="{ row }">
            <el-rate v-if="row.rating != null" :model-value="Number(row.rating)" disabled show-score />
            <span v-else>-</span>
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
    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑' : '新增'" width="600px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="活动ID" prop="activity_id">
          <el-input-number v-model="form.activity_id" :min="1" placeholder="请输入活动ID" style="width: 100%" />
        </el-form-item>
        <el-form-item label="老人ID" prop="elder_id">
          <el-input-number v-model="form.elder_id" :min="1" placeholder="请输入老人ID" style="width: 100%" />
        </el-form-item>
        <el-form-item label="社区" prop="community_id">
          <el-select v-model="form.community_id" placeholder="请选择社区" style="width: 100%">
            <el-option v-for="c in communityOptions" :key="c.id" :label="c.community_name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="签到时间" prop="sign_in_time">
          <el-date-picker v-model="form.sign_in_time" type="datetime" placeholder="选择签到时间" value-format="YYYY-MM-DD HH:mm:ss" style="width: 100%" />
        </el-form-item>
        <el-form-item label="时长(分钟)" prop="duration">
          <el-input-number v-model="form.duration" :min="0" placeholder="请输入时长" style="width: 100%" />
        </el-form-item>
        <el-form-item label="评分" prop="rating">
          <el-rate v-model="form.rating" :max="5" show-score />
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
import { activityRecordApi, communityApi } from '@/api'

const tableData = ref([])
const communityOptions = ref([])
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref(null)
const filters = ref({
  activity_id: undefined
})
const form = ref({
  activity_id: null,
  elder_id: null,
  community_id: '',
  sign_in_time: '',
  duration: null,
  rating: null
})
const rules = {
  activity_id: [{ required: true, message: '请输入活动ID', trigger: 'blur' }],
  elder_id: [{ required: true, message: '请输入老人ID', trigger: 'blur' }],
  community_id: [{ required: true, message: '请选择社区', trigger: 'change' }]
}

const loadData = async () => {
  try {
    const res = await activityRecordApi.list({
      page: page.value,
      pageSize: pageSize.value,
      activity_id: filters.value.activity_id || undefined
    })
    tableData.value = res.data?.list ?? res.data ?? []
    total.value = res.data?.total ?? res.total ?? 0
  } catch (e) {
    ElMessage.error(e.message || '加载失败')
  }
}

const resetFilter = () => {
  filters.value = { activity_id: undefined }
  page.value = 1
  loadData()
}

const getRowId = (row) => row.record_id ?? row.id

const openDialog = (row) => {
  isEdit.value = !!row
  form.value = row
    ? { ...row }
    : {
        activity_id: null,
        elder_id: null,
        community_id: '',
        sign_in_time: '',
        duration: null,
        rating: null
      }
  dialogVisible.value = true
}

const handleSubmit = async () => {
  await formRef.value?.validate()
  try {
    if (isEdit.value) {
      await activityRecordApi.update(getRowId(form.value), form.value)
      ElMessage.success('更新成功')
    } else {
      await activityRecordApi.add(form.value)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    loadData()
  } catch (e) {
    ElMessage.error(e.message || '操作失败')
  }
}

const handleDelete = async (row) => {
  await ElMessageBox.confirm('确定要删除该记录吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  })
  try {
    await activityRecordApi.del(getRowId(row))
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
