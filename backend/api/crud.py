"""
通用 CRUD API — 12张业务表的增删改查接口（全部带分页）
"""
from flask import Blueprint, request
from utils.db import query, query_one, execute, paginate
from utils.response import success, fail, page_response
from utils.auth import login_required

crud_bp = Blueprint('crud', __name__)

# ============================================================
# 社区信息
# ============================================================
@crud_bp.route('/community', methods=['GET'])
@login_required
def community_list():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 10))
    keyword = request.args.get('keyword', '').strip()
    district = request.args.get('district', '').strip()
    sql = "SELECT * FROM community_info WHERE 1=1"
    args = []
    if keyword:
        sql += " AND community_name LIKE %s"
        args.append(f"%{keyword}%")
    if district:
        sql += " AND district = %s"
        args.append(district)
    sql += " ORDER BY community_id DESC"
    return page_response(paginate(sql, args, page, page_size))

@crud_bp.route('/community/<int:id>', methods=['GET'])
@login_required
def community_detail(id):
    row = query_one("SELECT * FROM community_info WHERE community_id=%s", (id,))
    return success(row) if row else fail('不存在')

@crud_bp.route('/community', methods=['POST'])
@login_required
def community_add():
    d = request.get_json()
    execute("INSERT INTO community_info (community_name,district,elder_count,staff_count,area,establish_date) VALUES (%s,%s,%s,%s,%s,%s)",
            (d.get('community_name'), d.get('district'), d.get('elder_count', 0), d.get('staff_count', 0), d.get('area', 0), d.get('establish_date')))
    return success(msg='添加成功')

@crud_bp.route('/community/<int:id>', methods=['PUT'])
@login_required
def community_update(id):
    d = request.get_json()
    execute("UPDATE community_info SET community_name=%s,district=%s,elder_count=%s,staff_count=%s,area=%s,establish_date=%s WHERE community_id=%s",
            (d.get('community_name'), d.get('district'), d.get('elder_count'), d.get('staff_count'), d.get('area'), d.get('establish_date'), id))
    return success(msg='更新成功')

@crud_bp.route('/community/<int:id>', methods=['DELETE'])
@login_required
def community_delete(id):
    execute("DELETE FROM community_info WHERE community_id=%s", (id,))
    return success(msg='删除成功')

@crud_bp.route('/community/all', methods=['GET'])
@login_required
def community_all():
    rows = query("SELECT community_id, community_name FROM community_info ORDER BY community_id")
    return success(rows)

# ============================================================
# 老人信息
# ============================================================
@crud_bp.route('/elder', methods=['GET'])
@login_required
def elder_list():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 10))
    keyword = request.args.get('keyword', '').strip()
    community_id = request.args.get('community_id', '').strip()
    health_level = request.args.get('health_level', '').strip()
    living_status = request.args.get('living_status', '').strip()
    sql = "SELECT e.*, c.community_name FROM elder_info e LEFT JOIN community_info c ON e.community_id=c.community_id WHERE 1=1"
    args = []
    if keyword:
        sql += " AND e.name LIKE %s"
        args.append(f"%{keyword}%")
    if community_id:
        sql += " AND e.community_id = %s"
        args.append(community_id)
    if health_level:
        sql += " AND e.health_level = %s"
        args.append(health_level)
    if living_status:
        sql += " AND e.living_status = %s"
        args.append(living_status)
    sql += " ORDER BY e.elder_id DESC"
    return page_response(paginate(sql, args, page, page_size))

@crud_bp.route('/elder/<int:id>', methods=['GET'])
@login_required
def elder_detail(id):
    row = query_one("SELECT e.*, c.community_name FROM elder_info e LEFT JOIN community_info c ON e.community_id=c.community_id WHERE e.elder_id=%s", (id,))
    return success(row) if row else fail('不存在')

@crud_bp.route('/elder', methods=['POST'])
@login_required
def elder_add():
    d = request.get_json()
    execute("INSERT INTO elder_info (name,gender,age,community_id,health_level,living_status,education,has_medical_insurance,register_time) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)",
            (d.get('name'), d.get('gender'), d.get('age'), d.get('community_id'), d.get('health_level'), d.get('living_status'), d.get('education'), d.get('has_medical_insurance',1), d.get('register_time')))
    return success(msg='添加成功')

@crud_bp.route('/elder/<int:id>', methods=['PUT'])
@login_required
def elder_update(id):
    d = request.get_json()
    execute("UPDATE elder_info SET name=%s,gender=%s,age=%s,community_id=%s,health_level=%s,living_status=%s,education=%s,has_medical_insurance=%s WHERE elder_id=%s",
            (d.get('name'), d.get('gender'), d.get('age'), d.get('community_id'), d.get('health_level'), d.get('living_status'), d.get('education'), d.get('has_medical_insurance'), id))
    return success(msg='更新成功')

@crud_bp.route('/elder/<int:id>', methods=['DELETE'])
@login_required
def elder_delete(id):
    execute("DELETE FROM elder_info WHERE elder_id=%s", (id,))
    return success(msg='删除成功')

# ============================================================
# 服务人员
# ============================================================
@crud_bp.route('/staff', methods=['GET'])
@login_required
def staff_list():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 10))
    keyword = request.args.get('keyword', '').strip()
    community_id = request.args.get('community_id', '').strip()
    service_category = request.args.get('service_category', '').strip()
    sql = "SELECT s.*, c.community_name FROM staff_info s LEFT JOIN community_info c ON s.community_id=c.community_id WHERE 1=1"
    args = []
    if keyword:
        sql += " AND s.name LIKE %s"
        args.append(f"%{keyword}%")
    if community_id:
        sql += " AND s.community_id = %s"
        args.append(community_id)
    if service_category:
        sql += " AND s.service_category = %s"
        args.append(service_category)
    sql += " ORDER BY s.staff_id DESC"
    return page_response(paginate(sql, args, page, page_size))

@crud_bp.route('/staff/<int:id>', methods=['GET'])
@login_required
def staff_detail(id):
    row = query_one("SELECT s.*, c.community_name FROM staff_info s LEFT JOIN community_info c ON s.community_id=c.community_id WHERE s.staff_id=%s", (id,))
    return success(row) if row else fail('不存在')

@crud_bp.route('/staff', methods=['POST'])
@login_required
def staff_add():
    d = request.get_json()
    execute("INSERT INTO staff_info (name,gender,age,community_id,service_category,skill_level,hire_date,status) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
            (d.get('name'), d.get('gender'), d.get('age'), d.get('community_id'), d.get('service_category'), d.get('skill_level'), d.get('hire_date'), d.get('status','在岗')))
    return success(msg='添加成功')

@crud_bp.route('/staff/<int:id>', methods=['PUT'])
@login_required
def staff_update(id):
    d = request.get_json()
    execute("UPDATE staff_info SET name=%s,gender=%s,age=%s,community_id=%s,service_category=%s,skill_level=%s,hire_date=%s,status=%s WHERE staff_id=%s",
            (d.get('name'), d.get('gender'), d.get('age'), d.get('community_id'), d.get('service_category'), d.get('skill_level'), d.get('hire_date'), d.get('status'), id))
    return success(msg='更新成功')

@crud_bp.route('/staff/<int:id>', methods=['DELETE'])
@login_required
def staff_delete(id):
    execute("DELETE FROM staff_info WHERE staff_id=%s", (id,))
    return success(msg='删除成功')

# ============================================================
# 服务项目
# ============================================================
@crud_bp.route('/service-item', methods=['GET'])
@login_required
def service_item_list():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 10))
    keyword = request.args.get('keyword', '').strip()
    service_type = request.args.get('service_type', '').strip()
    sql = "SELECT * FROM service_item WHERE 1=1"
    args = []
    if keyword:
        sql += " AND item_name LIKE %s"
        args.append(f"%{keyword}%")
    if service_type:
        sql += " AND service_type = %s"
        args.append(service_type)
    sql += " ORDER BY item_id DESC"
    return page_response(paginate(sql, args, page, page_size))

@crud_bp.route('/service-item/<int:id>', methods=['GET'])
@login_required
def service_item_detail(id):
    return success(query_one("SELECT * FROM service_item WHERE item_id=%s", (id,)))

@crud_bp.route('/service-item', methods=['POST'])
@login_required
def service_item_add():
    d = request.get_json()
    execute("INSERT INTO service_item (service_type,item_name,unit_price,duration_estimate,is_active) VALUES (%s,%s,%s,%s,%s)",
            (d.get('service_type'), d.get('item_name'), d.get('unit_price',0), d.get('duration_estimate',60), d.get('is_active',1)))
    return success(msg='添加成功')

@crud_bp.route('/service-item/<int:id>', methods=['PUT'])
@login_required
def service_item_update(id):
    d = request.get_json()
    execute("UPDATE service_item SET service_type=%s,item_name=%s,unit_price=%s,duration_estimate=%s,is_active=%s WHERE item_id=%s",
            (d.get('service_type'), d.get('item_name'), d.get('unit_price'), d.get('duration_estimate'), d.get('is_active'), id))
    return success(msg='更新成功')

@crud_bp.route('/service-item/<int:id>', methods=['DELETE'])
@login_required
def service_item_delete(id):
    execute("DELETE FROM service_item WHERE item_id=%s", (id,))
    return success(msg='删除成功')

# ============================================================
# 服务工单
# ============================================================
@crud_bp.route('/order', methods=['GET'])
@login_required
def order_list():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 10))
    keyword = request.args.get('keyword', '').strip()
    community_id = request.args.get('community_id', '').strip()
    service_type = request.args.get('service_type', '').strip()
    order_status = request.args.get('order_status', '').strip()
    sql = """SELECT o.*, e.name as elder_name, s.name as staff_name, c.community_name
             FROM service_order o
             LEFT JOIN elder_info e ON o.elder_id=e.elder_id
             LEFT JOIN staff_info s ON o.staff_id=s.staff_id
             LEFT JOIN community_info c ON o.community_id=c.community_id WHERE 1=1"""
    args = []
    if keyword:
        sql += " AND (e.name LIKE %s OR s.name LIKE %s)"
        args += [f"%{keyword}%", f"%{keyword}%"]
    if community_id:
        sql += " AND o.community_id = %s"
        args.append(community_id)
    if service_type:
        sql += " AND o.service_type = %s"
        args.append(service_type)
    if order_status:
        sql += " AND o.order_status = %s"
        args.append(order_status)
    sql += " ORDER BY o.order_id DESC"
    return page_response(paginate(sql, args, page, page_size))

@crud_bp.route('/order/<int:id>', methods=['GET'])
@login_required
def order_detail(id):
    row = query_one("""SELECT o.*, e.name as elder_name, s.name as staff_name, c.community_name
                       FROM service_order o LEFT JOIN elder_info e ON o.elder_id=e.elder_id
                       LEFT JOIN staff_info s ON o.staff_id=s.staff_id
                       LEFT JOIN community_info c ON o.community_id=c.community_id WHERE o.order_id=%s""", (id,))
    return success(row) if row else fail('不存在')

@crud_bp.route('/order', methods=['POST'])
@login_required
def order_add():
    d = request.get_json()
    execute("INSERT INTO service_order (elder_id,community_id,item_id,service_type,staff_id,order_status,cost,create_time,start_time,end_time) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
            (d.get('elder_id'), d.get('community_id'), d.get('item_id'), d.get('service_type'), d.get('staff_id'), d.get('order_status','待接单'), d.get('cost',0), d.get('create_time'), d.get('start_time'), d.get('end_time')))
    return success(msg='添加成功')

@crud_bp.route('/order/<int:id>', methods=['PUT'])
@login_required
def order_update(id):
    d = request.get_json()
    execute("UPDATE service_order SET elder_id=%s,community_id=%s,item_id=%s,service_type=%s,staff_id=%s,order_status=%s,cost=%s,start_time=%s,end_time=%s WHERE order_id=%s",
            (d.get('elder_id'), d.get('community_id'), d.get('item_id'), d.get('service_type'), d.get('staff_id'), d.get('order_status'), d.get('cost'), d.get('start_time'), d.get('end_time'), id))
    return success(msg='更新成功')

@crud_bp.route('/order/<int:id>', methods=['DELETE'])
@login_required
def order_delete(id):
    execute("DELETE FROM service_order WHERE order_id=%s", (id,))
    return success(msg='删除成功')

# ============================================================
# 服务评价
# ============================================================
@crud_bp.route('/evaluation', methods=['GET'])
@login_required
def evaluation_list():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 10))
    service_type = request.args.get('service_type', '').strip()
    sql = """SELECT ev.*, e.name as elder_name, s.name as staff_name
             FROM service_evaluation ev
             LEFT JOIN elder_info e ON ev.elder_id=e.elder_id
             LEFT JOIN staff_info s ON ev.staff_id=s.staff_id WHERE 1=1"""
    args = []
    if service_type:
        sql += " AND ev.service_type = %s"
        args.append(service_type)
    sql += " ORDER BY ev.eval_id DESC"
    return page_response(paginate(sql, args, page, page_size))

@crud_bp.route('/evaluation/<int:id>', methods=['GET'])
@login_required
def evaluation_detail(id):
    return success(query_one("SELECT * FROM service_evaluation WHERE eval_id=%s", (id,)))

@crud_bp.route('/evaluation', methods=['POST'])
@login_required
def evaluation_add():
    d = request.get_json()
    execute("INSERT INTO service_evaluation (order_id,elder_id,staff_id,service_type,score,attitude_score,quality_score,timeliness_score,eval_time) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)",
            (d.get('order_id'), d.get('elder_id'), d.get('staff_id'), d.get('service_type'), d.get('score'), d.get('attitude_score'), d.get('quality_score'), d.get('timeliness_score'), d.get('eval_time')))
    return success(msg='添加成功')

@crud_bp.route('/evaluation/<int:id>', methods=['PUT'])
@login_required
def evaluation_update(id):
    d = request.get_json()
    execute("UPDATE service_evaluation SET order_id=%s,elder_id=%s,staff_id=%s,service_type=%s,score=%s,attitude_score=%s,quality_score=%s,timeliness_score=%s WHERE eval_id=%s",
            (d.get('order_id'), d.get('elder_id'), d.get('staff_id'), d.get('service_type'), d.get('score'), d.get('attitude_score'), d.get('quality_score'), d.get('timeliness_score'), id))
    return success(msg='更新成功')

@crud_bp.route('/evaluation/<int:id>', methods=['DELETE'])
@login_required
def evaluation_delete(id):
    execute("DELETE FROM service_evaluation WHERE eval_id=%s", (id,))
    return success(msg='删除成功')

# ============================================================
# 健康档案
# ============================================================
@crud_bp.route('/health-record', methods=['GET'])
@login_required
def health_record_list():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 10))
    keyword = request.args.get('keyword', '').strip()
    sql = """SELECT h.*, e.name as elder_name, e.age, e.gender FROM health_record h
             LEFT JOIN elder_info e ON h.elder_id=e.elder_id WHERE 1=1"""
    args = []
    if keyword:
        sql += " AND e.name LIKE %s"
        args.append(f"%{keyword}%")
    sql += " ORDER BY h.record_id DESC"
    return page_response(paginate(sql, args, page, page_size))

@crud_bp.route('/health-record/<int:id>', methods=['GET'])
@login_required
def health_record_detail(id):
    return success(query_one("SELECT h.*, e.name as elder_name FROM health_record h LEFT JOIN elder_info e ON h.elder_id=e.elder_id WHERE h.record_id=%s", (id,)))

@crud_bp.route('/health-record', methods=['POST'])
@login_required
def health_record_add():
    d = request.get_json()
    execute("INSERT INTO health_record (elder_id,chronic_disease,disability_type,disability_level,blood_type) VALUES (%s,%s,%s,%s,%s)",
            (d.get('elder_id'), d.get('chronic_disease','无'), d.get('disability_type','无'), d.get('disability_level','无'), d.get('blood_type','A')))
    return success(msg='添加成功')

@crud_bp.route('/health-record/<int:id>', methods=['PUT'])
@login_required
def health_record_update(id):
    d = request.get_json()
    execute("UPDATE health_record SET elder_id=%s,chronic_disease=%s,disability_type=%s,disability_level=%s,blood_type=%s WHERE record_id=%s",
            (d.get('elder_id'), d.get('chronic_disease'), d.get('disability_type'), d.get('disability_level'), d.get('blood_type'), id))
    return success(msg='更新成功')

@crud_bp.route('/health-record/<int:id>', methods=['DELETE'])
@login_required
def health_record_delete(id):
    execute("DELETE FROM health_record WHERE record_id=%s", (id,))
    return success(msg='删除成功')

# ============================================================
# 健康监测
# ============================================================
@crud_bp.route('/health-monitor', methods=['GET'])
@login_required
def health_monitor_list():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 10))
    elder_id = request.args.get('elder_id', '').strip()
    is_abnormal = request.args.get('is_abnormal', '').strip()
    sql = """SELECT m.*, e.name as elder_name FROM health_monitor m
             LEFT JOIN elder_info e ON m.elder_id=e.elder_id WHERE 1=1"""
    args = []
    if elder_id:
        sql += " AND m.elder_id = %s"
        args.append(elder_id)
    if is_abnormal != '':
        sql += " AND m.is_abnormal = %s"
        args.append(is_abnormal)
    sql += " ORDER BY m.monitor_id DESC"
    return page_response(paginate(sql, args, page, page_size))

@crud_bp.route('/health-monitor/<int:id>', methods=['GET'])
@login_required
def health_monitor_detail(id):
    return success(query_one("SELECT * FROM health_monitor WHERE monitor_id=%s", (id,)))

@crud_bp.route('/health-monitor', methods=['POST'])
@login_required
def health_monitor_add():
    d = request.get_json()
    execute("INSERT INTO health_monitor (elder_id,heart_rate,systolic_bp,diastolic_bp,blood_sugar,body_temperature,spo2,is_abnormal,monitor_time) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)",
            (d.get('elder_id'), d.get('heart_rate'), d.get('systolic_bp'), d.get('diastolic_bp'), d.get('blood_sugar'), d.get('body_temperature'), d.get('spo2'), d.get('is_abnormal',0), d.get('monitor_time')))
    return success(msg='添加成功')

@crud_bp.route('/health-monitor/<int:id>', methods=['PUT'])
@login_required
def health_monitor_update(id):
    d = request.get_json()
    execute("UPDATE health_monitor SET elder_id=%s,heart_rate=%s,systolic_bp=%s,diastolic_bp=%s,blood_sugar=%s,body_temperature=%s,spo2=%s,is_abnormal=%s WHERE monitor_id=%s",
            (d.get('elder_id'), d.get('heart_rate'), d.get('systolic_bp'), d.get('diastolic_bp'), d.get('blood_sugar'), d.get('body_temperature'), d.get('spo2'), d.get('is_abnormal'), id))
    return success(msg='更新成功')

@crud_bp.route('/health-monitor/<int:id>', methods=['DELETE'])
@login_required
def health_monitor_delete(id):
    execute("DELETE FROM health_monitor WHERE monitor_id=%s", (id,))
    return success(msg='删除成功')

# ============================================================
# 活动信息
# ============================================================
@crud_bp.route('/activity', methods=['GET'])
@login_required
def activity_list():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 10))
    keyword = request.args.get('keyword', '').strip()
    activity_type = request.args.get('activity_type', '').strip()
    sql = """SELECT a.*, c.community_name FROM activity_info a
             LEFT JOIN community_info c ON a.community_id=c.community_id WHERE 1=1"""
    args = []
    if keyword:
        sql += " AND a.activity_name LIKE %s"
        args.append(f"%{keyword}%")
    if activity_type:
        sql += " AND a.activity_type = %s"
        args.append(activity_type)
    sql += " ORDER BY a.activity_id DESC"
    return page_response(paginate(sql, args, page, page_size))

@crud_bp.route('/activity/<int:id>', methods=['GET'])
@login_required
def activity_detail(id):
    return success(query_one("SELECT a.*, c.community_name FROM activity_info a LEFT JOIN community_info c ON a.community_id=c.community_id WHERE a.activity_id=%s", (id,)))

@crud_bp.route('/activity', methods=['POST'])
@login_required
def activity_add():
    d = request.get_json()
    execute("INSERT INTO activity_info (community_id,activity_type,activity_name,max_participants,activity_date,start_time,end_time,status) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
            (d.get('community_id'), d.get('activity_type'), d.get('activity_name'), d.get('max_participants',50), d.get('activity_date'), d.get('start_time'), d.get('end_time'), d.get('status','未开始')))
    return success(msg='添加成功')

@crud_bp.route('/activity/<int:id>', methods=['PUT'])
@login_required
def activity_update(id):
    d = request.get_json()
    execute("UPDATE activity_info SET community_id=%s,activity_type=%s,activity_name=%s,max_participants=%s,activity_date=%s,start_time=%s,end_time=%s,status=%s WHERE activity_id=%s",
            (d.get('community_id'), d.get('activity_type'), d.get('activity_name'), d.get('max_participants'), d.get('activity_date'), d.get('start_time'), d.get('end_time'), d.get('status'), id))
    return success(msg='更新成功')

@crud_bp.route('/activity/<int:id>', methods=['DELETE'])
@login_required
def activity_delete(id):
    execute("DELETE FROM activity_info WHERE activity_id=%s", (id,))
    return success(msg='删除成功')

# ============================================================
# 活动参与记录
# ============================================================
@crud_bp.route('/activity-record', methods=['GET'])
@login_required
def activity_record_list():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 10))
    activity_id = request.args.get('activity_id', '').strip()
    sql = """SELECT r.*, e.name as elder_name, a.activity_name, c.community_name
             FROM activity_record r
             LEFT JOIN elder_info e ON r.elder_id=e.elder_id
             LEFT JOIN activity_info a ON r.activity_id=a.activity_id
             LEFT JOIN community_info c ON r.community_id=c.community_id WHERE 1=1"""
    args = []
    if activity_id:
        sql += " AND r.activity_id = %s"
        args.append(activity_id)
    sql += " ORDER BY r.record_id DESC"
    return page_response(paginate(sql, args, page, page_size))

@crud_bp.route('/activity-record/<int:id>', methods=['GET'])
@login_required
def activity_record_detail(id):
    return success(query_one("SELECT * FROM activity_record WHERE record_id=%s", (id,)))

@crud_bp.route('/activity-record', methods=['POST'])
@login_required
def activity_record_add():
    d = request.get_json()
    execute("INSERT INTO activity_record (activity_id,elder_id,community_id,sign_in_time,duration,rating) VALUES (%s,%s,%s,%s,%s,%s)",
            (d.get('activity_id'), d.get('elder_id'), d.get('community_id'), d.get('sign_in_time'), d.get('duration',0), d.get('rating',5)))
    return success(msg='添加成功')

@crud_bp.route('/activity-record/<int:id>', methods=['PUT'])
@login_required
def activity_record_update(id):
    d = request.get_json()
    execute("UPDATE activity_record SET activity_id=%s,elder_id=%s,community_id=%s,sign_in_time=%s,duration=%s,rating=%s WHERE record_id=%s",
            (d.get('activity_id'), d.get('elder_id'), d.get('community_id'), d.get('sign_in_time'), d.get('duration'), d.get('rating'), id))
    return success(msg='更新成功')

@crud_bp.route('/activity-record/<int:id>', methods=['DELETE'])
@login_required
def activity_record_delete(id):
    execute("DELETE FROM activity_record WHERE record_id=%s", (id,))
    return success(msg='删除成功')

# ============================================================
# 告警记录
# ============================================================
@crud_bp.route('/alert', methods=['GET'])
@login_required
def alert_list():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 10))
    alert_level = request.args.get('alert_level', '').strip()
    handle_status = request.args.get('handle_status', '').strip()
    alert_type = request.args.get('alert_type', '').strip()
    sql = """SELECT a.*, e.name as elder_name, c.community_name
             FROM alert_record a
             LEFT JOIN elder_info e ON a.elder_id=e.elder_id
             LEFT JOIN community_info c ON a.community_id=c.community_id WHERE 1=1"""
    args = []
    if alert_level:
        sql += " AND a.alert_level = %s"
        args.append(alert_level)
    if handle_status:
        sql += " AND a.handle_status = %s"
        args.append(handle_status)
    if alert_type:
        sql += " AND a.alert_type = %s"
        args.append(alert_type)
    sql += " ORDER BY a.alert_id DESC"
    return page_response(paginate(sql, args, page, page_size))

@crud_bp.route('/alert/<int:id>', methods=['GET'])
@login_required
def alert_detail(id):
    return success(query_one("SELECT * FROM alert_record WHERE alert_id=%s", (id,)))

@crud_bp.route('/alert', methods=['POST'])
@login_required
def alert_add():
    d = request.get_json()
    execute("INSERT INTO alert_record (elder_id,community_id,alert_type,alert_level,handle_status,alert_time,handle_time) VALUES (%s,%s,%s,%s,%s,%s,%s)",
            (d.get('elder_id'), d.get('community_id'), d.get('alert_type'), d.get('alert_level','一般'), d.get('handle_status','待处理'), d.get('alert_time'), d.get('handle_time')))
    return success(msg='添加成功')

@crud_bp.route('/alert/<int:id>', methods=['PUT'])
@login_required
def alert_update(id):
    d = request.get_json()
    execute("UPDATE alert_record SET elder_id=%s,community_id=%s,alert_type=%s,alert_level=%s,handle_status=%s,alert_time=%s,handle_time=%s WHERE alert_id=%s",
            (d.get('elder_id'), d.get('community_id'), d.get('alert_type'), d.get('alert_level'), d.get('handle_status'), d.get('alert_time'), d.get('handle_time'), id))
    return success(msg='更新成功')

@crud_bp.route('/alert/<int:id>', methods=['DELETE'])
@login_required
def alert_delete(id):
    execute("DELETE FROM alert_record WHERE alert_id=%s", (id,))
    return success(msg='删除成功')

# ============================================================
# 费用结算
# ============================================================
@crud_bp.route('/cost', methods=['GET'])
@login_required
def cost_list():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 10))
    community_id = request.args.get('community_id', '').strip()
    service_type = request.args.get('service_type', '').strip()
    pay_status = request.args.get('pay_status', '').strip()
    sql = """SELECT cr.*, e.name as elder_name, c.community_name
             FROM cost_record cr
             LEFT JOIN elder_info e ON cr.elder_id=e.elder_id
             LEFT JOIN community_info c ON cr.community_id=c.community_id WHERE 1=1"""
    args = []
    if community_id:
        sql += " AND cr.community_id = %s"
        args.append(community_id)
    if service_type:
        sql += " AND cr.service_type = %s"
        args.append(service_type)
    if pay_status:
        sql += " AND cr.pay_status = %s"
        args.append(pay_status)
    sql += " ORDER BY cr.cost_id DESC"
    return page_response(paginate(sql, args, page, page_size))

@crud_bp.route('/cost/<int:id>', methods=['GET'])
@login_required
def cost_detail(id):
    return success(query_one("SELECT * FROM cost_record WHERE cost_id=%s", (id,)))

@crud_bp.route('/cost', methods=['POST'])
@login_required
def cost_add():
    d = request.get_json()
    execute("INSERT INTO cost_record (order_id,elder_id,community_id,service_type,total_cost,subsidy_amount,insurance_amount,self_pay_amount,pay_method,pay_status,pay_time) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
            (d.get('order_id'), d.get('elder_id'), d.get('community_id'), d.get('service_type'), d.get('total_cost',0), d.get('subsidy_amount',0), d.get('insurance_amount',0), d.get('self_pay_amount',0), d.get('pay_method','微信'), d.get('pay_status','已支付'), d.get('pay_time')))
    return success(msg='添加成功')

@crud_bp.route('/cost/<int:id>', methods=['PUT'])
@login_required
def cost_update(id):
    d = request.get_json()
    execute("UPDATE cost_record SET order_id=%s,elder_id=%s,community_id=%s,service_type=%s,total_cost=%s,subsidy_amount=%s,insurance_amount=%s,self_pay_amount=%s,pay_method=%s,pay_status=%s,pay_time=%s WHERE cost_id=%s",
            (d.get('order_id'), d.get('elder_id'), d.get('community_id'), d.get('service_type'), d.get('total_cost'), d.get('subsidy_amount'), d.get('insurance_amount'), d.get('self_pay_amount'), d.get('pay_method'), d.get('pay_status'), d.get('pay_time'), id))
    return success(msg='更新成功')

@crud_bp.route('/cost/<int:id>', methods=['DELETE'])
@login_required
def cost_delete(id):
    execute("DELETE FROM cost_record WHERE cost_id=%s", (id,))
    return success(msg='删除成功')
