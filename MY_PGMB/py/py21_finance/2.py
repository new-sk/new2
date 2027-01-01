import os
import sqlite3

# 1. 맥(macOS) 절대 경로 설정 (예: /Users/사용자이름/Documents/db/stocks.db)
# 원하는 경로로 수정해서 사용하세요. (~는 현재 맥 사용자 폴더로 자동 변환됩니다)
db_path = os.path.expanduser('~/new-sk/stocks.db')

# 2. DB 파일이 없을 경우에만 폴더 및 DB 생성
if not os.path.exists(db_path):
    print(f"DB 파일이 없어 새로 생성합니다.\n경로: {db_path}")
    
    # 경로 상에 없는 상위 폴더가 있다면 자동 생성
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    
    # DB 연결 및 테이블/데이터 생성
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE stocks (
            stock_code TEXT PRIMARY KEY,
            stock_name TEXT NOT NULL
        )
    ''')

    data = [
        ('005930', '삼성전자'),
        ('005935', '삼성전자우')
    ]
    cursor.executemany('INSERT INTO stocks (stock_code, stock_name) VALUES (?, ?)', data)

    conn.commit()
    conn.close()
    print("초기 세팅 완료!")
else:
    print(f"기존 DB 파일을 사용합니다.\n경로: {db_path}")

# 3. 확인용 데이터 조회
conn = sqlite3.connect(db_path)
cursor = conn.cursor()
cursor.execute('SELECT * FROM stocks')
print("현재 데이터:", cursor.fetchall())
conn.close()
