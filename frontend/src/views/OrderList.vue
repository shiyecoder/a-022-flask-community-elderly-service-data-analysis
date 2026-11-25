<template>
  <div class="page-container">
    <div class="page-header">
      <span class="page-title">服务订单管理</span>
      <el-button type="primary" @click="openDialog()">新增</el-button>
    </div>
    <div class="filter-bar">
      <el-input v-model="filters.keyword" placeholder="关键字搜索" clearable style="width: 200px" />
      <el-select v-model="filters.community_id" placeholder="所属社区" clearable style="width: 160px">
        <el-option v-for="c in communityOptions" :key="c.id" :label="c.community_name" :value="c.id" />
      </el-select>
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
      <el-select v-model="filters.order_status" placeholder="订单状态" clearable style="width: 120px">
        <el-option label="待接单" value="待接单" />
        <el-option label="进行中" value="进行中" />
        <el-option label="已完成" value="已完成" />
        <el-option label="已取消" value="已取消" />
        <el-option label="已评价" value="已评价" />
      </el-select>
      <el-button type="primary" @click="loadData">查询</el-button>
      <el-button @click="resetFilter">重置</el-button>
    </div>
    <div class="table-card">
      <el-table :data="tableData" stripe>
        <el-table-column prop="order_id" label="订单ID" />
        <el-table-column prop="elder_name" label="老人姓名" />
        <el-table-column prop="community_name" label="所属社区" />
        <el-table-column prop="service_type" label="服务类型" />
        <el-table-column prop="staff_name" label="服务人员" />
        <el-table-column prop="order_status" label="订单状态" />
        <el-table-column prop="cost" label="费用" />
        <el-table-column prop="create_time" label="创建时间" />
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
        <el-form-item label="服务项目ID" prop="item_id">
          <el-input-number v-model="form.item_id" :min="0" placeholder="请输入服务项目ID" style="width: 100%" />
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
        <el-form-item label="服务人员ID" prop="staff_id">
          <el-input-number v-model="form.staff_id" :min="0" placeholder="请输入服务人员ID" style="width: 100%" />
        </el-form-item>
        <el-form-item label="订单状态" prop="order_status">
          <el-select v-model="form.order_status" placeholder="请选择订单状态" style="width: 100%">
            <el-option label="待接单" value="待接单" />
            <el-option label="进行中" value="进行中" />
            <el-option label="已完成" value="已完成" />
            <el-option label="已取消" value="已取消" />
            <el-option label="已评价" value="已评价" />
          </el-select>
        </el-form-item>
        <el-form-item label="费用" prop="cost">
          <el-input-number v-model="form.cost" :min="0" :precision="2" placeholder="请输入费用" style="width: 100%" />
        </el-form-item>
        <el-form-item label="创建时间" prop="create_time">
          <el-date-picker v-model="form.create_time" type="datetime" placeholder="选择日期时间" value-format="YYYY-MM-DD HH:mm:ss" style="width: 100%" />
        </el-form-item>
        <el-form-item label="开始时间" prop="start_time">
          <el-date-picker v-model="form.start_time" type="datetime" placeholder="选择开始时间" value-format="YYYY-MM-DD HH:mm:ss" style="width: 100%" />
        </el-form-item>
        <el-form-item label="结束时间" prop="end_time">
          <el-date-picker v-model="form.end_time" type="datetime" placeholder="选择结束时间" value-format="YYYY-MM-DD HH:mm:ss" style="width: 100%" />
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
import { orderApi, communityApi } from '@/api'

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
  service_type: '',
  order_status: ''
})
const form = ref({
  elder_id: null,
  community_id: '',
  item_id: null,
  service_type: '',
  staff_id: null,
  order_status: '',
  cost: null,
  create_time: '',
  start_time: '',
  end_time: ''
})
const rules = {
  elder_id: [{ required: true, message: '请输入老人ID', trigger: 'blur' }],
  community_id: [{ required: true, message: '请选择社区', trigger: 'change' }],
  service_type: [{ required: true, message: '请选择服务类型', trigger: 'change' }],
  order_status: [{ required: true, message: '请选择订单状态', trigger: 'change' }]
}

const loadData = async () => {
  try {
    const res = await orderApi.list({
      page: page.value,
      pageSize: pageSize.value,
      keyword: filters.value.keyword || undefined,
      community_id: filters.value.community_id || undefined,
      service_type: filters.value.service_type || undefined,
      order_status: filters.value.order_status || undefined
    })
    tableData.value = res.data?.list ?? res.data ?? []
    total.value = res.data?.total ?? res.total ?? 0
  } catch (e) {
    ElMessage.error(e.message || '加载失败')
  }
}

const resetFilter = () => {
  filters.value = { keyword: '', community_id: '', service_type: '', order_status: '' }
  page.value = 1
  loadData()
}

const openDialog = (row) => {
  isEdit.value = !!row
  form.value = row
    ? { ...row }
    : {
        elder_id: null,
        community_id: '',
        item_id: null,
        service_type: '',
        staff_id: null,
        order_status: '',
        cost: null,
        create_time: '',
        start_time: '',
        end_time: ''
      }
  dialogVisible.value = true
}

const getRowId = (row) => row.order_id ?? row.id

const handleSubmit = async () => {
  await formRef.value?.validate()
  try {
    if (isEdit.value) {
      await orderApi.update(getRowId(form.value), form.value)
      ElMessage.success('更新成功')
    } else {
      await orderApi.add(form.value)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    loadData()
  } catch (e) {
    ElMessage.error(e.message || '操作失败')
  }
}

const handleDelete = async (row) => {
  await ElMessageBox.confirm('确定要删除该订单吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  })
  try {
    await orderApi.del(getRowId(row))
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
