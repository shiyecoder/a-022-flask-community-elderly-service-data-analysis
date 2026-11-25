"""
生成约 10 万条模拟数据并保存为 CSV 文件（不依赖数据库）
运行方式: cd data_generator && python generate_csv.py
输出目录: data_generator/csv_output/
"""
import os
import csv
import random
import datetime
from faker import Faker

fake = Faker('zh_CN')
random.seed(42)

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'csv_output')
os.makedirs(OUTPUT_DIR, exist_ok=True)

DISTRICTS = ['东城区', '西城区', '朝阳区', '海淀区', '丰台区']
COMMUNITY_NAMES = [
    '阳光社区', '和平社区', '幸福社区', '康乐社区', '安居社区',
    '温馨社区', '祥和社区', '富强社区', '民安社区', '永安社区',
    '长青社区', '福寿社区', '慈爱社区', '同心社区', '惠民社区',
    '春晖社区', '德馨社区', '仁和社区', '新华社区', '瑞祥社区'
]
SERVICE_TYPES = ['家政保洁', '送餐服务', '医疗护理', '康复理疗', '心理咨询', '陪伴聊天', '代办跑腿', '紧急救援']
SERVICE_TYPE_WEIGHTS = [20, 18, 15, 10, 8, 15, 10, 4]


def write_csv(filename, headers, rows):
    path = os.path.join(OUTPUT_DIR, filename)
    with open(path, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)
    print(f"  -> {filename}  ({len(rows):,} 条)")
    return len(rows)


def fmt_dt(dt):
    return dt.strftime('%Y-%m-%d %H:%M:%S') if dt else ''


def fmt_date(d):
    return d.strftime('%Y-%m-%d') if d else ''


# ============================================================
# 1. 社区信息 (20)
# ============================================================
def gen_community():
    print("[1/12] 社区信息...")
    rows = []
    for i, name in enumerate(COMMUNITY_NAMES):
        rows.append([
            i + 1, name, DISTRICTS[i % 5],
            random.randint(200, 400), random.randint(8, 15),
            round(random.uniform(1.5, 5.0), 2),
            fmt_date(fake.date_between(start_date='-10y', end_date='-2y'))
        ])
    return write_csv('01_community_info.csv',
                      ['community_id', 'community_name', 'district', 'elder_count', 'staff_count', 'area', 'establish_date'],
                      rows)


# ============================================================
# 2. 服务人员 (200)
# ============================================================
def gen_staff():
    print("[2/12] 服务人员...")
    categories = ['家政', '医疗', '康复', '心理', '综合']
    levels = ['初级', '中级', '高级']
    statuses = ['在岗', '在岗', '在岗', '在岗', '休假']
    rows = []
    for i in range(200):
        gender = random.choice(['男', '女'])
        rows.append([
            i + 1, fake.name(), gender, random.randint(22, 50),
            random.randint(1, 20), random.choice(categories),
            random.choice(levels),
            fmt_date(fake.date_between(start_date='-5y', end_date='-1m')),
            random.choice(statuses)
        ])
    return write_csv('02_staff_info.csv',
                      ['staff_id', 'name', 'gender', 'age', 'community_id', 'service_category', 'skill_level', 'hire_date', 'status'],
                      rows)


# ============================================================
# 3. 老人信息 (5000)
# ============================================================
def gen_elder():
    print("[3/12] 老人信息...")
    health_levels = ['健康', '亚健康', '慢性病', '失能', '半失能']
    health_weights = [30, 30, 25, 5, 10]
    living_statuses = ['独居', '与子女同住', '与配偶同住', '养老院']
    living_weights = [25, 35, 30, 10]
    educations = ['小学', '初中', '高中', '大专', '本科及以上']
    rows = []
    for i in range(5000):
        gender = random.choice(['男', '女'])
        age = random.choices(range(60, 101), weights=[max(1, 100 - a) for a in range(60, 101)])[0]
        rows.append([
            i + 1, fake.name(), gender, age,
            random.randint(1, 20),
            random.choices(health_levels, weights=health_weights)[0],
            random.choices(living_statuses, weights=living_weights)[0],
            random.choice(educations),
            random.choices([0, 1], weights=[15, 85])[0],
            fmt_dt(fake.date_time_between(start_date='-2y', end_date='now'))
        ])
    return write_csv('03_elder_info.csv',
                      ['elder_id', 'name', 'gender', 'age', 'community_id', 'health_level', 'living_status', 'education', 'has_medical_insurance', 'register_time'],
                      rows)


# ============================================================
# 4. 健康档案 (5000)
# ============================================================
def gen_health_record():
    print("[4/12] 健康档案...")
    diseases = ['无', '高血压', '糖尿病', '冠心病', '脑卒中', '高血压,糖尿病', '高血压,冠心病']
    disability_types = ['无', '无', '无', '无', '视力', '听力', '肢体']
    disability_levels = ['无', '无', '无', '轻度', '中度', '重度']
    blood_types = ['A', 'B', 'O', 'AB']
    rows = []
    for eid in range(1, 5001):
        rows.append([
            eid, eid, random.choice(diseases), random.choice(disability_types),
            random.choice(disability_levels), random.choice(blood_types),
            fmt_dt(fake.date_time_between(start_date='-1y', end_date='now'))
        ])
    return write_csv('04_health_record.csv',
                      ['record_id', 'elder_id', 'chronic_disease', 'disability_type', 'disability_level', 'blood_type', 'update_time'],
                      rows)


# ============================================================
# 5. 服务项目 (30)
# ============================================================
def gen_service_item():
    print("[5/12] 服务项目...")
    items = [
        ('家政保洁', '日常保洁', 80, 60), ('家政保洁', '深度保洁', 150, 120), ('家政保洁', '衣物清洗', 50, 45), ('家政保洁', '家电清洗', 120, 90),
        ('送餐服务', '上门送餐', 25, 30), ('送餐服务', '营养配餐', 40, 45), ('送餐服务', '特殊饮食', 50, 40),
        ('医疗护理', '上门测量', 60, 30), ('医疗护理', '伤口护理', 100, 45), ('医疗护理', '注射服务', 80, 20), ('医疗护理', '健康咨询', 50, 30),
        ('康复理疗', '康复训练', 120, 60), ('康复理疗', '按摩推拿', 100, 45), ('康复理疗', '针灸理疗', 130, 50), ('康复理疗', '言语训练', 110, 40),
        ('心理咨询', '心理疏导', 100, 60), ('心理咨询', '情绪管理', 90, 45), ('心理咨询', '睡眠调理', 80, 40),
        ('陪伴聊天', '日常陪伴', 40, 60), ('陪伴聊天', '外出陪同', 60, 90), ('陪伴聊天', '读书读报', 30, 45),
        ('代办跑腿', '代购物品', 30, 45), ('代办跑腿', '代缴费用', 20, 30), ('代办跑腿', '代取快递', 15, 20), ('代办跑腿', '代办证件', 50, 60),
        ('紧急救援', 'SOS呼叫', 0, 15), ('紧急救援', '跌倒救助', 0, 20), ('紧急救援', '急病送医', 0, 30),
        ('家政保洁', '玻璃清洁', 100, 90), ('送餐服务', '节日特餐', 60, 50),
    ]
    rows = []
    items_by_type = {}
    for i, (stype, name, price, dur) in enumerate(items):
        item_id = i + 1
        rows.append([item_id, stype, name, price, dur, 1])
        items_by_type.setdefault(stype, []).append(item_id)
    write_csv('05_service_item.csv',
              ['item_id', 'service_type', 'item_name', 'unit_price', 'duration_estimate', 'is_active'],
              rows)
    return items_by_type, len(rows)


# ============================================================
# 6. 服务工单 (30000)
# ============================================================
def gen_service_order(items_by_type):
    print("[6/12] 服务工单...")
    statuses = ['待接单', '进行中', '已完成', '已取消', '已评价']
    status_weights = [5, 5, 40, 5, 45]
    rows = []
    completed_orders = []
    base_date = datetime.datetime(2024, 1, 1)
    for i in range(30000):
        order_id = i + 1
        stype = random.choices(SERVICE_TYPES, weights=SERVICE_TYPE_WEIGHTS)[0]
        item_id = random.choice(items_by_type.get(stype, [1]))
        elder_id = random.randint(1, 5000)
        community_id = random.randint(1, 20)
        staff_id = random.randint(1, 200)
        status = random.choices(statuses, weights=status_weights)[0]
        days_offset = random.randint(0, 730)
        hour = random.choices(range(24), weights=[1] * 6 + [5] * 12 + [3] * 4 + [1] * 2)[0]
        create_time = base_date + datetime.timedelta(days=days_offset, hours=hour, minutes=random.randint(0, 59))
        start_time = create_time + datetime.timedelta(minutes=random.randint(10, 120)) if status != '待接单' else None
        end_time = start_time + datetime.timedelta(minutes=random.randint(20, 180)) if status in ('已完成', '已评价') else None
        cost = round(random.uniform(15, 200), 2) if status in ('已完成', '已评价') else 0
        rows.append([
            order_id, elder_id, community_id, item_id, stype, staff_id,
            status, cost, fmt_dt(create_time), fmt_dt(start_time), fmt_dt(end_time)
        ])
        if status in ('已完成', '已评价') and cost > 0:
            completed_orders.append({
                'order_id': order_id, 'elder_id': elder_id, 'community_id': community_id,
                'staff_id': staff_id, 'service_type': stype, 'cost': cost, 'end_time': end_time
            })
    cnt = write_csv('06_service_order.csv',
                    ['order_id', 'elder_id', 'community_id', 'item_id', 'service_type', 'staff_id', 'order_status', 'cost', 'create_time', 'start_time', 'end_time'],
                    rows)
    return completed_orders, cnt


# ============================================================
# 7. 服务评价 (20000)
# ============================================================
def gen_evaluation(completed_orders):
    print("[7/12] 服务评价...")
    rows = []
    for i, o in enumerate(completed_orders[:20000]):
        base = random.choices([3, 4, 5], weights=[10, 30, 60])[0]
        eval_time = o['end_time'] + datetime.timedelta(minutes=random.randint(5, 1440)) if o['end_time'] else datetime.datetime.now()
        rows.append([
            i + 1, o['order_id'], o['elder_id'], o['staff_id'], o['service_type'],
            base,
            max(1, base + random.randint(-1, 1)),
            max(1, base + random.randint(-1, 1)),
            max(1, base + random.randint(-1, 1)),
            fmt_dt(eval_time)
        ])
    return write_csv('07_service_evaluation.csv',
                      ['eval_id', 'order_id', 'elder_id', 'staff_id', 'service_type', 'score', 'attitude_score', 'quality_score', 'timeliness_score', 'eval_time'],
                      rows)


# ============================================================
# 8. 健康监测 (15000)
# ============================================================
def gen_health_monitor():
    print("[8/12] 健康监测...")
    rows = []
    base_date = datetime.datetime(2024, 6, 1)
    for i in range(15000):
        elder_id = random.randint(1, 5000)
        hr = random.gauss(75, 12)
        sbp = random.gauss(130, 18)
        dbp = random.gauss(80, 10)
        bs = random.gauss(5.5, 1.2)
        temp = random.gauss(36.5, 0.4)
        spo2 = min(100, max(88, int(random.gauss(97, 2))))
        is_abnormal = 1 if (hr < 50 or hr > 100 or sbp > 160 or sbp < 90 or dbp > 100 or bs > 7.8 or bs < 3.0 or temp > 37.5 or spo2 < 93) else 0
        monitor_time = base_date + datetime.timedelta(days=random.randint(0, 600), hours=random.randint(6, 22), minutes=random.randint(0, 59))
        rows.append([
            i + 1, elder_id, int(hr), int(sbp), int(dbp),
            round(bs, 1), round(temp, 1), spo2, is_abnormal,
            fmt_dt(monitor_time)
        ])
    return write_csv('08_health_monitor.csv',
                      ['monitor_id', 'elder_id', 'heart_rate', 'systolic_bp', 'diastolic_bp', 'blood_sugar', 'body_temperature', 'spo2', 'is_abnormal', 'monitor_time'],
                      rows)


# ============================================================
# 9. 活动信息 (100)
# ============================================================
def gen_activity_info():
    print("[9/12] 活动信息...")
    types = ['棋牌娱乐', '书法绘画', '健康讲座', '广场舞', '手工制作', '唱歌合唱', '太极拳', '园艺种植']
    names_map = {
        '棋牌娱乐': ['象棋友谊赛', '围棋交流会', '扑克牌大赛', '麻将联谊'],
        '书法绘画': ['书法入门班', '国画欣赏课', '硬笔书法班', '水彩画班'],
        '健康讲座': ['高血压防治讲座', '糖尿病饮食讲座', '心脏健康讲座', '秋冬养生讲座'],
        '广场舞': ['广场舞基础班', '民族舞体验', '交谊舞教学', '健身操活动'],
        '手工制作': ['编织小组', '剪纸艺术班', '陶艺体验', '折纸活动'],
        '唱歌合唱': ['合唱团排练', '红歌大家唱', '戏曲表演', 'KTV联谊'],
        '太极拳': ['太极拳晨练', '太极剑教学', '八段锦练习', '站桩养生'],
        '园艺种植': ['阳台种菜班', '花卉养护课', '盆景制作', '种子种植体验'],
    }
    statuses = ['已结束', '已结束', '已结束', '已结束', '进行中', '未开始']
    rows = []
    for i in range(100):
        atype = random.choice(types)
        aname = random.choice(names_map[atype])
        rows.append([
            i + 1, random.randint(1, 20), atype, aname, random.randint(15, 80),
            fmt_date(fake.date_between(start_date='-2y', end_date='+1m')),
            f"{random.randint(8, 14):02d}:00:00",
            f"{random.randint(15, 18):02d}:00:00",
            random.choice(statuses)
        ])
    return write_csv('09_activity_info.csv',
                      ['activity_id', 'community_id', 'activity_type', 'activity_name', 'max_participants', 'activity_date', 'start_time', 'end_time', 'status'],
                      rows)


# ============================================================
# 10. 活动参与记录 (8000)
# ============================================================
def gen_activity_record():
    print("[10/12] 活动参与记录...")
    rows = []
    for i in range(8000):
        rows.append([
            i + 1, random.randint(1, 100), random.randint(1, 5000), random.randint(1, 20),
            fmt_dt(fake.date_time_between(start_date='-2y', end_date='now')),
            random.randint(30, 180),
            random.choices([3, 4, 5], weights=[15, 35, 50])[0]
        ])
    return write_csv('10_activity_record.csv',
                      ['record_id', 'activity_id', 'elder_id', 'community_id', 'sign_in_time', 'duration', 'rating'],
                      rows)


# ============================================================
# 11. 告警记录 (3000)
# ============================================================
def gen_alert():
    print("[11/12] 告警记录...")
    alert_types = ['心率异常', '血压异常', '血糖异常', '体温异常', '血氧异常', '跌倒检测', 'SOS求助']
    levels = ['一般', '严重', '紧急']
    level_weights = [50, 35, 15]
    handle_statuses = ['待处理', '处理中', '已处理', '已忽略']
    handle_weights = [10, 5, 75, 10]
    rows = []
    for i in range(3000):
        atime = fake.date_time_between(start_date='-2y', end_date='now')
        hs = random.choices(handle_statuses, weights=handle_weights)[0]
        htime = atime + datetime.timedelta(minutes=random.randint(5, 240)) if hs in ('已处理', '已忽略') else None
        rows.append([
            i + 1, random.randint(1, 5000), random.randint(1, 20),
            random.choice(alert_types),
            random.choices(levels, weights=level_weights)[0],
            hs, fmt_dt(atime), fmt_dt(htime)
        ])
    return write_csv('11_alert_record.csv',
                      ['alert_id', 'elder_id', 'community_id', 'alert_type', 'alert_level', 'handle_status', 'alert_time', 'handle_time'],
                      rows)


# ============================================================
# 12. 费用结算 (20000)
# ============================================================
def gen_cost(completed_orders):
    print("[12/12] 费用结算...")
    pay_methods = ['现金', '微信', '支付宝', '银行卡', '医保卡']
    pay_weights = [10, 35, 25, 15, 15]
    rows = []
    for i, o in enumerate(completed_orders[:20000]):
        total = o['cost']
        subsidy = round(total * random.uniform(0.1, 0.3), 2)
        insurance = round(total * random.uniform(0, 0.2), 2)
        self_pay = round(max(0, total - subsidy - insurance), 2)
        ptime = o['end_time'] + datetime.timedelta(hours=random.randint(0, 48)) if o['end_time'] else datetime.datetime.now()
        rows.append([
            i + 1, o['order_id'], o['elder_id'], o['community_id'], o['service_type'],
            total, subsidy, insurance, self_pay,
            random.choices(pay_methods, weights=pay_weights)[0],
            random.choices(['已支付', '已支付', '已支付', '待支付'], weights=[85, 5, 5, 5])[0],
            fmt_dt(ptime)
        ])
    return write_csv('12_cost_record.csv',
                      ['cost_id', 'order_id', 'elder_id', 'community_id', 'service_type', 'total_cost', 'subsidy_amount', 'insurance_amount', 'self_pay_amount', 'pay_method', 'pay_status', 'pay_time'],
                      rows)


# ============================================================
# 主入口
# ============================================================
if __name__ == '__main__':
    print("=" * 55)
    print("  社区养老服务数据分析系统 — 生成 CSV 数据")
    print("=" * 55)
    print(f"  输出目录: {OUTPUT_DIR}\n")

    total = 0
    total += gen_community()
    total += gen_staff()
    total += gen_elder()
    total += gen_health_record()
    items_by_type, cnt = gen_service_item()
    total += cnt
    completed_orders, cnt = gen_service_order(items_by_type)
    total += cnt
    total += gen_evaluation(completed_orders)
    total += gen_health_monitor()
    total += gen_activity_info()
    total += gen_activity_record()
    total += gen_alert()
    total += gen_cost(completed_orders)

    print(f"\n{'=' * 55}")
    print(f"  全部完成! 共生成 {total:,} 条数据")
    print(f"  12 个 CSV 文件已保存到: {OUTPUT_DIR}")
    print(f"{'=' * 55}")
