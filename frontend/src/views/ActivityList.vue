<template>
  <div class="page-container">
    <div class="page-header">
      <span class="page-title">活动管理</span>
      <el-button type="primary" @click="openDialog()">新增</el-button>
    </div>
    <div class="filter-bar">
      <el-input v-model="filters.keyword" placeholder="活动名称搜索" clearable style="width: 200px" />
      <el-select v-model="filters.activity_type" placeholder="活动类型" clearable style="width: 140px">
        <el-option label="棋牌娱乐" value="棋牌娱乐" />
        <el-option label="书法绘画" value="书法绘画" />
        <el-option label="健康讲座" value="健康讲座" />
        <el-option label="广场舞" value="广场舞" />
        <el-option label="手工制作" value="手工制作" />
        <el-option label="唱歌合唱" value="唱歌合唱" />
        <el-option label="太极拳" value="太极拳" />
        <el-option label="园艺种植" value="园艺种植" />
      </el-select>
      <el-button type="primary" @click="loadData">查询</el-button>
      <el-button @click="resetFilter">重置</el-button>
    </div>
    <div class="table-card">
      <el-table :data="tableData" stripe>
        <el-table-column prop="activity_id" label="活动ID" />
        <el-table-column prop="community_name" label="所属社区" />
        <el-table-column prop="activity_type" label="活动类型" />
        <el-table-column prop="activity_name" label="活动名称" />
        <el-table-column prop="max_participants" label="最大人数" />
        <el-table-column prop="activity_date" label="活动日期" />
        <el-table-column prop="start_time" label="开始时间" />
        <el-table-column prop="end_time" label="结束时间" />
        <el-table-column prop="status" label="状态">
          <template #default="{ row }">
            <el-tag v-if="row.status === '未开始'" type="info">未开始</el-tag>
            <el-tag v-else-if="row.status === '进行中'" type="success">进行中</el-tag>
            <el-tag v-else-if="row.status === '已结束'">已结束</el-tag>
            <el-tag v-else-if="row.status === '已取消'" type="danger">已取消</el-tag>
            <el-tag v-else>{{ row.status }}</el-tag>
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
        <el-form-item label="所属社区" prop="community_id">
          <el-select v-model="form.community_id" placeholder="请选择社区" style="width: 100%">
            <el-option v-for="c in communityOptions" :key="c.id" :label="c.community_name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="活动类型" prop="activity_type">
          <el-select v-model="form.activity_type" placeholder="请选择活动类型" style="width: 100%">
            <el-option label="棋牌娱乐" value="棋牌娱乐" />
            <el-option label="书法绘画" value="书法绘画" />
            <el-option label="健康讲座" value="健康讲座" />
            <el-option label="广场舞" value="广场舞" />
            <el-option label="手工制作" value="手工制作" />
            <el-option label="唱歌合唱" value="唱歌合唱" />
            <el-option label="太极拳" value="太极拳" />
            <el-option label="园艺种植" value="园艺种植" />
          </el-select>
        </el-form-item>
        <el-form-item label="活动名称" prop="activity_name">
          <el-input v-model="form.activity_name" placeholder="请输入活动名称" />
        </el-form-item>
        <el-form-item label="最大人数" prop="max_participants">
          <el-input-number v-model="form.max_participants" :min="1" placeholder="请输入最大人数" style="width: 100%" />
        </el-form-item>
        <el-form-item label="活动日期" prop="activity_date">
          <el-date-picker v-model="form.activity_date" type="date" placeholder="选择日期" value-format="YYYY-MM-DD" style="width: 100%" />
        </el-form-item>
        <el-form-item label="开始时间" prop="start_time">
          <el-time-picker v-model="form.start_time" placeholder="选择开始时间" value-format="HH:mm:ss" style="width: 100%" />
        </el-form-item>
        <el-form-item label="结束时间" prop="end_time">
          <el-time-picker v-model="form.end_time" placeholder="选择结束时间" value-format="HH:mm:ss" style="width: 100%" />
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-select v-model="form.status" placeholder="请选择状态" style="width: 100%">
            <el-option label="未开始" value="未开始" />
            <el-option label="进行中" value="进行中" />
            <el-option label="已结束" value="已结束" />
            <el-option label="已取消" value="已取消" />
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
import { activityApi, communityApi } from '@/api'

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
  activity_type: ''
})
const form = ref({
  community_id: '',
  activity_type: '',
  activity_name: '',
  max_participants: null,
  activity_date: '',
  start_time: '',
  end_time: '',
  status: ''
})
const rules = {
  community_id: [{ required: true, message: '请选择所属社区', trigger: 'change' }],
  activity_type: [{ required: true, message: '请选择活动类型', trigger: 'change' }],
  activity_name: [{ required: true, message: '请输入活动名称', trigger: 'blur' }],
  max_participants: [{ required: true, message: '请输入最大人数', trigger: 'blur' }],
  activity_date: [{ required: true, message: '请选择活动日期', trigger: 'change' }],
  status: [{ required: true, message: '请选择状态', trigger: 'change' }]
}

const loadData = async () => {
  try {
    const res = await activityApi.list({
      page: page.value,
      pageSize: pageSize.value,
      keyword: filters.value.keyword || undefined,
      activity_type: filters.value.activity_type || undefined
    })
    tableData.value = res.data?.list ?? res.data ?? []
    total.value = res.data?.total ?? res.total ?? 0
  } catch (e) {
    ElMessage.error(e.message || '加载失败')
  }
}

const resetFilter = () => {
  filters.value = { keyword: '', activity_type: '' }
  page.value = 1
  loadData()
}

const getRowId = (row) => row.activity_id ?? row.id

const openDialog = (row) => {
  isEdit.value = !!row
  form.value = row
    ? { ...row }
    : {
        community_id: '',
        activity_type: '',
        activity_name: '',
        max_participants: null,
        activity_date: '',
        start_time: '',
        end_time: '',
        status: ''
      }
  dialogVisible.value = true
}

const handleSubmit = async () => {
  await formRef.value?.validate()
  try {
    if (isEdit.value) {
      await activityApi.update(getRowId(form.value), form.value)
      ElMessage.success('更新成功')
    } else {
      await activityApi.add(form.value)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    loadData()
  } catch (e) {
    ElMessage.error(e.message || '操作失败')
  }
}

const handleDelete = async (row) => {
  await ElMessageBox.confirm('确定要删除该活动吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  })
  try {
    await activityApi.del(getRowId(row))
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
