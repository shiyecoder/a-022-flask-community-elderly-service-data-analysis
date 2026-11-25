-- ============================================================
-- 社区养老服务数据分析系统 — 数据库建表脚本
-- 兼容 MariaDB 5.5 (每表仅一个 TIMESTAMP DEFAULT CURRENT_TIMESTAMP)
-- ============================================================

CREATE DATABASE IF NOT EXISTS elder_care DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE elder_care;

-- ============================================================
-- 用户表（系统登录用）
-- ============================================================
DROP TABLE IF EXISTS `sys_user`;
CREATE TABLE `sys_user` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `username` VARCHAR(50) NOT NULL UNIQUE COMMENT '用户名',
    `password` VARCHAR(200) NOT NULL COMMENT '密码(哈希)',
    `nickname` VARCHAR(50) DEFAULT '' COMMENT '昵称',
    `avatar` VARCHAR(500) DEFAULT '' COMMENT '头像路径',
    `role` VARCHAR(20) DEFAULT 'user' COMMENT '角色(admin/user)',
    `status` TINYINT DEFAULT 1 COMMENT '状态(0禁用/1启用)',
    `create_time` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
    `update_time` DATETIME
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='系统用户表';

-- 插入默认管理员 密码: admin123
INSERT INTO `sys_user` (`username`, `password`, `nickname`, `role`) VALUES
('admin', 'pbkdf2:sha256:260000$RzOGNIB2AhK6LgfA$db3c707902c2f9018eb5008a87d975be40ce75bb8e2befb9473ad4aeb535ec4d', '管理员', 'admin');

-- ============================================================
-- 表1: 社区信息表
-- ============================================================
DROP TABLE IF EXISTS `community_info`;
CREATE TABLE `community_info` (
    `community_id` INT AUTO_INCREMENT PRIMARY KEY,
    `community_name` VARCHAR(100) NOT NULL COMMENT '社区名称',
    `district` VARCHAR(50) NOT NULL COMMENT '所属区域',
    `elder_count` INT DEFAULT 0 COMMENT '登记老人数量',
    `staff_count` INT DEFAULT 0 COMMENT '工作人员数量',
    `area` FLOAT DEFAULT 0 COMMENT '服务面积(km²)',
    `establish_date` DATE COMMENT '成立日期'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='社区信息表';

-- ============================================================
-- 表2: 老人信息表
-- ============================================================
DROP TABLE IF EXISTS `elder_info`;
CREATE TABLE `elder_info` (
    `elder_id` INT AUTO_INCREMENT PRIMARY KEY,
    `name` VARCHAR(50) NOT NULL COMMENT '姓名',
    `gender` VARCHAR(10) NOT NULL COMMENT '性别',
    `age` INT NOT NULL COMMENT '年龄',
    `community_id` INT COMMENT '所属社区ID',
    `health_level` VARCHAR(20) COMMENT '健康等级',
    `living_status` VARCHAR(20) COMMENT '居住状态',
    `education` VARCHAR(20) COMMENT '学历',
    `has_medical_insurance` TINYINT DEFAULT 1 COMMENT '是否有医保(0否/1是)',
    `register_time` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP COMMENT '登记时间',
    INDEX `idx_community` (`community_id`),
    INDEX `idx_health` (`health_level`),
    INDEX `idx_living` (`living_status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='老人信息表';

-- ============================================================
-- 表3: 服务人员表
-- ============================================================
DROP TABLE IF EXISTS `staff_info`;
CREATE TABLE `staff_info` (
    `staff_id` INT AUTO_INCREMENT PRIMARY KEY,
    `name` VARCHAR(50) NOT NULL COMMENT '姓名',
    `gender` VARCHAR(10) NOT NULL COMMENT '性别',
    `age` INT NOT NULL COMMENT '年龄',
    `community_id` INT COMMENT '所属社区ID',
    `service_category` VARCHAR(50) COMMENT '服务类别',
    `skill_level` VARCHAR(20) COMMENT '技能等级',
    `hire_date` DATE COMMENT '入职日期',
    `status` VARCHAR(10) DEFAULT '在岗' COMMENT '状态',
    INDEX `idx_community` (`community_id`),
    INDEX `idx_category` (`service_category`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='服务人员表';

-- ============================================================
-- 表4: 服务项目表
-- ============================================================
DROP TABLE IF EXISTS `service_item`;
CREATE TABLE `service_item` (
    `item_id` INT AUTO_INCREMENT PRIMARY KEY,
    `service_type` VARCHAR(50) NOT NULL COMMENT '服务大类',
    `item_name` VARCHAR(100) NOT NULL COMMENT '项目名称',
    `unit_price` FLOAT DEFAULT 0 COMMENT '单价(元)',
    `duration_estimate` INT DEFAULT 60 COMMENT '预估时长(分钟)',
    `is_active` TINYINT DEFAULT 1 COMMENT '是否上架(0下架/1上架)'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='服务项目表';

-- ============================================================
-- 表5: 服务工单表
-- ============================================================
DROP TABLE IF EXISTS `service_order`;
CREATE TABLE `service_order` (
    `order_id` INT AUTO_INCREMENT PRIMARY KEY,
    `elder_id` INT NOT NULL COMMENT '老人ID',
    `community_id` INT NOT NULL COMMENT '社区ID',
    `item_id` INT COMMENT '服务项目ID',
    `service_type` VARCHAR(50) NOT NULL COMMENT '服务大类',
    `staff_id` INT COMMENT '服务人员ID',
    `order_status` VARCHAR(20) DEFAULT '待接单' COMMENT '工单状态',
    `cost` FLOAT DEFAULT 0 COMMENT '实际费用(元)',
    `create_time` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `start_time` DATETIME COMMENT '开始服务时间',
    `end_time` DATETIME COMMENT '结束服务时间',
    INDEX `idx_elder` (`elder_id`),
    INDEX `idx_community` (`community_id`),
    INDEX `idx_staff` (`staff_id`),
    INDEX `idx_status` (`order_status`),
    INDEX `idx_service_type` (`service_type`),
    INDEX `idx_create_time` (`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='服务工单表';

-- ============================================================
-- 表6: 服务评价表
-- ============================================================
DROP TABLE IF EXISTS `service_evaluation`;
CREATE TABLE `service_evaluation` (
    `eval_id` INT AUTO_INCREMENT PRIMARY KEY,
    `order_id` INT NOT NULL COMMENT '工单ID',
    `elder_id` INT NOT NULL COMMENT '老人ID',
    `staff_id` INT COMMENT '服务人员ID',
    `service_type` VARCHAR(50) COMMENT '服务大类',
    `score` INT DEFAULT 5 COMMENT '综合评分(1-5)',
    `attitude_score` INT DEFAULT 5 COMMENT '态度评分(1-5)',
    `quality_score` INT DEFAULT 5 COMMENT '质量评分(1-5)',
    `timeliness_score` INT DEFAULT 5 COMMENT '时效评分(1-5)',
    `eval_time` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP COMMENT '评价时间',
    INDEX `idx_order` (`order_id`),
    INDEX `idx_staff` (`staff_id`),
    INDEX `idx_service_type` (`service_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='服务评价表';

-- ============================================================
-- 表7: 健康档案表
-- ============================================================
DROP TABLE IF EXISTS `health_record`;
CREATE TABLE `health_record` (
    `record_id` INT AUTO_INCREMENT PRIMARY KEY,
    `elder_id` INT NOT NULL UNIQUE COMMENT '老人ID',
    `chronic_disease` VARCHAR(200) DEFAULT '无' COMMENT '慢性病',
    `disability_type` VARCHAR(50) DEFAULT '无' COMMENT '残障类型',
    `disability_level` VARCHAR(20) DEFAULT '无' COMMENT '残障等级',
    `blood_type` VARCHAR(10) DEFAULT 'A' COMMENT '血型',
    `update_time` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_elder` (`elder_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='健康档案表';

-- ============================================================
-- 表8: 健康监测数据表
-- ============================================================
DROP TABLE IF EXISTS `health_monitor`;
CREATE TABLE `health_monitor` (
    `monitor_id` INT AUTO_INCREMENT PRIMARY KEY,
    `elder_id` INT NOT NULL COMMENT '老人ID',
    `heart_rate` INT COMMENT '心率(次/分)',
    `systolic_bp` INT COMMENT '收缩压(mmHg)',
    `diastolic_bp` INT COMMENT '舒张压(mmHg)',
    `blood_sugar` FLOAT COMMENT '血糖(mmol/L)',
    `body_temperature` FLOAT COMMENT '体温(℃)',
    `spo2` INT COMMENT '血氧饱和度(%)',
    `is_abnormal` TINYINT DEFAULT 0 COMMENT '是否异常(0正常/1异常)',
    `monitor_time` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP COMMENT '监测时间',
    INDEX `idx_elder` (`elder_id`),
    INDEX `idx_abnormal` (`is_abnormal`),
    INDEX `idx_time` (`monitor_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='健康监测数据表';

-- ============================================================
-- 表9: 活动信息表
-- ============================================================
DROP TABLE IF EXISTS `activity_info`;
CREATE TABLE `activity_info` (
    `activity_id` INT AUTO_INCREMENT PRIMARY KEY,
    `community_id` INT NOT NULL COMMENT '社区ID',
    `activity_type` VARCHAR(50) NOT NULL COMMENT '活动类型',
    `activity_name` VARCHAR(100) NOT NULL COMMENT '活动名称',
    `max_participants` INT DEFAULT 50 COMMENT '最大参与人数',
    `activity_date` DATE COMMENT '活动日期',
    `start_time` TIME COMMENT '开始时间',
    `end_time` TIME COMMENT '结束时间',
    `status` VARCHAR(20) DEFAULT '未开始' COMMENT '状态',
    INDEX `idx_community` (`community_id`),
    INDEX `idx_type` (`activity_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='活动信息表';

-- ============================================================
-- 表10: 活动参与记录表
-- ============================================================
DROP TABLE IF EXISTS `activity_record`;
CREATE TABLE `activity_record` (
    `record_id` INT AUTO_INCREMENT PRIMARY KEY,
    `activity_id` INT NOT NULL COMMENT '活动ID',
    `elder_id` INT NOT NULL COMMENT '老人ID',
    `community_id` INT NOT NULL COMMENT '社区ID',
    `sign_in_time` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP COMMENT '签到时间',
    `duration` INT DEFAULT 0 COMMENT '参与时长(分钟)',
    `rating` INT DEFAULT 5 COMMENT '活动评分(1-5)',
    INDEX `idx_activity` (`activity_id`),
    INDEX `idx_elder` (`elder_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='活动参与记录表';

-- ============================================================
-- 表11: 告警记录表
-- ============================================================
DROP TABLE IF EXISTS `alert_record`;
CREATE TABLE `alert_record` (
    `alert_id` INT AUTO_INCREMENT PRIMARY KEY,
    `elder_id` INT NOT NULL COMMENT '老人ID',
    `community_id` INT NOT NULL COMMENT '社区ID',
    `alert_type` VARCHAR(50) NOT NULL COMMENT '告警类型',
    `alert_level` VARCHAR(20) DEFAULT '一般' COMMENT '告警级别',
    `handle_status` VARCHAR(20) DEFAULT '待处理' COMMENT '处理状态',
    `alert_time` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP COMMENT '告警时间',
    `handle_time` DATETIME COMMENT '处理完成时间',
    INDEX `idx_elder` (`elder_id`),
    INDEX `idx_level` (`alert_level`),
    INDEX `idx_status` (`handle_status`),
    INDEX `idx_time` (`alert_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='告警记录表';

-- ============================================================
-- 表12: 费用结算表
-- ============================================================
DROP TABLE IF EXISTS `cost_record`;
CREATE TABLE `cost_record` (
    `cost_id` INT AUTO_INCREMENT PRIMARY KEY,
    `order_id` INT NOT NULL COMMENT '工单ID',
    `elder_id` INT NOT NULL COMMENT '老人ID',
    `community_id` INT NOT NULL COMMENT '社区ID',
    `service_type` VARCHAR(50) COMMENT '服务大类',
    `total_cost` FLOAT DEFAULT 0 COMMENT '总费用(元)',
    `subsidy_amount` FLOAT DEFAULT 0 COMMENT '政府补贴(元)',
    `insurance_amount` FLOAT DEFAULT 0 COMMENT '医保报销(元)',
    `self_pay_amount` FLOAT DEFAULT 0 COMMENT '自付金额(元)',
    `pay_method` VARCHAR(20) DEFAULT '微信' COMMENT '支付方式',
    `pay_status` VARCHAR(20) DEFAULT '已支付' COMMENT '支付状态',
    `pay_time` DATETIME COMMENT '支付时间',
    `create_time` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX `idx_order` (`order_id`),
    INDEX `idx_elder` (`elder_id`),
    INDEX `idx_community` (`community_id`),
    INDEX `idx_service_type` (`service_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='费用结算表';

-- ============================================================
-- 图片回填（用户头像，静态头像文件位于 backend/uploads/avatar/）
-- 本段可重复执行，重跑不会产生重复数据
-- ============================================================
UPDATE `sys_user` SET `avatar`='/api/uploads/avatar/admin.jpg' WHERE `username`='admin';

INSERT INTO `sys_user` (`username`,`password`,`nickname`,`avatar`,`role`,`status`) VALUES
('user01', 'pbkdf2:sha256:260000$5vpbj2zsVu2z8IDI$53f481adfd9d15ca10b80b2418921d226c30576a66fce8ab578f9eaa73ffa897', '王秀兰', '/api/uploads/avatar/user01.jpg', 'user', 1),
('user02', 'pbkdf2:sha256:260000$5vpbj2zsVu2z8IDI$53f481adfd9d15ca10b80b2418921d226c30576a66fce8ab578f9eaa73ffa897', '李国强', '/api/uploads/avatar/user02.jpg', 'user', 1)
ON DUPLICATE KEY UPDATE `avatar`=VALUES(`avatar`), `nickname`=VALUES(`nickname`);
