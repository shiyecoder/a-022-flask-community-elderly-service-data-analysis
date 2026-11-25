<template>
  <div class="page-container">
    <div class="page-header">
      <span class="page-title">费用记录管理</span>
      <el-button type="primary" @click="openDialog()">新增</el-button>
    </div>
    <div class="filter-bar">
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
      <el-select v-model="filters.pay_status" placeholder="支付状态" clearable style="width: 120px">
        <el-option label="已支付" value="已支付" />
        <el-option label="待支付" value="待支付" />
        <el-option label="已退款" value="已退款" />
      </el-select>
      <el-button type="primary" @click="loadData">查询</el-button>
      <el-button @click="resetFilter">重置</el-button>
    </div>
    <div class="table-card">
      <el-table :data="tableData" stripe>
        <el-table-column prop="cost_id" label="费用ID" />
        <el-table-column prop="elder_name" label="老人姓名" />
        <el-table-column prop="community_name" label="所属社区" />
        <el-table-column prop="service_type" label="服务类型" />
        <el-table-column prop="total_cost" label="总费用" />
        <el-table-column prop="subsidy_amount" label="补贴金额" />
        <el-table-column prop="insurance_amount" label="保险金额" />
        <el-table-column prop="self_pay_amount" label="自付金额" />
        <el-table-column prop="pay_method" label="支付方式" />
        <el-table-column prop="pay_status" label="支付状态">
          <template #default="{ row }">
            <el-tag v-if="row.pay_status === '已支付'" type="success">已支付</el-tag>
            <el-tag v-else-if="row.pay_status === '待支付'" type="warning">待支付</el-tag>
            <el-tag v-else-if="row.pay_status === '已退款'" type="info">已退款</el-tag>
            <el-tag v-else>{{ row.pay_status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="pay_time" label="支付时间" />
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
      <el-form ref="formRef" :model="form" :rules="rules" label-width="110px">
        <el-form-item label="订单ID" prop="order_id">
          <el-input-number v-model="form.order_id" :min="1" placeholder="请输入订单ID" style="width: 100%" />
        </el-form-item>
        <el-form-item label="老人ID" prop="elder_id">
          <el-input-number v-model="form.elder_id" :min="1" placeholder="请输入老人ID" style="width: 100%" />
        </el-form-item>
        <el-form-item label="社区" prop="community_id">
          <el-select v-model="form.community_id" placeholder="请选择社区" style="width: 100%">
            <el-option v-for="c in communityOptions" :key="c.id" :label="c.community_name" :value="c.id" />
          </el-select>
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
        <el-form-item label="总费用" prop="total_cost">
          <el-input-number v-model="form.total_cost" :min="0" :precision="2" placeholder="请输入总费用" style="width: 100%" />
        </el-form-item>
        <el-form-item label="补贴金额" prop="subsidy_amount">
          <el-input-number v-model="form.subsidy_amount" :min="0" :precision="2" placeholder="请输入补贴金额" style="width: 100%" />
        </el-form-item>
        <el-form-item label="保险金额" prop="insurance_amount">
          <el-input-number v-model="form.insurance_amount" :min="0" :precision="2" placeholder="请输入保险金额" style="width: 100%" />
        </el-form-item>
        <el-form-item label="自付金额" prop="self_pay_amount">
          <el-input-number v-model="form.self_pay_amount" :min="0" :precision="2" placeholder="请输入自付金额" style="width: 100%" />
        </el-form-item>
        <el-form-item label="支付方式" prop="pay_method">
          <el-select v-model="form.pay_method" placeholder="请选择支付方式" style="width: 100%">
            <el-option label="现金" value="现金" />
            <el-option label="微信" value="微信" />
            <el-option label="支付宝" value="支付宝" />
            <el-option label="银行卡" value="银行卡" />
            <el-option label="医保卡" value="医保卡" />
          </el-select>
        </el-form-item>
        <el-form-item label="支付状态" prop="pay_status">
          <el-select v-model="form.pay_status" placeholder="请选择支付状态" style="width: 100%">
            <el-option label="待支付" value="待支付" />
            <el-option label="已支付" value="已支付" />
            <el-option label="已退款" value="已退款" />
          </el-select>
        </el-form-item>
        <el-form-item label="支付时间" prop="pay_time">
          <el-date-picker v-model="form.pay_time" type="datetime" placeholder="选择支付时间" value-format="YYYY-MM-DD HH:mm:ss" style="width: 100%" />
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
import { costApi, communityApi } from '@/api'

const tableData = ref([])
const communityOptions = ref([])
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref(null)
const filters = ref({
  community_id: '',
  service_type: '',
  pay_status: ''
})
const form = ref({
  order_id: null,
  elder_id: null,
  community_id: '',
  service_type: '',
  total_cost: null,
  subsidy_amount: null,
  insurance_amount: null,
  self_pay_amount: null,
  pay_method: '',
  pay_status: '',
  pay_time: ''
})
const rules = {
  elder_id: [{ required: true, message: '请输入老人ID', trigger: 'blur' }],
  community_id: [{ required: true, message: '请选择社区', trigger: 'change' }],
  service_type: [{ required: true, message: '请选择服务类型', trigger: 'change' }],
  total_cost: [{ required: true, message: '请输入总费用', trigger: 'blur' }],
  pay_status: [{ required: true, message: '请选择支付状态', trigger: 'change' }]
}

const loadData = async () => {
  try {
    const res = await costApi.list({
      page: page.value,
      pageSize: pageSize.value,
      community_id: filters.value.community_id || undefined,
      service_type: filters.value.service_type || undefined,
      pay_status: filters.value.pay_status || undefined
    })
    tableData.value = res.data?.list ?? res.data ?? []
    total.value = res.data?.total ?? res.total ?? 0
  } catch (e) {
    ElMessage.error(e.message || '加载失败')
  }
}

const resetFilter = () => {
  filters.value = { community_id: '', service_type: '', pay_status: '' }
  page.value = 1
  loadData()
}

const getRowId = (row) => row.cost_id ?? row.id

const openDialog = (row) => {
  isEdit.value = !!row
  form.value = row
    ? { ...row }
    : {
        order_id: null,
        elder_id: null,
        community_id: '',
        service_type: '',
        total_cost: null,
        subsidy_amount: null,
        insurance_amount: null,
        self_pay_amount: null,
        pay_method: '',
        pay_status: '',
        pay_time: ''
      }
  dialogVisible.value = true
}

const handleSubmit = async () => {
  await formRef.value?.validate()
  try {
    if (isEdit.value) {
      await costApi.update(getRowId(form.value), form.value)
      ElMessage.success('更新成功')
    } else {
      await costApi.add(form.value)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    loadData()
  } catch (e) {
    ElMessage.error(e.message || '操作失败')
  }
}

const handleDelete = async (row) => {
  await ElMessageBox.confirm('确定要删除该费用记录吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  })
  try {
    await costApi.del(getRowId(row))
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
