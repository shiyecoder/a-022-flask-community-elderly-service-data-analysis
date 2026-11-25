<template>
  <div class="page-container">
    <div class="page-header">
      <span class="page-title">社区管理</span>
      <el-button type="primary" @click="openDialog()">新增</el-button>
    </div>
    <div class="filter-bar">
      <el-input v-model="filters.keyword" placeholder="关键字搜索" clearable style="width: 200px" />
      <el-select v-model="filters.district" placeholder="所属区域" clearable style="width: 140px">
        <el-option label="东城区" value="东城区" />
        <el-option label="西城区" value="西城区" />
        <el-option label="朝阳区" value="朝阳区" />
        <el-option label="海淀区" value="海淀区" />
        <el-option label="丰台区" value="丰台区" />
      </el-select>
      <el-button type="primary" @click="loadData">查询</el-button>
      <el-button @click="resetFilters">重置</el-button>
    </div>
    <div class="table-card">
      <el-table :data="tableData" stripe>
        <el-table-column prop="community_name" label="社区名称" />
        <el-table-column prop="district" label="所属区域" />
        <el-table-column prop="elder_count" label="老人数量" />
        <el-table-column prop="staff_count" label="服务人员数" />
        <el-table-column prop="area" label="面积(㎡)" />
        <el-table-column prop="establish_date" label="成立日期" />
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
        <el-form-item label="社区名称" prop="community_name">
          <el-input v-model="form.community_name" placeholder="请输入社区名称" />
        </el-form-item>
        <el-form-item label="所属区域" prop="district">
          <el-select v-model="form.district" placeholder="请选择区域" style="width: 100%">
            <el-option label="东城区" value="东城区" />
            <el-option label="西城区" value="西城区" />
            <el-option label="朝阳区" value="朝阳区" />
            <el-option label="海淀区" value="海淀区" />
            <el-option label="丰台区" value="丰台区" />
          </el-select>
        </el-form-item>
        <el-form-item label="老人数量" prop="elder_count">
          <el-input-number v-model="form.elder_count" :min="0" style="width: 100%" />
        </el-form-item>
        <el-form-item label="服务人员数" prop="staff_count">
          <el-input-number v-model="form.staff_count" :min="0" style="width: 100%" />
        </el-form-item>
        <el-form-item label="面积(㎡)" prop="area">
          <el-input-number v-model="form.area" :min="0" :precision="2" style="width: 100%" />
        </el-form-item>
        <el-form-item label="成立日期" prop="establish_date">
          <el-date-picker v-model="form.establish_date" type="date" placeholder="选择日期" value-format="YYYY-MM-DD" style="width: 100%" />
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
import { communityApi } from '@/api'

const tableData = ref([])
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref(null)
const filters = ref({
  keyword: '',
  district: ''
})
const form = ref({
  community_name: '',
  district: '',
  elder_count: 0,
  staff_count: 0,
  area: 0,
  establish_date: ''
})
const rules = {
  community_name: [{ required: true, message: '请输入社区名称', trigger: 'blur' }],
  district: [{ required: true, message: '请选择所属区域', trigger: 'change' }]
}

const loadData = async () => {
  try {
    const res = await communityApi.list({
      page: page.value,
      pageSize: pageSize.value,
      keyword: filters.value.keyword || undefined,
      district: filters.value.district || undefined
    })
    tableData.value = res.data?.list ?? res.data ?? []
    total.value = res.data?.total ?? res.total ?? 0
  } catch (e) {
    ElMessage.error(e.message || '加载失败')
  }
}

const resetFilters = () => {
  filters.value = { keyword: '', district: '' }
  page.value = 1
  loadData()
}

const openDialog = (row) => {
  isEdit.value = !!row
  form.value = row
    ? { ...row }
    : {
        community_name: '',
        district: '',
        elder_count: 0,
        staff_count: 0,
        area: 0,
        establish_date: ''
      }
  dialogVisible.value = true
}

const handleSubmit = async () => {
  await formRef.value?.validate()
  try {
    if (isEdit.value) {
      await communityApi.update(form.value.id, form.value)
      ElMessage.success('更新成功')
    } else {
      await communityApi.add(form.value)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    loadData()
  } catch (e) {
    ElMessage.error(e.message || '操作失败')
  }
}

const handleDelete = async (row) => {
  await ElMessageBox.confirm('确定要删除该社区吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  })
  try {
    await communityApi.del(row.id)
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
