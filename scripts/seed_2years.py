"""
scripts/seed_2years.py
──────────────────────
Script seed dữ liệu THẬT trong vòng 2 năm (06/2024 → 06/2026).
Bao gồm:
  - 80 hội viên, nhiều hội viên gia hạn/nâng cấp gói
  - Hóa đơn lịch sử trải đều 2 năm
  - CheckIn thực tế theo giờ cao điểm
  - TrainerAttendance + TrainerSalaries đủ 24 tháng
  - Classes kỳ cũ (COMPLETED) + hiện tại (ACTIVE)
  - Events quá khứ (COMPLETED) + sắp diễn ra (UPCOMING)

Chạy:  python scripts/seed_2years.py
"""
import sys
import os
import random
import uuid
from datetime import date, datetime, timedelta
from dateutil.relativedelta import relativedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dotenv import load_dotenv
load_dotenv()

import mysql.connector
import bcrypt

# ─── Config ──────────────────────────────────────────────────────────────────
DB_CONFIG = {
    'host':              os.environ.get('DB_HOST', 'localhost'),
    'user':              os.environ.get('DB_USER', 'root'),
    'password':          os.environ.get('DB_PASSWORD', ''),
    'connection_timeout': 120,
}
DB_NAME = os.environ.get('DB_NAME', 'sports_club_db')

TODAY        = date(2026, 6, 3)
START_DATE   = date(2024, 6, 1)   # 2 năm trước

random.seed(42)   # để kết quả ổn định

# ─── Helpers ─────────────────────────────────────────────────────────────────
def hash_pw(pw):
    return bcrypt.hashpw(pw.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def rand_date(start: date, end: date) -> date:
    delta = (end - start).days
    return start + timedelta(days=random.randint(0, max(delta, 0)))

def rand_time_peak():
    """Giờ check-in thực tế: sáng 5h-9h hoặc chiều 16h-21h"""
    if random.random() < 0.45:
        h = random.randint(5, 8)
        m = random.randint(0, 59)
    else:
        h = random.randint(16, 20)
        m = random.randint(0, 59)
    return h, m

# ─── Master data ─────────────────────────────────────────────────────────────
first_names = ["Nguyễn","Trần","Lê","Phạm","Hoàng","Huỳnh","Phan","Vũ","Võ","Đặng","Bùi","Đỗ","Hồ","Ngô","Dương","Lý"]
mid_m       = ["Văn","Hữu","Thái","Minh","Đức","Hoàng","Quang","Đình","Tuấn","Thành","Gia","Hải","Trọng","Công","Bá"]
mid_f       = ["Thị","Ngọc","Thu","Phương","Thanh","Bích","Hồng","Mai","Kiều","Diễm","Kim","Bảo","Mỹ","Thùy"]
last_m      = ["An","Bảo","Cường","Dũng","Đạt","Hùng","Hải","Khang","Khoa","Long","Nam","Phong","Phúc","Quân","Sơn","Tài","Thắng","Thiên","Trung","Tuấn","Việt","Vinh","Khánh","Kiên","Lâm","Nhân"]
last_f      = ["Anh","Chi","Châu","Dung","Hà","Hằng","Hoa","Huyền","Linh","Lan","Mai","Ngân","Nhung","Oanh","Quyên","Tâm","Thảo","Trang","Uyên","Vy","Yến","My","Ngọc","Thư"]
cities      = ["Hà Nội","TP.HCM","Đà Nẵng","Hải Phòng","Cần Thơ","Huế","Nha Trang","Biên Hòa","Vũng Tàu","Quy Nhơn"]

def gen_name(gender):
    f = random.choice(first_names)
    if gender == 'Nam':
        return f"{f} {random.choice(mid_m)} {random.choice(last_m)}"
    return f"{f} {random.choice(mid_f)} {random.choice(last_f)}"

def gen_phone():
    prefix = random.choice(['090','091','093','094','096','097','098','099','070','079','077','076','078'])
    return prefix + str(random.randint(1000000, 9999999))

# ─── Static data ─────────────────────────────────────────────────────────────
PTS = [
    ('PT001','hlv_pt001','Trần Thế Anh','Nam','Gym & Thể hình'),
    ('PT002','hlv_pt002','Lê Thu Thủy','Nữ','Yoga & Pilates'),
    ('PT003','hlv_pt003','Nguyễn Hoàng Khang','Nam','Boxing & Võ thuật'),
    ('PT004','hlv_pt004','Phạm Ngọc Trâm','Nữ','Zumba & Aerobic'),
    ('PT005','hlv_pt005','Bùi Quốc Đạt','Nam','Bơi lội & Thể lực'),
]

SPORTS = [
    ('SP001','Yoga','Rèn luyện sự dẻo dai và tĩnh tâm, cải thiện hơi thở'),
    ('SP002','Gym','Khu vực tập luyện tạ tự do và máy hiện đại'),
    ('SP003','Boxing','Sàn đấu võ thuật, bao cát, dây nhảy chuyên nghiệp'),
    ('SP004','Zumba','Phòng tập nhảy hiện đại với âm nhạc Latin sôi động'),
    ('SP005','Bơi lội','Khu vực hồ bơi chuẩn Olympic 50m'),
    ('SP006','Cầu lông','Sân tập và thi đấu cầu lông tiêu chuẩn quốc tế'),
]

FACILITIES = [
    ('FAC001','Phòng Yoga ZEN 1','Tầng 2 - Khu A',25,'SP001'),
    ('FAC002','Phòng Yoga ZEN 2','Tầng 2 - Khu B',20,'SP001'),
    ('FAC003','Phòng Tạ Free-Weight','Tầng 1 - Khu A',50,'SP002'),
    ('FAC004','Phòng Máy Cardio','Tầng 1 - Khu B',40,'SP002'),
    ('FAC005','Sàn Boxing Tiêu chuẩn','Tầng 3 - Khu A',15,'SP003'),
    ('FAC006','Phòng Studio Nhảy','Tầng 3 - Khu B',40,'SP004'),
    ('FAC007','Hồ Bơi Vô Cực','Tầng thượng',100,'SP005'),
    ('FAC008','Sân Cầu Lông Số 1','Tầng 4',16,'SP006'),
    ('FAC009','Sân Cầu Lông Số 2','Tầng 4',16,'SP006'),
]

# (id, name, type, price, description, durationMonths)
PLANS = {
    'PLN001': ('PLN001','Gói Classic 1 Tháng','MEMBERSHIP',600000,'Tập luyện tự do tất cả dịch vụ cơ bản trong 30 ngày',1),
    'PLN002': ('PLN002','Gói Premium 3 Tháng','MEMBERSHIP',1500000,'Tập tự do + Tặng 1 buổi PT + Dùng khăn miễn phí',3),
    'PLN003': ('PLN003','Gói VIP 1 Năm','MEMBERSHIP',5000000,'Tập tự do + Full dịch vụ (Khăn, nước, xông hơi, locker)',12),
    'PLN004': ('PLN004','Gói PT Định Hình (10 Buổi)','PT',3500000,'Gói tập 1 kèm 1 chuyên sâu cải thiện vóc dáng',2),
    'PLN005': ('PLN005','Gói Premium 6 Tháng','MEMBERSHIP',2800000,'Tập tự do 6 tháng + 2 buổi PT + Khăn + Tủ đồ riêng',6),
}

# ─── Classes (kỳ cũ COMPLETED + kỳ mới ACTIVE) ───────────────────────────────
CLASSES = [
    # Kỳ 1: 2024-06 → 2024-12 (COMPLETED)
    ('CLS_H01','Yoga Buổi Sáng Kỳ 1','PT002','SP001','FAC001','06:00 - 07:30','Thứ 2,Thứ 4,Thứ 6',25,0,'COMPLETED','2024-06-01','2024-11-30'),
    ('CLS_H02','Gym Cơ Bản Kỳ 1','PT001','SP002','FAC003','07:00 - 08:30','Thứ 3,Thứ 5,Thứ 7',20,0,'COMPLETED','2024-06-01','2024-11-30'),
    ('CLS_H03','Boxing Nhập Môn Kỳ 1','PT003','SP003','FAC005','19:00 - 20:30','Thứ 2,Thứ 4,Thứ 6',15,0,'COMPLETED','2024-06-15','2024-12-15'),
    ('CLS_H04','Zumba Kỳ Hè 2024','PT004','SP004','FAC006','17:30 - 18:30','Thứ 3,Thứ 5,Thứ 7',40,0,'COMPLETED','2024-07-01','2024-09-30'),
    ('CLS_H05','Bơi Lội Cơ Bản Kỳ 1','PT005','SP005','FAC007','08:00 - 09:30','Thứ 7,Chủ nhật',10,500000,'COMPLETED','2024-06-01','2024-08-31'),
    # Kỳ 2: 2025-01 → 2025-06 (COMPLETED)
    ('CLS_H06','Yoga Thiền Định Kỳ 2','PT002','SP001','FAC001','06:00 - 07:30','Thứ 2,Thứ 4,Thứ 6',25,0,'COMPLETED','2025-01-06','2025-06-30'),
    ('CLS_H07','Gym Nâng Cao Kỳ 2','PT001','SP002','FAC003','07:00 - 08:30','Thứ 3,Thứ 5,Thứ 7',20,0,'COMPLETED','2025-01-06','2025-06-30'),
    ('CLS_H08','Boxing Đối Kháng Kỳ 2','PT003','SP003','FAC005','19:00 - 20:30','Thứ 2,Thứ 4,Thứ 6',15,0,'COMPLETED','2025-01-06','2025-06-30'),
    ('CLS_H09','Zumba Đốt Mỡ Kỳ 2','PT004','SP004','FAC006','17:30 - 18:30','Thứ 3,Thứ 5,Thứ 7',40,0,'COMPLETED','2025-01-06','2025-06-30'),
    ('CLS_H10','Bơi Lội Nâng Cao Kỳ 2','PT005','SP005','FAC007','08:00 - 09:30','Thứ 7,Chủ nhật',10,500000,'COMPLETED','2025-01-06','2025-06-30'),
    # Kỳ 3: 2025-07 → 2025-12 (COMPLETED)
    ('CLS_H11','Yoga Cân Bằng Kỳ 3','PT002','SP001','FAC002','18:00 - 19:30','Thứ 2,Thứ 4,Thứ 6',20,0,'COMPLETED','2025-07-07','2025-12-31'),
    ('CLS_H12','Gym Thể Hình Kỳ 3','PT001','SP002','FAC004','16:00 - 17:30','Thứ 2,Thứ 4,Thứ 6',40,0,'COMPLETED','2025-07-07','2025-12-31'),
    ('CLS_H13','Boxing Thể Lực Kỳ 3','PT003','SP003','FAC005','19:00 - 20:30','Thứ 3,Thứ 5,Thứ 7',15,0,'COMPLETED','2025-07-07','2025-12-31'),
    ('CLS_H14','Zumba Cộng Đồng Kỳ 3','PT004','SP004','FAC006','17:30 - 18:30','Thứ 2,Thứ 4,Thứ 6',40,0,'COMPLETED','2025-07-07','2025-12-31'),
    ('CLS_H15','Bơi Lội Sải Kỳ 3','PT005','SP005','FAC007','08:00 - 09:30','Chủ nhật',10,500000,'COMPLETED','2025-07-07','2025-12-31'),
    # Kỳ 4: 2026-01 → nay (ACTIVE)
    ('CLS001','Yoga Thiền Định','PT002','SP001','FAC001','06:00 - 07:30','Thứ 2,Thứ 4,Thứ 6,Chủ nhật',25,0,'ACTIVE','2026-01-05','2026-12-31'),
    ('CLS002','Yoga Cân Bằng','PT002','SP001','FAC002','18:00 - 19:30','Thứ 3,Thứ 5,Chủ nhật',20,0,'ACTIVE','2026-01-05','2026-12-31'),
    ('CLS003','Boxing Đối Kháng','PT003','SP003','FAC005','19:00 - 20:30','Thứ 2,Thứ 4,Thứ 6,Chủ nhật',15,0,'ACTIVE','2026-01-05','2026-12-31'),
    ('CLS004','Zumba Đốt Mỡ','PT004','SP004','FAC006','17:30 - 18:30','Thứ 3,Thứ 5,Thứ 7,Chủ nhật',40,0,'ACTIVE','2026-01-05','2026-12-31'),
    ('CLS005','Dạy Bơi Sải','PT005','SP005','FAC007','08:00 - 09:30','Chủ nhật',10,500000,'ACTIVE','2026-01-05','2026-12-31'),
]
ACTIVE_CLASSES   = [c for c in CLASSES if c[9] == 'ACTIVE']
COMPLETED_CLASSES= [c for c in CLASSES if c[9] == 'COMPLETED']

# ─── Events (COMPLETED + UPCOMING) ───────────────────────────────────────────
EVENTS = [
    ('EVT_H01','Ngày Hội Thể Thao Hè 2024','Giải thi đấu thể thao mùa hè toàn CLB','2024-07-20','08:00','17:00','Sân thể thao chính','FAC004',200,100000,'COMPLETED'),
    ('EVT_H02','Workshop Yoga & Sức Khỏe','Chuyên gia chia sẻ về yoga trị liệu và chăm sóc cơ thể','2024-09-14','09:00','11:30','Phòng Yoga ZEN 1','FAC001',30,0,'COMPLETED'),
    ('EVT_H03','Giải Cầu Lông Mùa Thu 2024','Giải đấu nội bộ tìm ra nhà vô địch CLB năm 2024','2024-10-05','08:00','18:00','Sân Cầu Lông 1 & 2','FAC008',32,150000,'COMPLETED'),
    ('EVT_H04','Tất Niên & Gala Thể Thao 2024','Buổi tổng kết năm, trao giải HV tiêu biểu và gala văn nghệ','2024-12-28','17:00','22:00','Hội trường lớn','FAC006',150,200000,'COMPLETED'),
    ('EVT_H05','Khai Xuân Thể Thao 2025','Buổi tập thể thao đầu năm, chào đón xuân Ất Tỵ','2025-02-08','07:00','10:00','Sân ngoài trời','FAC007',300,0,'COMPLETED'),
    ('EVT_H06','Hội Thảo Dinh Dưỡng Thể Thao','Chuyên gia dinh dưỡng hướng dẫn chế độ ăn cho vận động viên','2025-04-12','09:00','11:00','Phòng hội thảo','FAC001',50,0,'COMPLETED'),
    ('EVT_H07','Giải Bơi Lội Nội Bộ 2025','Thi đấu bơi lội các nội dung tự do, ngực, bướm','2025-06-21','07:00','12:00','Hồ Bơi Vô Cực','FAC007',40,100000,'COMPLETED'),
    ('EVT_H08','Đại Hội Thể Hình Mùa Hè 2025','Cuộc thi thể hình nam nữ, trao giải HLV & HV xuất sắc','2025-08-16','09:00','14:00','Sân khấu lớn','FAC006',120,200000,'COMPLETED'),
    ('EVT_H09','Giải Cầu Lông Mùa Thu 2025','Vòng loại & chung kết giải cầu lông CLB năm 2025','2025-10-11','08:00','18:00','Sân Cầu Lông 1 & 2','FAC008',32,150000,'COMPLETED'),
    ('EVT_H10','Boxing Showcase 2025','Biểu diễn kỹ thuật & thi đấu giao hữu boxing','2025-11-22','14:00','17:00','Sàn Boxing','FAC005',60,100000,'COMPLETED'),
    ('EVT_H11','Tất Niên & Gala Thể Thao 2025','Tổng kết 2025, trao giải, giao lưu văn nghệ','2025-12-27','17:00','22:00','Hội trường lớn','FAC006',200,200000,'COMPLETED'),
    # Upcoming 2026
    ('EVT001','Đại hội Thể hình Cơ bắp 2026','Cuộc thi khoe nét đẹp hình thể cơ bắp nam nữ toàn CLB','2026-07-18','09:00','14:00','Sân khấu lớn','FAC004',100,200000,'UPCOMING'),
    ('EVT002','Giao lưu Yoga Cộng đồng','Buổi tập yoga chung kết nối cộng đồng 500 người','2026-08-23','06:00','08:00','Phòng Yoga ZEN 1','FAC001',500,0,'UPCOMING'),
    ('EVT003','Giải Vô địch Cầu Lông CLB 2026','Giải đấu nội bộ chọn ra tay vợt xuất sắc nhất 2026','2026-09-06','08:00','18:00','Sân Cầu Lông 1 & 2','FAC008',32,100000,'UPCOMING'),
    ('EVT004','Hội Thao Bơi Lội Tháng 10','Thi đấu bơi lội các nội dung, trao huy chương','2026-10-10','07:00','12:00','Hồ Bơi Vô Cực','FAC007',50,100000,'UPCOMING'),
]

# ─── Plan pool for random assignment ─────────────────────────────────────────
PLAN_POOL = ['PLN001','PLN001','PLN002','PLN002','PLN002','PLN003','PLN004','PLN005']

def run():
    conn = mysql.connector.connect(**DB_CONFIG)
    cur  = conn.cursor()

    cur.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
    cur.execute(f"USE `{DB_NAME}`")
    conn.commit()
    cur.close()
    conn.close()

    # Reconnect to the target DB
    cfg2 = dict(DB_CONFIG)
    cfg2['database'] = DB_NAME
    conn = mysql.connector.connect(**cfg2)
    conn.autocommit = False
    cur  = conn.cursor()
    cur.execute("SET FOREIGN_KEY_CHECKS = 0")
    conn.commit()

    # ─── Drop & Create Tables ────────────────────────────────────────────────
    tables_sql = """
DROP TABLE IF EXISTS TrainerSalaries;
DROP TABLE IF EXISTS TrainerAttendance;
DROP TABLE IF EXISTS EventParticipants;
DROP TABLE IF EXISTS Events;
DROP TABLE IF EXISTS Invoices;
DROP TABLE IF EXISTS ClassAttendance;
DROP TABLE IF EXISTS ClassEnrollments;
DROP TABLE IF EXISTS CheckIns;
DROP TABLE IF EXISTS MemberCards;
DROP TABLE IF EXISTS Members;
DROP TABLE IF EXISTS Classes;
DROP TABLE IF EXISTS Plans;
DROP TABLE IF EXISTS Facilities;
DROP TABLE IF EXISTS Sports;
DROP TABLE IF EXISTS Users;

CREATE TABLE Users (
    id           VARCHAR(36)  NOT NULL PRIMARY KEY,
    username     VARCHAR(100) NOT NULL UNIQUE,
    password     VARCHAR(255) NOT NULL,
    fullName     VARCHAR(200) NOT NULL,
    role         ENUM('ADMIN','PT') NOT NULL DEFAULT 'PT',
    specialty    VARCHAR(200) NULL,
    phone        VARCHAR(20)  NULL,
    address      VARCHAR(300) NULL,
    email        VARCHAR(200) NULL,
    status       ENUM('ACTIVE','INACTIVE') NOT NULL DEFAULT 'ACTIVE',
    activeStudents INT NOT NULL DEFAULT 0,
    createdAt    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE Sports (
    sport_id    VARCHAR(36)  NOT NULL PRIMARY KEY,
    sport_name  VARCHAR(200) NOT NULL,
    description TEXT NULL,
    createdAt   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE Facilities (
    facility_id   VARCHAR(36)  NOT NULL PRIMARY KEY,
    facility_name VARCHAR(200) NOT NULL,
    location      VARCHAR(300) NULL,
    capacity      INT NULL DEFAULT 0,
    status        ENUM('ACTIVE','INACTIVE') NOT NULL DEFAULT 'ACTIVE',
    sport_id      VARCHAR(36) NULL,
    createdAt     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (sport_id) REFERENCES Sports(sport_id) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE Plans (
    id             VARCHAR(36)   NOT NULL PRIMARY KEY,
    name           VARCHAR(200)  NOT NULL,
    type           ENUM('MEMBERSHIP','CLASS','PT') NOT NULL DEFAULT 'MEMBERSHIP',
    price          DECIMAL(12,0) NOT NULL DEFAULT 0,
    description    TEXT NULL,
    durationMonths INT  NOT NULL DEFAULT 1,
    sessions       INT  NOT NULL DEFAULT 0,
    status         ENUM('ACTIVE','INACTIVE') NOT NULL DEFAULT 'ACTIVE',
    createdAt      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE Members (
    id             VARCHAR(36)  NOT NULL PRIMARY KEY,
    fullName       VARCHAR(200) NOT NULL,
    phone          VARCHAR(20)  NOT NULL,
    email          VARCHAR(200) NULL DEFAULT '',
    joinDate       DATE NULL,
    birthDate      DATE NULL,
    gender         ENUM('Nam','Nữ','Khác') NOT NULL DEFAULT 'Nam',
    homeTown       VARCHAR(300) NULL,
    weight         DECIMAL(5,1) NULL DEFAULT 0,
    previousWeight DECIMAL(5,1) NULL DEFAULT 0,
    username       VARCHAR(100) NULL UNIQUE,
    password       VARCHAR(255) NULL,
    avatar         VARCHAR(500) NULL,
    assignedPTId   VARCHAR(36)  NULL,
    activePlanId   VARCHAR(36)  NULL,
    expiryDate     DATE NULL,
    status         ENUM('ACTIVE','INACTIVE','PENDING','EXPIRED') NOT NULL DEFAULT 'PENDING',
    createdAt      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (assignedPTId) REFERENCES Users(id)  ON DELETE SET NULL ON UPDATE CASCADE,
    FOREIGN KEY (activePlanId) REFERENCES Plans(id)  ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE MemberCards (
    id         VARCHAR(36) NOT NULL PRIMARY KEY,
    memberId   VARCHAR(36) NOT NULL,
    planId     VARCHAR(36) NULL,
    cardNumber VARCHAR(50) NOT NULL UNIQUE,
    issueDate  DATE NULL,
    expiryDate DATE NULL,
    status     ENUM('ACTIVE','INACTIVE','EXPIRED','REVOKED') NOT NULL DEFAULT 'INACTIVE',
    note       TEXT NULL,
    createdAt  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (memberId) REFERENCES Members(id)  ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (planId)   REFERENCES Plans(id)    ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE CheckIns (
    id           VARCHAR(36) NOT NULL PRIMARY KEY,
    memberId     VARCHAR(36) NOT NULL,
    cardId       VARCHAR(36) NULL,
    checkInTime  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    checkOutTime DATETIME NULL,
    checkType    ENUM('MANUAL','CARD') NOT NULL DEFAULT 'MANUAL',
    note         TEXT NULL,
    FOREIGN KEY (memberId) REFERENCES Members(id)     ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (cardId)   REFERENCES MemberCards(id) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE Classes (
    id         VARCHAR(36)   NOT NULL PRIMARY KEY,
    name       VARCHAR(200)  NOT NULL,
    trainerId  VARCHAR(36)   NULL,
    sportId    VARCHAR(36)   NULL,
    facilityId VARCHAR(36)   NULL,
    time       VARCHAR(100)  NULL,
    dayOfWeek  VARCHAR(100)  NULL,
    capacity   INT           NOT NULL DEFAULT 20,
    price      DECIMAL(12,0) NOT NULL DEFAULT 0,
    status     ENUM('ACTIVE','INACTIVE','FULL','CANCELLED','COMPLETED') NOT NULL DEFAULT 'ACTIVE',
    startDate  DATE NULL,
    endDate    DATE NULL,
    createdAt  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (trainerId)  REFERENCES Users(id)               ON DELETE SET NULL ON UPDATE CASCADE,
    FOREIGN KEY (sportId)    REFERENCES Sports(sport_id)        ON DELETE SET NULL ON UPDATE CASCADE,
    FOREIGN KEY (facilityId) REFERENCES Facilities(facility_id) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE ClassEnrollments (
    id         INT         NOT NULL AUTO_INCREMENT PRIMARY KEY,
    classId    VARCHAR(36) NOT NULL,
    memberId   VARCHAR(36) NOT NULL,
    enrolledAt DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status     ENUM('PENDING','ACTIVE','CANCELLED') NOT NULL DEFAULT 'PENDING',
    UNIQUE KEY uq_class_member (classId, memberId),
    FOREIGN KEY (classId)  REFERENCES Classes(id) ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (memberId) REFERENCES Members(id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE ClassAttendance (
    id         INT         NOT NULL AUTO_INCREMENT PRIMARY KEY,
    classId    VARCHAR(36) NOT NULL,
    memberId   VARCHAR(36) NOT NULL,
    date       DATE        NOT NULL,
    status     ENUM('PRESENT','ABSENT') NOT NULL DEFAULT 'PRESENT',
    note       TEXT        NULL,
    createdAt  DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_attendance (classId, memberId, date),
    FOREIGN KEY (classId)  REFERENCES Classes(id)  ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (memberId) REFERENCES Members(id)  ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE TrainerAttendance (
    id             VARCHAR(36)  NOT NULL PRIMARY KEY,
    trainerId      VARCHAR(36)  NOT NULL,
    classId        VARCHAR(36)  NULL,
    attendanceDate DATE         NOT NULL,
    checkIn        VARCHAR(10)  NULL,
    checkOut       VARCHAR(10)  NULL,
    status         ENUM('PRESENT','LATE','HALF','ABSENT') NOT NULL DEFAULT 'PRESENT',
    sessionsCount  INT          NOT NULL DEFAULT 0,
    note           TEXT         NULL,
    createdAt      DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (trainerId) REFERENCES Users(id)    ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (classId)   REFERENCES Classes(id)  ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE TrainerSalaries (
    id            VARCHAR(36)   NOT NULL PRIMARY KEY,
    trainerId     VARCHAR(36)   NOT NULL,
    month         INT           NOT NULL,
    year          INT           NOT NULL,
    baseSalary    DECIMAL(12,0) NOT NULL DEFAULT 0,
    totalSessions INT           NOT NULL DEFAULT 0,
    sessionBonus  DECIMAL(12,0) NOT NULL DEFAULT 0,
    bonus         DECIMAL(12,0) NOT NULL DEFAULT 0,
    deductions    DECIMAL(12,0) NOT NULL DEFAULT 0,
    totalAmount   DECIMAL(12,0) NOT NULL DEFAULT 0,
    paymentStatus ENUM('PENDING','PAID') NOT NULL DEFAULT 'PENDING',
    paidDate      DATETIME      NULL,
    note          TEXT          NULL,
    UNIQUE KEY uq_trainer_month_year (trainerId, month, year),
    FOREIGN KEY (trainerId) REFERENCES Users(id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE Events (
    id          VARCHAR(36)   NOT NULL PRIMARY KEY,
    name        VARCHAR(200)  NOT NULL,
    description TEXT NULL,
    date        DATE NULL,
    time        VARCHAR(10)   NULL,
    endTime     VARCHAR(10)   NULL,
    location    VARCHAR(300)  NULL,
    facilityId  VARCHAR(36)   NULL,
    capacity    INT           NOT NULL DEFAULT 50,
    price       DECIMAL(12,0) NOT NULL DEFAULT 0,
    status      ENUM('UPCOMING','ONGOING','COMPLETED','CANCELLED') NOT NULL DEFAULT 'UPCOMING',
    createdAt   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (facilityId) REFERENCES Facilities(facility_id) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE EventParticipants (
    id           VARCHAR(36)  NOT NULL PRIMARY KEY,
    eventId      VARCHAR(36)  NOT NULL,
    memberId     VARCHAR(36)  NOT NULL,
    memberName   VARCHAR(200) NULL,
    registerDate DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status       ENUM('PENDING','CONFIRMED','CANCELLED') NOT NULL DEFAULT 'PENDING',
    UNIQUE KEY uq_event_member (eventId, memberId),
    FOREIGN KEY (eventId)  REFERENCES Events(id)  ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (memberId) REFERENCES Members(id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE Invoices (
    id              VARCHAR(36)   NOT NULL PRIMARY KEY,
    memberId        VARCHAR(36)   NOT NULL,
    sourceType      ENUM('PLAN','CLASS','EVENT','OTHER','MANUAL') NOT NULL DEFAULT 'OTHER',
    sourceId        VARCHAR(36)   NULL,
    relatedCardId   VARCHAR(36)   NULL,
    totalAmount     DECIMAL(12,0) NOT NULL DEFAULT 0,
    discountAmount  DECIMAL(12,0) NOT NULL DEFAULT 0,
    finalAmount     DECIMAL(12,0) NOT NULL DEFAULT 0,
    paidAmount      DECIMAL(12,0) NOT NULL DEFAULT 0,
    remainingAmount DECIMAL(12,0) NOT NULL DEFAULT 0,
    date            DATE NULL,
    paymentMethod   ENUM('CASH','TRANSFER','CARD') NOT NULL DEFAULT 'CASH',
    paymentStatus   ENUM('UNPAID','PARTIAL','PAID','CANCELLED') NOT NULL DEFAULT 'UNPAID',
    note            TEXT NULL,
    createdAt       DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (memberId) REFERENCES Members(id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
"""
    for stmt in tables_sql.strip().split(';'):
        stmt = stmt.strip()
        if stmt:
            cur.execute(stmt)
    conn.commit()
    print("[OK] Schema created.")

    # ─── Passwords ───────────────────────────────────────────────────────────
    pw_admin = hash_pw('admin123')
    pw_pt    = hash_pw('pt123456')

    # ─── Users ───────────────────────────────────────────────────────────────
    cur.execute("""INSERT INTO Users (id, username, password, fullName, role, specialty, phone, address, status) VALUES
        ('ADMIN001','admin',%s,'Quản trị viên Hệ thống','ADMIN',NULL,'0900000000','Văn phòng TT','ACTIVE'),
        ('PT001','hlv_pt001',%s,'Trần Thế Anh','PT','Gym & Thể hình','0909658846','Hà Nội','ACTIVE'),
        ('PT002','hlv_pt002',%s,'Lê Thu Thủy','PT','Yoga & Pilates','0905223798','Hà Nội','ACTIVE'),
        ('PT003','hlv_pt003',%s,'Nguyễn Hoàng Khang','PT','Boxing & Võ thuật','0908604824','Hà Nội','ACTIVE'),
        ('PT004','hlv_pt004',%s,'Phạm Ngọc Trâm','PT','Zumba & Aerobic','0908790120','Hà Nội','ACTIVE'),
        ('PT005','hlv_pt005',%s,'Bùi Quốc Đạt','PT','Bơi lội & Thể lực','0906029557','Hà Nội','ACTIVE')
    """, (pw_admin, pw_pt, pw_pt, pw_pt, pw_pt, pw_pt))

    # ─── Sports ──────────────────────────────────────────────────────────────
    cur.executemany("INSERT INTO Sports (sport_id, sport_name, description) VALUES (%s,%s,%s)",
        [(s[0],s[1],s[2]) for s in SPORTS])

    # ─── Facilities ──────────────────────────────────────────────────────────
    cur.executemany("INSERT INTO Facilities (facility_id, facility_name, location, capacity, sport_id) VALUES (%s,%s,%s,%s,%s)",
        [(f[0],f[1],f[2],f[3],f[4]) for f in FACILITIES])

    # ─── Plans ───────────────────────────────────────────────────────────────
    cur.executemany("INSERT INTO Plans (id, name, type, price, description, durationMonths) VALUES (%s,%s,%s,%s,%s,%s)",
        [(p[0],p[1],p[2],p[3],p[4],p[5]) for p in PLANS.values()])

    # ─── Classes ─────────────────────────────────────────────────────────────
    cur.executemany("""INSERT INTO Classes (id,name,trainerId,sportId,facilityId,time,dayOfWeek,capacity,price,status,startDate,endDate)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
        [(c[0],c[1],c[2],c[3],c[4],c[5],c[6],c[7],c[8],c[9],c[10],c[11]) for c in CLASSES])
    conn.commit()
    print("[OK] Static data inserted.")

    # ─── Generate 80 Members ─────────────────────────────────────────────────
    # First 20: joined 2024-06 ~ 2024-12 (many renewed → ACTIVE or EXPIRED)
    # Next 30:  joined 2025-01 ~ 2025-12
    # Last 30:  joined 2026-01 ~ 2026-06-03

    used_phones = set()
    used_emails = set()

    members_data    = []  # (id, name, phone, email, joinDate, birthDate, gender, city, weight, planId, ptId, expiryDate, status)
    all_cards       = []  # (id, memberId, planId, cardNumber, issueDate, expiryDate, status)
    all_invoices    = []  # invoice tuples
    all_checkins    = []  # checkin tuples

    inv_idx   = 1
    card_idx  = 1
    chk_idx   = 1

    plan_durations = {p[0]: p[5] for p in PLANS.values()}
    plan_prices    = {p[0]: p[3] for p in PLANS.values()}
    payment_methods= ['CASH','TRANSFER','TRANSFER','TRANSFER','CARD']

    def make_member(mbr_num, join_start, join_end):
        nonlocal inv_idx, card_idx, chk_idx

        gender    = random.choice(['Nam','Nam','Nữ','Nữ','Nam'])
        name      = gen_name(gender)
        phone     = gen_phone()
        while phone in used_phones:
            phone = gen_phone()
        used_phones.add(phone)

        last = name.split()[-1].lower()
        last = last.replace('đ','d').replace('ă','a').replace('â','a').replace('ê','e').replace('ô','o').replace('ơ','o').replace('ư','u')
        email = f"{last}{mbr_num}@gmail.com"
        used_emails.add(email)

        birth_year = random.randint(1985, 2005)
        birthDate  = date(birth_year, random.randint(1,12), random.randint(1,28))
        city       = random.choice(cities)
        weight     = round(random.uniform(48.0, 90.0), 1)
        mbr_id     = f"MBR{mbr_num:03d}"

        # Decide PT assignment (40% chance)
        pt_id = random.choice([p[0] for p in PTS]) if random.random() < 0.40 else None

        # ── Build subscription history ──
        join_date    = rand_date(join_start, join_end)
        cur_date     = join_date
        member_cards = []
        active_plan  = None
        expiry_date  = None   # expiry of the ACTIVE plan
        last_expiry  = None   # expiry of the LAST plan (active or expired)

        # How many renewals: 1-4 depending on cohort
        if join_start.year == 2024:
            max_renewals = random.randint(2, 5)
        elif join_start.year == 2025 and join_start.month <= 6:
            max_renewals = random.randint(1, 3)
        else:
            max_renewals = random.randint(1, 2)

        for renewal in range(max_renewals):
            plan_id  = random.choice(PLAN_POOL)
            duration = plan_durations[plan_id]
            price    = plan_prices[plan_id]
            disc     = 0
            if renewal > 0 and random.random() < 0.2:
                disc = int(price * 0.1)   # 10% loyalty discount

            issue_date  = cur_date
            expiry      = issue_date + relativedelta(months=duration)
            last_expiry = expiry   # always track the most recent expiry

            if expiry > TODAY and active_plan is None:
                active_plan = plan_id
                expiry_date = expiry
                card_status = 'ACTIVE'
            else:
                card_status = 'EXPIRED'

            crd_id     = f"CRD{card_idx:04d}"
            crd_number = f"CARD{random.randint(10000,99999)}{card_idx}"
            card_idx  += 1
            member_cards.append((crd_id, mbr_id, plan_id, crd_number, issue_date, expiry, card_status))

            # Invoice for this plan subscription
            final_amt = price - disc
            pm        = random.choice(payment_methods)
            inv_id    = f"INV{inv_idx:05d}"
            inv_idx  += 1
            all_invoices.append((
                inv_id, mbr_id, 'PLAN', plan_id, crd_id,
                price, disc, final_amt, final_amt, 0,
                issue_date.strftime('%Y-%m-%d'), pm, 'PAID',
                f'Đăng ký {PLANS[plan_id][1]}'
            ))

            # CheckIns during this subscription
            # Generate 3-15 check-ins per month of subscription (realistic gym usage)
            days_in_sub = min((expiry - issue_date).days, (TODAY - issue_date).days)
            if days_in_sub > 0:
                freq_per_month = random.randint(6, 20)
                n_checkins = max(1, int(freq_per_month * days_in_sub / 30))
                n_checkins = min(n_checkins, 120)  # cap per renewal

                chk_dates_used = set()
                for _ in range(n_checkins):
                    chk_date = issue_date + timedelta(days=random.randint(1, days_in_sub))
                    if chk_date in chk_dates_used or chk_date > TODAY:
                        continue
                    chk_dates_used.add(chk_date)
                    h, m      = rand_time_peak()
                    ci_dt     = datetime(chk_date.year, chk_date.month, chk_date.day, h, m)
                    stay_hr   = random.randint(1, 2)
                    co_dt     = ci_dt + timedelta(hours=stay_hr, minutes=random.randint(0,30))
                    chk_id    = f"CHK{chk_idx:06d}"
                    chk_idx  += 1
                    all_checkins.append((
                        chk_id, mbr_id, crd_id,
                        ci_dt.strftime('%Y-%m-%d %H:%M:%S'),
                        co_dt.strftime('%Y-%m-%d %H:%M:%S'),
                        'CARD','Quét thẻ thành công'
                    ))

            # Advance to next renewal (small gap 1-7 days)
            gap      = timedelta(days=random.randint(0, 7))
            cur_date = expiry + gap
            if cur_date > TODAY:
                break

        # Final status
        if active_plan:
            status = 'ACTIVE'
        elif last_expiry and last_expiry < TODAY:
            status = 'EXPIRED'
            expiry_date = last_expiry   # expose last expiry on member record
        else:
            status = 'PENDING'

        # Save the latest active/expired card as member's active card
        members_data.append((
            mbr_id, name, phone, email,
            join_date.strftime('%Y-%m-%d'),
            birthDate.strftime('%Y-%m-%d'),
            gender, city, weight,
            active_plan, pt_id,
            expiry_date.strftime('%Y-%m-%d') if expiry_date else None,
            status
        ))
        all_cards.extend(member_cards)

    # Cohort 1: joined mid 2024
    for i in range(1, 21):
        make_member(i, date(2024,6,1), date(2024,12,31))
    # Cohort 2: joined 2025
    for i in range(21, 51):
        make_member(i, date(2025,1,1), date(2025,12,31))
    # Cohort 3: joined 2026
    for i in range(51, 81):
        make_member(i, date(2026,1,1), date(2026,6,3))

    print(f"[OK] Generated {len(members_data)} members, {len(all_cards)} cards, {len(all_invoices)} invoices, {len(all_checkins)} check-ins.")

    # ─── Insert Members ──────────────────────────────────────────────────────
    cur.executemany("""INSERT INTO Members
        (id, fullName, phone, email, joinDate, birthDate, gender, homeTown, weight,
         activePlanId, assignedPTId, expiryDate, status)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""", members_data)

    # ─── Insert MemberCards ──────────────────────────────────────────────────
    cur.executemany("""INSERT INTO MemberCards
        (id, memberId, planId, cardNumber, issueDate, expiryDate, status)
        VALUES (%s,%s,%s,%s,%s,%s,%s)""", all_cards)

    # ─── Insert Invoices ─────────────────────────────────────────────────────
    cur.executemany("""INSERT INTO Invoices
        (id, memberId, sourceType, sourceId, relatedCardId,
         totalAmount, discountAmount, finalAmount, paidAmount, remainingAmount,
         date, paymentMethod, paymentStatus, note)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""", all_invoices)

    # ─── Insert CheckIns ─────────────────────────────────────────────────────
    # Batch insert in chunks to avoid packet size issues
    CHUNK = 500
    for start in range(0, len(all_checkins), CHUNK):
        cur.executemany("""INSERT INTO CheckIns
            (id, memberId, cardId, checkInTime, checkOutTime, checkType, note)
            VALUES (%s,%s,%s,%s,%s,%s,%s)""", all_checkins[start:start+CHUNK])
    conn.commit()
    print("[OK] Members, cards, invoices, check-ins inserted.")

    # ─── ClassEnrollments ────────────────────────────────────────────────────
    enrollments = []
    active_member_ids = [m[0] for m in members_data if m[12] == 'ACTIVE']

    # Active classes: enroll 8-18 active members each
    for cls in ACTIVE_CLASSES:
        enrolled_set = set()
        n = random.randint(8, min(18, cls[7]))
        candidates = random.sample(active_member_ids, min(n, len(active_member_ids)))
        for mid in candidates:
            if mid not in enrolled_set:
                enrolled_set.add(mid)
                enrollments.append((cls[0], mid, 'ACTIVE'))

    # Completed classes: enroll from all members (many may be expired now)
    all_member_ids = [m[0] for m in members_data]
    for cls in COMPLETED_CLASSES:
        enrolled_set = set()
        n = random.randint(5, min(15, cls[7]))
        candidates = random.sample(all_member_ids, min(n, len(all_member_ids)))
        for mid in candidates:
            if mid not in enrolled_set:
                enrolled_set.add(mid)
                enrollments.append((cls[0], mid, 'ACTIVE'))

    cur.executemany("INSERT INTO ClassEnrollments (classId, memberId, status) VALUES (%s,%s,%s)", enrollments)
    conn.commit()
    print(f"[OK] {len(enrollments)} class enrollments inserted.")

    # ─── Events ──────────────────────────────────────────────────────────────
    cur.executemany("""INSERT INTO Events
        (id, name, description, date, time, endTime, location, facilityId, capacity, price, status)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
        [(e[0],e[1],e[2],e[3],e[4],e[5],e[6],e[7],e[8],e[9],e[10]) for e in EVENTS])

    # ─── EventParticipants ────────────────────────────────────────────────────
    ep_rows = []
    ep_idx  = 1
    for evt in EVENTS:
        evt_id, evt_date, evt_status = evt[0], evt[3], evt[10]
        evt_date_obj = date.fromisoformat(evt_date)
        n_participants = random.randint(10, min(evt[8], 40))
        pool = all_member_ids if evt_status == 'COMPLETED' else active_member_ids
        candidates = random.sample(pool, min(n_participants, len(pool)))
        used_ep = set()
        for mid in candidates:
            if mid in used_ep:
                continue
            used_ep.add(mid)
            mbr_name = next((m[1] for m in members_data if m[0] == mid), 'Hội viên')
            reg_date = (evt_date_obj - timedelta(days=random.randint(1,30))).strftime('%Y-%m-%d %H:%M:%S')
            p_status = 'CONFIRMED' if evt_status == 'COMPLETED' else random.choice(['CONFIRMED','PENDING'])
            ep_rows.append((f"EP{ep_idx:05d}", evt_id, mid, mbr_name, reg_date, p_status))
            ep_idx += 1

    cur.executemany("""INSERT INTO EventParticipants
        (id, eventId, memberId, memberName, registerDate, status)
        VALUES (%s,%s,%s,%s,%s,%s)""", ep_rows)
    conn.commit()
    print(f"[OK] {len(ep_rows)} event participants inserted.")

    # ─── TrainerAttendance (24 months × 5 PTs × classes) ────────────────────
    tatt_rows = []
    tatt_idx  = 1

    # Map trainerId → classes they teach
    trainer_classes = {}
    for c in CLASSES:
        tid = c[2]
        if tid not in trainer_classes:
            trainer_classes[tid] = []
        trainer_classes[tid].append(c)

    # Generate month by month
    cur_month = date(2024, 6, 1)
    while cur_month <= TODAY.replace(day=1):
        month_end = (cur_month + relativedelta(months=1)) - timedelta(days=1)
        effective_end = min(month_end, TODAY)

        for pt_id, _, _, _, _ in PTS:
            classes_this_month = [
                c for c in trainer_classes.get(pt_id, [])
                if date.fromisoformat(c[10]) <= effective_end
                and date.fromisoformat(c[11]) >= cur_month
            ]
            if not classes_this_month:
                continue

            # Pick teaching days: roughly 3× per week per class
            d = cur_month
            while d <= effective_end:
                for cls in classes_this_month:
                    if random.random() < 0.88:   # 88% attendance rate
                        # Determine check-in time from class time
                        cls_time_str = cls[5].split('-')[0].strip()  # e.g. "06:00"
                        cls_h, cls_m = map(int, cls_time_str.split(':'))
                        # Check-in 5-15 min early
                        early = random.randint(5, 15)
                        ci_h  = cls_h
                        ci_m  = cls_m - early
                        if ci_m < 0:
                            ci_m += 60
                            ci_h -= 1
                        ci_str  = f"{ci_h:02d}:{ci_m:02d}"
                        co_h    = cls_h + 1
                        co_str  = f"{co_h:02d}:{cls_m + random.randint(25,45):02d}"

                        late_roll = random.random()
                        if late_roll < 0.02:
                            att_status = 'ABSENT'
                            note = 'Vang co phep'
                            ci_str = None
                            co_str = None
                        elif late_roll < 0.07:
                            att_status = 'LATE'
                            note = 'Den muon do ket xe'
                        else:
                            att_status = 'PRESENT'
                            note = ''

                        tatt_rows.append((
                            f"TATT{tatt_idx:06d}", pt_id, cls[0],
                            d.strftime('%Y-%m-%d'),
                            ci_str, co_str, att_status, 1, note
                        ))
                        tatt_idx += 1
                d += timedelta(days=1)

        cur_month += relativedelta(months=1)

    # Insert in chunks
    for start in range(0, len(tatt_rows), CHUNK):
        cur.executemany("""INSERT INTO TrainerAttendance
            (id, trainerId, classId, attendanceDate, checkIn, checkOut, status, sessionsCount, note)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)""", tatt_rows[start:start+CHUNK])
    conn.commit()
    print(f"[OK] {len(tatt_rows)} trainer attendance records inserted.")

    # ─── TrainerSalaries (24 months) ─────────────────────────────────────────
    sal_rows = []
    sal_idx  = 1

    # Base salary by specialty
    base_salaries = {
        'PT001': 12000000,  # Gym
        'PT002': 11000000,  # Yoga
        'PT003': 11500000,  # Boxing
        'PT004': 10500000,  # Zumba
        'PT005': 12000000,  # Swimming
    }

    cur_month = date(2024, 6, 1)
    while cur_month.year < TODAY.year or (cur_month.year == TODAY.year and cur_month.month <= TODAY.month):
        for pt_id, _, _, _, _ in PTS:
            base    = base_salaries[pt_id]
            # Count sessions from tatt_rows
            sessions = sum(1 for t in tatt_rows
                           if t[1] == pt_id
                           and t[3].startswith(cur_month.strftime('%Y-%m')))
            sess_bonus = sessions * 80000   # 80k/session bonus

            # Performance bonus (random realistic)
            bonus = 0
            if random.random() < 0.3:
                bonus = random.choice([500000, 1000000, 1500000])

            # Deductions (rare, insurance/late penalty)
            deductions = 0
            if random.random() < 0.08:
                deductions = random.choice([200000, 500000])

            total = base + sess_bonus + bonus - deductions

            # Status: paid if month is before this month
            is_past = cur_month < TODAY.replace(day=1)
            pay_status = 'PAID' if is_past else 'PENDING'
            paid_date  = None
            if pay_status == 'PAID':
                # Paid on 5th of next month
                next_m = cur_month + relativedelta(months=1)
                paid_date = datetime(next_m.year, next_m.month, 5, 9, 0, 0).strftime('%Y-%m-%d %H:%M:%S')

            sal_rows.append((
                f"SAL{sal_idx:05d}", pt_id,
                cur_month.month, cur_month.year,
                base, sessions, sess_bonus, bonus, deductions, total,
                pay_status, paid_date,
                f'Lương tháng {cur_month.month}/{cur_month.year}'
            ))
            sal_idx += 1

        cur_month += relativedelta(months=1)

    cur.executemany("""INSERT INTO TrainerSalaries
        (id, trainerId, month, year, baseSalary, totalSessions, sessionBonus,
         bonus, deductions, totalAmount, paymentStatus, paidDate, note)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""", sal_rows)
    conn.commit()
    print(f"[OK] {len(sal_rows)} trainer salary records inserted.")

    # ─── Update activeStudents count on Users ─────────────────────────────────
    for pt_id, *_ in PTS:
        cur.execute("""
            UPDATE Users SET activeStudents = (
                SELECT COUNT(*) FROM Members
                WHERE assignedPTId = %s AND status = 'ACTIVE'
            ) WHERE id = %s
        """, (pt_id, pt_id))
    conn.commit()

    cur.execute("SET FOREIGN_KEY_CHECKS = 1")
    conn.commit()
    cur.close()
    conn.close()

    print("=" * 60)
    print("[DONE] 2-year realistic seed hoàn thành!")
    print("=" * 60)
    print(f"  Database  : {DB_NAME}")
    print(f"  Members   : {len(members_data)}")
    print(f"  Cards     : {len(all_cards)}")
    print(f"  Invoices  : {len(all_invoices)}")
    print(f"  Check-ins : {len(all_checkins)}")
    print(f"  Classes   : {len(CLASSES)} (15 completed + 5 active)")
    print(f"  Events    : {len(EVENTS)} (11 completed + 4 upcoming)")
    print(f"  Trainer attendance: {len(tatt_rows)}")
    print(f"  Trainer salaries  : {len(sal_rows)}")
    print("=" * 60)
    print("  Tài khoản: admin / admin123 | hlv_pt001 / pt123456")
    print("=" * 60)

if __name__ == '__main__':
    run()
