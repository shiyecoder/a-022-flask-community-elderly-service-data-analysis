"""
一键生成所有模拟数据 — 共12张表，约10万+条
运行方式: cd data_generator && python generate_all.py
"""
import pymysql
import random
import datetime
from faker import Faker

fake = Faker('zh_CN')
random.seed(42)

DB_CONFIG = {
    'host': '127.0.0.1',
    'port': 3306,
    'user': 'root',
    'password': '123456',
    'database': 'elder_care',
    'charset': 'utf8mb4'
}


# ============================================================
# 中文姓名生成（按性别分池，避免「丁丽·男」这类不真实数据）
# ============================================================
SURNAMES = list('王李张刘陈杨黄赵吴周徐孙马朱胡郭何高林罗郑梁谢宋唐许韩冯邓曹彭曾肖田董袁潘于蒋蔡余杜叶程苏魏吕丁任沈姚卢姜崔钟谭陆汪范金石廖贾夏韦付方白邹孟熊秦邱江尹薛闫段雷侯龙史陶黎贺顾毛郝龚邵万钱严覃武戴莫孔向汤')
MALE_GIVEN = ['建国','建华','志强','国强','志刚','伟','军','磊','洋','勇','杰','涛','明','超','刚','平','辉','鹏','斌','宇','浩','凯','健','振华','卫东','立新','春生','长海','德福','守义','金山','树林','光明','有才','福生','学军','建军','爱国','永强','海涛','金龙','明辉','少华','立国','洪波','国庆','卫民','瑞祥','宝山','广志','振兴','天宇','浩然','俊杰','嘉伟','子轩','文博','志远','承志','安国','定邦','秉义','怀德','守信','思远','明哲','清和','正阳','旭东','向东','向阳','云龙','凤山','永林','青山','松柏','连生','水生','火生','金生','木森','宗保','宗海','大勇','小虎','铁柱','石头','大力','来福','兴华','富国','富民','治平','安平','永平','太平','悦民']
FEMALE_GIVEN = ['秀英','桂英','玉兰','秀兰','淑珍','桂芳','秀珍','玉珍','兰英','凤英','秀荣','素芬','丽华','丽娟','秀梅','春花','小燕','海燕','晓燕','静','敏','艳','丽','娜','芳','婷','雪','晶','颖','倩','玲','燕','梅','霞','云','慧','洁','莉','萍','红','丹','佳怡','欣怡','雨萱','梦瑶','思琪','梓涵','雅静','若曦','诗涵','慧敏','文静','玉梅','春梅','冬梅','秋菊','翠兰','凤霞','金花','菊花','秀云','秀芳','秀华','淑华','淑英','淑兰','桂兰','桂香','玉华','玉梅','玉凤','玉霞','美玲','美华','美娟','秀娟','晓娟','晓红','晓梅','晓丽','晓霞','海霞','红梅','红霞','雪梅','雪莲','春兰','春风','爱华','爱民','爱莲','慈珍','瑞珍','宝珍','金凤','银凤','巧珍','巧云','惠珍','惠芳','惠兰','春芳','秋霞','冬雪','月娥','嫦娥','月英','桂珍','玉琴','秀琴','凤琴','雅琴','丽琴','彩云','彩霞','丹丹','婷婷','莉莉']

# 60 岁以上老人使用的年代姓名池（1926-1966 年出生）
OLD_MALE_GIVEN = ['建国','建华','志强','国强','志刚','伟','军','磊','勇','杰','涛','明','超','刚','平','辉','斌','振华','卫东','立新','春生','长海','德福','守义','金山','树林','光明','有才','福生','学军','建军','爱国','永强','海涛','金龙','明辉','少华','立国','洪波','国庆','卫民','瑞祥','宝山','广志','振兴','承志','安国','定邦','秉义','怀德','守信','清和','正阳','旭东','向东','向阳','云龙','凤山','永林','青山','松柏','连生','水生','火生','金生','木森','宗保','宗海','大勇','铁柱','石头','大力','来福','兴华','富国','富民','治平','安平','永平','太平','悦民','桂生','春林','秋生','冬生','长顺','长贵','金榜','银山','满仓','丰收','有德','有福','德胜','德明','文山','文彬','秉德','守业','继业','传家','耀祖','光宗','显荣','增福','添寿','延年','鹤鸣','松年','柏年']
OLD_FEMALE_GIVEN = ['秀英','桂英','玉兰','秀兰','淑珍','桂芳','秀珍','玉珍','兰英','凤英','秀荣','素芬','丽华','丽娟','秀梅','春花','淑华','淑英','淑兰','桂兰','桂香','玉华','玉梅','玉凤','玉霞','秀云','秀芳','秀华','慈珍','瑞珍','宝珍','金凤','银凤','巧珍','巧云','惠珍','惠芳','惠兰','春芳','秋霞','月娥','月英','桂珍','玉琴','秀琴','凤琴','雅琴','丽琴','彩云','彩霞','红梅','红霞','雪梅','春兰','爱华','爱莲','翠兰','凤霞','金花','菊花','素珍','素华','素兰','文珍','明珍','德珍','守珍','桂荣','桂珍','玉荣','玉珍','凤珍','秀珍','秀兰','小脚','招娣','来娣','带娣','顺娣','阿娣','小妹','阿妹','二妹','三妹','细妹']

def cn_name(gender, elder=False):
    """按性别生成中文姓名；elder=True 时用 60 岁以上年代姓名池"""
    if elder:
        pool = OLD_MALE_GIVEN if gender == '男' else OLD_FEMALE_GIVEN
    else:
        pool = MALE_GIVEN if gender == '男' else FEMALE_GIVEN
    return random.choice(SURNAMES) + random.choice(pool)


def get_conn():
    return pymysql.connect(**DB_CONFIG)

def batch_insert(conn, sql, data, batch_size=2000):
    cur = conn.cursor()
    for i in range(0, len(data), batch_size):
        cur.executemany(sql, data[i:i+batch_size])
        conn.commit()
    cur.close()

# ============================================================
# 1. 社区信息 (20条)
# ============================================================
def gen_community(conn):
    print("[1/12] 生成社区信息 (20条)...")
    districts = ['东城区', '西城区', '朝阳区', '海淀区', '丰台区']
    names = [
        '阳光社区','和平社区','幸福社区','康乐社区','安居社区',
        '温馨社区','祥和社区','富强社区','民安社区','永安社区',
        '长青社区','福寿社区','慈爱社区','同心社区','惠民社区',
        '春晖社区','德馨社区','仁和社区','新华社区','瑞祥社区'
    ]
    data = []
    for i, name in enumerate(names):
        data.append((name, districts[i % 5], random.randint(200, 400), random.randint(8, 15),
                      round(random.uniform(1.5, 5.0), 2),
                      fake.date_between(start_date='-10y', end_date='-2y')))
    cur = conn.cursor()
    cur.execute("DELETE FROM community_info")
    conn.commit()
    batch_insert(conn, "INSERT INTO community_info (community_name,district,elder_count,staff_count,area,establish_date) VALUES (%s,%s,%s,%s,%s,%s)", data)
    print("  完成")

# ============================================================
# 2. 服务人员 (200条)
# ============================================================
def gen_staff(conn):
    print("[2/12] 生成服务人员 (200条)...")
    categories = ['家政', '医疗', '康复', '心理', '综合']
    levels = ['初级', '中级', '高级']
    statuses = ['在岗', '在岗', '在岗', '在岗', '休假']  # 80%在岗
    data = []
    for _ in range(200):
        gender = random.choice(['男', '女'])
        data.append((cn_name(gender), gender, random.randint(22, 50),
                      random.randint(1, 20), random.choice(categories),
                      random.choice(levels),
                      fake.date_between(start_date='-5y', end_date='-1m'),
                      random.choice(statuses)))
    cur = conn.cursor()
    cur.execute("DELETE FROM staff_info")
    conn.commit()
    batch_insert(conn, "INSERT INTO staff_info (name,gender,age,community_id,service_category,skill_level,hire_date,status) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)", data)
    print("  完成")

# ============================================================
# 3. 老人信息 (5000条)
# ============================================================
def gen_elder(conn):
    print("[3/12] 生成老人信息 (5000条)...")
    health_levels = ['健康', '亚健康', '慢性病', '失能', '半失能']
    health_weights = [30, 30, 25, 5, 10]
    living_statuses = ['独居', '与子女同住', '与配偶同住', '养老院']
    living_weights = [25, 35, 30, 10]
    educations = ['小学', '初中', '高中', '大专', '本科及以上']
    data = []
    for _ in range(5000):
        gender = random.choice(['男', '女'])
        age = random.choices(range(60, 101), weights=[max(1, 100-a) for a in range(60, 101)])[0]
        data.append((cn_name(gender, elder=True), gender, age,
                      random.randint(1, 20),
                      random.choices(health_levels, weights=health_weights)[0],
                      random.choices(living_statuses, weights=living_weights)[0],
                      random.choice(educations),
                      random.choices([0, 1], weights=[15, 85])[0],
                      fake.date_time_between(start_date='-2y', end_date='now')))
    cur = conn.cursor()
    cur.execute("DELETE FROM elder_info")
    conn.commit()
    batch_insert(conn, "INSERT INTO elder_info (name,gender,age,community_id,health_level,living_status,education,has_medical_insurance,register_time) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)", data)
    print("  完成")

# ============================================================
# 4. 健康档案 (5000条)
# ============================================================
def gen_health_record(conn):
    print("[4/12] 生成健康档案 (5000条)...")
    diseases = ['无', '高血压', '糖尿病', '冠心病', '脑卒中', '高血压,糖尿病', '高血压,冠心病']
    disability_types = ['无', '无', '无', '无', '视力', '听力', '肢体']
    disability_levels = ['无', '无', '无', '轻度', '中度', '重度']
    blood_types = ['A', 'B', 'O', 'AB']
    data = []
    for eid in range(1, 5001):
        data.append((eid, random.choice(diseases), random.choice(disability_types),
                      random.choice(disability_levels), random.choice(blood_types),
                      fake.date_time_between(start_date='-1y', end_date='now')))
    cur = conn.cursor()
    cur.execute("DELETE FROM health_record")
    conn.commit()
    batch_insert(conn, "INSERT INTO health_record (elder_id,chronic_disease,disability_type,disability_level,blood_type,update_time) VALUES (%s,%s,%s,%s,%s,%s)", data)
    print("  完成")

# ============================================================
# 5. 服务项目 (30条)
# ============================================================
def gen_service_item(conn):
    print("[5/12] 生成服务项目 (30条)...")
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
    cur = conn.cursor()
    cur.execute("DELETE FROM service_item")
    conn.commit()
    data = [(t, n, p, d, 1) for t, n, p, d in items]
    batch_insert(conn, "INSERT INTO service_item (service_type,item_name,unit_price,duration_estimate,is_active) VALUES (%s,%s,%s,%s,%s)", data)
    print("  完成")

# ============================================================
# 6. 服务工单 (30000条)
# ============================================================
def gen_service_order(conn):
    print("[6/12] 生成服务工单 (30000条)...")
    service_types = ['家政保洁', '送餐服务', '医疗护理', '康复理疗', '心理咨询', '陪伴聊天', '代办跑腿', '紧急救援']
    type_weights = [20, 18, 15, 10, 8, 15, 10, 4]
    statuses = ['待接单', '进行中', '已完成', '已取消', '已评价']
    status_weights = [5, 5, 40, 5, 45]
    # 获取项目ID映射
    cur = conn.cursor(pymysql.cursors.DictCursor)
    cur.execute("SELECT item_id, service_type FROM service_item")
    items_by_type = {}
    for row in cur.fetchall():
        items_by_type.setdefault(row['service_type'], []).append(row['item_id'])
    data = []
    base_date = datetime.datetime(2024, 1, 1)
    for _ in range(30000):
        stype = random.choices(service_types, weights=type_weights)[0]
        item_id = random.choice(items_by_type.get(stype, [1]))
        elder_id = random.randint(1, 5000)
        community_id = random.randint(1, 20)
        staff_id = random.randint(1, 200)
        status = random.choices(statuses, weights=status_weights)[0]
        days_offset = random.randint(0, 730)  # 2年
        hour = random.choices(range(24), weights=[1]*6 + [5]*12 + [3]*4 + [1]*2)[0]
        create_time = base_date + datetime.timedelta(days=days_offset, hours=hour, minutes=random.randint(0, 59))
        start_time = create_time + datetime.timedelta(minutes=random.randint(10, 120)) if status != '待接单' else None
        end_time = start_time + datetime.timedelta(minutes=random.randint(20, 180)) if status in ('已完成', '已评价') else None
        cost = round(random.uniform(15, 200), 2) if status in ('已完成', '已评价') else 0
        data.append((elder_id, community_id, item_id, stype, staff_id, status, cost, create_time, start_time, end_time))
    cur2 = conn.cursor()
    cur2.execute("DELETE FROM service_order")
    conn.commit()
    batch_insert(conn, "INSERT INTO service_order (elder_id,community_id,item_id,service_type,staff_id,order_status,cost,create_time,start_time,end_time) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)", data)
    print("  完成")

# ============================================================
# 7. 服务评价 (20000条)
# ============================================================
def gen_evaluation(conn):
    print("[7/12] 生成服务评价 (20000条)...")
    cur = conn.cursor(pymysql.cursors.DictCursor)
    cur.execute("SELECT order_id, elder_id, staff_id, service_type, end_time FROM service_order WHERE order_status IN ('已完成','已评价') LIMIT 20000")
    orders = cur.fetchall()
    data = []
    for o in orders:
        base = random.choices([3, 4, 5], weights=[10, 30, 60])[0]
        data.append((o['order_id'], o['elder_id'], o['staff_id'], o['service_type'],
                      base,
                      min(5, max(1, base + random.randint(-1, 1))),
                      min(5, max(1, base + random.randint(-1, 1))),
                      min(5, max(1, base + random.randint(-1, 1))),
                      o['end_time'] + datetime.timedelta(minutes=random.randint(5, 1440)) if o['end_time'] else datetime.datetime.now()))
    cur2 = conn.cursor()
    cur2.execute("DELETE FROM service_evaluation")
    conn.commit()
    batch_insert(conn, "INSERT INTO service_evaluation (order_id,elder_id,staff_id,service_type,score,attitude_score,quality_score,timeliness_score,eval_time) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)", data)
    print(f"  完成 ({len(data)}条)")

# ============================================================
# 8. 健康监测 (15000条)
# ============================================================
def gen_health_monitor(conn):
    print("[8/12] 生成健康监测 (15000条)...")
    data = []
    base_date = datetime.datetime(2024, 6, 1)
    for _ in range(15000):
        elder_id = random.randint(1, 5000)
        hr = random.gauss(75, 12)
        sbp = random.gauss(130, 18)
        dbp = random.gauss(80, 10)
        bs = random.gauss(5.5, 1.2)
        temp = random.gauss(36.5, 0.4)
        spo2 = min(100, max(88, int(random.gauss(97, 2))))
        is_abnormal = 1 if (hr < 50 or hr > 100 or sbp > 160 or sbp < 90 or dbp > 100 or bs > 7.8 or bs < 3.0 or temp > 37.5 or spo2 < 93) else 0
        monitor_time = base_date + datetime.timedelta(days=random.randint(0, 600), hours=random.randint(6, 22), minutes=random.randint(0, 59))
        data.append((elder_id, int(hr), int(sbp), int(dbp), round(bs, 1), round(temp, 1), spo2, is_abnormal, monitor_time))
    cur = conn.cursor()
    cur.execute("DELETE FROM health_monitor")
    conn.commit()
    batch_insert(conn, "INSERT INTO health_monitor (elder_id,heart_rate,systolic_bp,diastolic_bp,blood_sugar,body_temperature,spo2,is_abnormal,monitor_time) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)", data)
    print("  完成")

# ============================================================
# 9. 活动信息 (100条)
# ============================================================
def gen_activity_info(conn):
    print("[9/12] 生成活动信息 (100条)...")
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
    data = []
    today = datetime.date.today()
    for _ in range(100):
        atype = random.choice(types)
        aname = random.choice(names_map[atype])
        # 日期按 70% 已办 / 5% 当天 / 25% 待办 分布，状态跟随日期推导
        roll = random.random()
        if roll < 0.05:
            adate = today
        elif roll < 0.30:
            adate = today + datetime.timedelta(days=random.randint(1, 30))
        else:
            adate = fake.date_between(start_date='-2y', end_date='-1d')
        if adate < today:
            status = '已结束'
        elif adate == today:
            status = '进行中'
        else:
            status = '未开始'
        data.append((random.randint(1, 20), atype, aname, random.randint(15, 80),
                      adate,
                      f"{random.randint(8, 14):02d}:00:00",
                      f"{random.randint(15, 18):02d}:00:00",
                      status))
    cur = conn.cursor()
    cur.execute("DELETE FROM activity_info")
    conn.commit()
    batch_insert(conn, "INSERT INTO activity_info (community_id,activity_type,activity_name,max_participants,activity_date,start_time,end_time,status) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)", data)
    print("  完成")

# ============================================================
# 10. 活动参与记录 (8000条)
# ============================================================
def gen_activity_record(conn):
    print("[10/12] 生成活动参与记录 (8000条)...")
    data = []
    for _ in range(8000):
        data.append((random.randint(1, 100), random.randint(1, 5000), random.randint(1, 20),
                      fake.date_time_between(start_date='-2y', end_date='now'),
                      random.randint(30, 180),
                      random.choices([3, 4, 5], weights=[15, 35, 50])[0]))
    cur = conn.cursor()
    cur.execute("DELETE FROM activity_record")
    conn.commit()
    batch_insert(conn, "INSERT INTO activity_record (activity_id,elder_id,community_id,sign_in_time,duration,rating) VALUES (%s,%s,%s,%s,%s,%s)", data)
    print("  完成")

# ============================================================
# 11. 告警记录 (3000条)
# ============================================================
def gen_alert(conn):
    print("[11/12] 生成告警记录 (3000条)...")
    alert_types = ['心率异常', '血压异常', '血糖异常', '体温异常', '血氧异常', '跌倒检测', 'SOS求助']
    levels = ['一般', '严重', '紧急']
    level_weights = [50, 35, 15]
    handle_statuses = ['待处理', '处理中', '已处理', '已忽略']
    handle_weights = [10, 5, 75, 10]
    data = []
    for _ in range(3000):
        atime = fake.date_time_between(start_date='-2y', end_date='now')
        hs = random.choices(handle_statuses, weights=handle_weights)[0]
        htime = atime + datetime.timedelta(minutes=random.randint(5, 240)) if hs in ('已处理', '已忽略') else None
        data.append((random.randint(1, 5000), random.randint(1, 20),
                      random.choice(alert_types),
                      random.choices(levels, weights=level_weights)[0],
                      hs, atime, htime))
    cur = conn.cursor()
    cur.execute("DELETE FROM alert_record")
    conn.commit()
    batch_insert(conn, "INSERT INTO alert_record (elder_id,community_id,alert_type,alert_level,handle_status,alert_time,handle_time) VALUES (%s,%s,%s,%s,%s,%s,%s)", data)
    print("  完成")

# ============================================================
# 12. 费用结算 (20000条)
# ============================================================
def gen_cost(conn):
    print("[12/12] 生成费用结算 (20000条)...")
    cur = conn.cursor(pymysql.cursors.DictCursor)
    cur.execute("SELECT order_id, elder_id, community_id, service_type, cost, end_time FROM service_order WHERE order_status IN ('已完成','已评价') AND cost > 0 LIMIT 20000")
    orders = cur.fetchall()
    pay_methods = ['现金', '微信', '支付宝', '银行卡', '医保卡']
    pay_weights = [10, 35, 25, 15, 15]
    data = []
    for o in orders:
        total = o['cost']
        subsidy = round(total * random.uniform(0.1, 0.3), 2)
        insurance = round(total * random.uniform(0, 0.2), 2)
        self_pay = round(total - subsidy - insurance, 2)
        if self_pay < 0:
            self_pay = 0
        ptime = o['end_time'] + datetime.timedelta(hours=random.randint(0, 48)) if o['end_time'] else datetime.datetime.now()
        data.append((o['order_id'], o['elder_id'], o['community_id'], o['service_type'],
                      total, subsidy, insurance, self_pay,
                      random.choices(pay_methods, weights=pay_weights)[0],
                      random.choices(['已支付', '已支付', '已支付', '待支付'], weights=[85, 5, 5, 5])[0],
                      ptime, ptime))
    cur2 = conn.cursor()
    cur2.execute("DELETE FROM cost_record")
    conn.commit()
    batch_insert(conn, "INSERT INTO cost_record (order_id,elder_id,community_id,service_type,total_cost,subsidy_amount,insurance_amount,self_pay_amount,pay_method,pay_status,pay_time,create_time) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)", data)
    print(f"  完成 ({len(data)}条)")

# ============================================================
# 更新管理员密码 (正确的哈希)
# ============================================================
def fix_admin_password(conn):
    print("更新管理员密码...")
    from werkzeug.security import generate_password_hash
    hashed = generate_password_hash('admin123')
    cur = conn.cursor()
    cur.execute("UPDATE sys_user SET password=%s WHERE username='admin'", (hashed,))
    conn.commit()
    print("  admin/admin123 已就绪")

# ============================================================
# 主入口
# ============================================================
if __name__ == '__main__':
    print("=" * 50)
    print("社区养老服务数据分析系统 — 数据生成")
    print("=" * 50)
    conn = get_conn()
    try:
        gen_community(conn)
        gen_staff(conn)
        gen_elder(conn)
        gen_health_record(conn)
        gen_service_item(conn)
        gen_service_order(conn)
        gen_evaluation(conn)
        gen_health_monitor(conn)
        gen_activity_info(conn)
        gen_activity_record(conn)
        gen_alert(conn)
        gen_cost(conn)
        fix_admin_password(conn)
        # 统计总量
        cur = conn.cursor()
        tables = ['community_info','elder_info','staff_info','service_item','service_order',
                   'service_evaluation','health_record','health_monitor','activity_info',
                   'activity_record','alert_record','cost_record']
        total = 0
        print("\n数据量汇总:")
        for t in tables:
            cur.execute(f"SELECT COUNT(*) FROM {t}")
            cnt = cur.fetchone()[0]
            total += cnt
            print(f"  {t}: {cnt:,} 条")
        print(f"\n总计: {total:,} 条")
        print("=" * 50)
        print("数据生成完成!")
    finally:
        conn.close()
