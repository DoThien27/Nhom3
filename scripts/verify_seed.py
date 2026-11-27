import os, sys
sys.stdout.reconfigure(encoding='utf-8')
from dotenv import load_dotenv
load_dotenv()
import mysql.connector

cfg = {
    'host':     os.environ.get('DB_HOST', 'localhost'),
    'user':     os.environ.get('DB_USER', 'root'),
    'password': os.environ.get('DB_PASSWORD', ''),
    'database': os.environ.get('DB_NAME', 'sports_club_db'),
}
conn = mysql.connector.connect(**cfg)
cur  = conn.cursor()

tables = [
    'Users','Members','MemberCards','Invoices','CheckIns',
    'Classes','ClassEnrollments','Events','EventParticipants',
    'TrainerAttendance','TrainerSalaries'
]
print('=' * 52)
print('  BANG KIEM TRA DU LIEU SEED (2 NAM)')
print('=' * 52)
for t in tables:
    cur.execute(f'SELECT COUNT(*) FROM `{t}`')
    print(f'  {t:<26}: {cur.fetchone()[0]:>6} dong')

print('=' * 52)
cur.execute('SELECT status, COUNT(*) FROM Members GROUP BY status ORDER BY status')
print('  Hoi vien theo trang thai:')
for r in cur.fetchall():
    print(f'    {r[0]}: {r[1]}')

cur.execute('SELECT MIN(joinDate), MAX(joinDate) FROM Members')
r = cur.fetchone()
print(f'  Ngay gia nhap: {r[0]} -> {r[1]}')

cur.execute('SELECT MIN(date), MAX(date) FROM Invoices')
r = cur.fetchone()
print(f'  Hoa don: {r[0]} -> {r[1]}')

cur.execute('SELECT SUM(finalAmount) FROM Invoices WHERE paymentStatus = %s', ('PAID',))
r = cur.fetchone()
print(f'  Doanh thu (PAID): {int(r[0] or 0):,} VND')

cur.execute('SELECT COUNT(*) FROM CheckIns WHERE checkInTime >= %s', ('2024-06-01',))
print(f'  Check-ins 2 nam: {cur.fetchone()[0]}')

cur.execute('SELECT MIN(attendanceDate), MAX(attendanceDate) FROM TrainerAttendance')
r = cur.fetchone()
print(f'  Cham cong HLV: {r[0]} -> {r[1]}')

cur.execute('SELECT paymentStatus, COUNT(*) FROM TrainerSalaries GROUP BY paymentStatus')
print('  Luong HLV:')
for r in cur.fetchall():
    print(f'    {r[0]}: {r[1]} thang')

cur.execute('SELECT status, COUNT(*) FROM Events GROUP BY status')
print('  Su kien:')
for r in cur.fetchall():
    print(f'    {r[0]}: {r[1]}')

cur.execute('SELECT status, COUNT(*) FROM Classes GROUP BY status')
print('  Lop hoc:')
for r in cur.fetchall():
    print(f'    {r[0]}: {r[1]}')

print('=' * 52)
print('  TAI KHOAN: admin/admin123  |  hlv_pt001/pt123456')
print('=' * 52)
conn.close()
