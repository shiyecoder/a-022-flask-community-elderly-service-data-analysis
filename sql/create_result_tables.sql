-- ============================================================
-- 社区养老服务数据分析系统 — Spark 分析结果表
-- 兼容 MariaDB 5.5
-- ============================================================

USE elder_care;

-- ============================================================
-- 离线分析结果表 (L1 - L9)
-- ============================================================

DROP TABLE IF EXISTS `spark_l1_community_elder`;
CREATE TABLE `spark_l1_community_elder` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `community_name` VARCHAR(100),
    `elder_count` INT DEFAULT 0,
    `ratio` FLOAT DEFAULT 0 COMMENT '占比百分数',
    `update_time` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='L1-各社区老人数量分布';

DROP TABLE IF EXISTS `spark_l2_age_health`;
CREATE TABLE `spark_l2_age_health` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `age_group` VARCHAR(20),
    `health_level` VARCHAR(20),
    `count` INT DEFAULT 0,
    `update_time` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='L2-老人年龄段与健康分布';

DROP TABLE IF EXISTS `spark_l3_service_type`;
CREATE TABLE `spark_l3_service_type` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `service_type` VARCHAR(50),
    `order_count` INT DEFAULT 0,
    `ratio` FLOAT DEFAULT 0,
    `update_time` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='L3-各类服务工单量统计';

DROP TABLE IF EXISTS `spark_l4_monthly_trend`;
CREATE TABLE `spark_l4_monthly_trend` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `month` VARCHAR(10),
    `service_type` VARCHAR(50),
    `order_count` INT DEFAULT 0,
    `update_time` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='L4-月度工单趋势';

DROP TABLE IF EXISTS `spark_l5_satisfaction`;
CREATE TABLE `spark_l5_satisfaction` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `service_type` VARCHAR(50),
    `avg_score` FLOAT DEFAULT 0,
    `avg_attitude` FLOAT DEFAULT 0,
    `avg_quality` FLOAT DEFAULT 0,
    `avg_timeliness` FLOAT DEFAULT 0,
    `update_time` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='L5-服务满意度多维分析';

DROP TABLE IF EXISTS `spark_l6_activity`;
CREATE TABLE `spark_l6_activity` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `activity_type` VARCHAR(50),
    `participants` INT DEFAULT 0,
    `avg_duration` FLOAT DEFAULT 0,
    `avg_rating` FLOAT DEFAULT 0,
    `update_time` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='L6-活动参与度分析';

DROP TABLE IF EXISTS `spark_l7_living_service`;
CREATE TABLE `spark_l7_living_service` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `living_status` VARCHAR(20),
    `service_type` VARCHAR(50),
    `order_count` INT DEFAULT 0,
    `update_time` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='L7-居住状态与服务需求关联';

DROP TABLE IF EXISTS `spark_l8_cost`;
CREATE TABLE `spark_l8_cost` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `community_name` VARCHAR(100),
    `total_cost` FLOAT DEFAULT 0,
    `subsidy_amount` FLOAT DEFAULT 0,
    `insurance_amount` FLOAT DEFAULT 0,
    `self_pay_amount` FLOAT DEFAULT 0,
    `update_time` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='L8-费用结算统计';

DROP TABLE IF EXISTS `spark_l8_pay_method`;
CREATE TABLE `spark_l8_pay_method` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `pay_method` VARCHAR(20),
    `count` INT DEFAULT 0,
    `update_time` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='L8-支付方式分布';

DROP TABLE IF EXISTS `spark_l9_staff_perf`;
CREATE TABLE `spark_l9_staff_perf` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `staff_name` VARCHAR(50),
    `service_category` VARCHAR(50),
    `skill_level` VARCHAR(20),
    `order_count` INT DEFAULT 0,
    `completed_count` INT DEFAULT 0,
    `avg_score` FLOAT DEFAULT 0,
    `update_time` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='L9-服务人员绩效排行';

-- ============================================================
-- 实时分析结果表 (R1 - R6)
-- ============================================================

DROP TABLE IF EXISTS `spark_r1_order_status`;
CREATE TABLE `spark_r1_order_status` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `order_status` VARCHAR(20),
    `count` INT DEFAULT 0,
    `update_time` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='R1-实时工单状态';

DROP TABLE IF EXISTS `spark_r2_alert_list`;
CREATE TABLE `spark_r2_alert_list` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `elder_name` VARCHAR(50),
    `community_name` VARCHAR(100),
    `alert_type` VARCHAR(50),
    `alert_level` VARCHAR(20),
    `alert_time` DATETIME,
    `update_time` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='R2-实时告警列表';

DROP TABLE IF EXISTS `spark_r3_community_heat`;
CREATE TABLE `spark_r3_community_heat` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `community_name` VARCHAR(100),
    `order_count` INT DEFAULT 0,
    `update_time` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='R3-社区实时服务热度';

DROP TABLE IF EXISTS `spark_r4_alert_level`;
CREATE TABLE `spark_r4_alert_level` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `alert_level` VARCHAR(20),
    `count` INT DEFAULT 0,
    `update_time` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='R4-实时告警级别分布';

DROP TABLE IF EXISTS `spark_r5_staff_workload`;
CREATE TABLE `spark_r5_staff_workload` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `staff_name` VARCHAR(50),
    `order_count` INT DEFAULT 0,
    `completed_count` INT DEFAULT 0,
    `update_time` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='R5-人员实时工作量';

DROP TABLE IF EXISTS `spark_r6_service_dist`;
CREATE TABLE `spark_r6_service_dist` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `service_type` VARCHAR(50),
    `count` INT DEFAULT 0,
    `update_time` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='R6-实时服务类型分布';

-- ============================================================
-- 预测分析结果表 (P1 - P4)
-- ============================================================

DROP TABLE IF EXISTS `spark_p1_demand_pred`;
CREATE TABLE `spark_p1_demand_pred` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `month` VARCHAR(10),
    `actual_count` INT COMMENT '实际工单数',
    `predicted_count` INT COMMENT '预测工单数',
    `is_forecast` TINYINT DEFAULT 0 COMMENT '0=历史,1=预测',
    `update_time` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='P1-服务需求量预测';

DROP TABLE IF EXISTS `spark_p2_health_risk`;
CREATE TABLE `spark_p2_health_risk` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `risk_level` VARCHAR(20),
    `count` INT DEFAULT 0,
    `update_time` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='P2-健康风险预测';

DROP TABLE IF EXISTS `spark_p2_health_risk_detail`;
CREATE TABLE `spark_p2_health_risk_detail` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `elder_id` INT,
    `elder_name` VARCHAR(50),
    `age` INT,
    `risk_score` FLOAT,
    `risk_level` VARCHAR(20),
    `update_time` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='P2-高风险老人详情';

DROP TABLE IF EXISTS `spark_p3_satisfaction_pred`;
CREATE TABLE `spark_p3_satisfaction_pred` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `month` VARCHAR(10),
    `actual_score` FLOAT,
    `predicted_score` FLOAT,
    `is_forecast` TINYINT DEFAULT 0,
    `update_time` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='P3-满意度趋势预测';

DROP TABLE IF EXISTS `spark_p4_peak_period`;
CREATE TABLE `spark_p4_peak_period` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `hour` INT,
    `actual_count` INT,
    `predicted_count` INT,
    `is_peak` TINYINT DEFAULT 0,
    `update_time` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='P4-高峰时段预测';

DROP TABLE IF EXISTS `spark_model_metrics`;
CREATE TABLE `spark_model_metrics` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `model_name` VARCHAR(50),
    `algorithm` VARCHAR(50),
    `metric_name` VARCHAR(50),
    `metric_value` FLOAT,
    `update_time` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='模型评估指标';
