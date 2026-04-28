import MySQLdb
from config import Config

def init_database():
    conn = MySQLdb.connect(
        host=Config.MYSQL_HOST,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD
    )
    cursor = conn.cursor()
    
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {Config.MYSQL_DB} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
    cursor.execute(f"USE {Config.MYSQL_DB}")
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS parking_spots (
            id INT AUTO_INCREMENT PRIMARY KEY,
            spot_number VARCHAR(10) NOT NULL UNIQUE,
            spot_type VARCHAR(20) DEFAULT '普通车位',
            is_available BOOLEAN DEFAULT TRUE,
            description VARCHAR(100),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS vehicle_entries (
            id INT AUTO_INCREMENT PRIMARY KEY,
            plate_number VARCHAR(20) NOT NULL,
            entry_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            exit_time DATETIME NULL,
            parking_spot_id INT NULL,
            is_paid BOOLEAN DEFAULT FALSE,
            total_amount DECIMAL(10, 2) DEFAULT 0.00,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (parking_spot_id) REFERENCES parking_spots(id)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS payment_records (
            id INT AUTO_INCREMENT PRIMARY KEY,
            vehicle_entry_id INT NOT NULL,
            plate_number VARCHAR(20) NOT NULL,
            entry_time DATETIME NOT NULL,
            exit_time DATETIME NOT NULL,
            parking_duration_minutes INT NOT NULL,
            hourly_rate DECIMAL(10, 2) NOT NULL,
            total_amount DECIMAL(10, 2) NOT NULL,
            payment_method VARCHAR(20) DEFAULT '现金',
            payment_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (vehicle_entry_id) REFERENCES vehicle_entries(id)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    ''')
    
    cursor.execute('SELECT COUNT(*) FROM parking_spots')
    count = cursor.fetchone()[0]
    
    if count == 0:
        for i in range(1, Config.TOTAL_PARKING_SPOTS + 1):
            spot_number = f'A{i:03d}'
            spot_type = '普通车位'
            if i % 10 == 0:
                spot_type = 'VIP车位'
            elif i % 5 == 0:
                spot_type = '无障碍车位'
            
            cursor.execute('''
                INSERT INTO parking_spots (spot_number, spot_type, is_available)
                VALUES (%s, %s, TRUE)
            ''', (spot_number, spot_type))
    
    conn.commit()
    conn.close()
    print("数据库初始化完成！")
    print(f"已创建 {Config.TOTAL_PARKING_SPOTS} 个车位")

if __name__ == '__main__':
    init_database()
