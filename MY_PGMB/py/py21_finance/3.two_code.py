import os
import sqlite3
import time
import subprocess
import sys
from datetime import date
from pathlib import Path

# 필수 라이브러리 자동 설치 (finance-datareader, python-dotenv)
def install_and_import(package_name, import_name=None):
    if import_name is None:
        import_name = package_name
    try:
        return __import__(import_name)
    except ImportError:
        print(f"{package_name}가 없어 설치합니다...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package_name])
        return __import__(import_name)

fdr = install_and_import("finance-datareader", "FinanceDataReader")
dotenv = install_and_import("python-dotenv", "dotenv")

# 경로 설정
BASE_DIR = Path(__file__).resolve().parent
ENV_PATH = BASE_DIR / ".env"
DATA_DIR = BASE_DIR / "data"

# .env 파일 로드
if not ENV_PATH.exists():
    raise FileNotFoundError(f"환경설정 파일을 찾을 수 없습니다: {ENV_PATH}")

dotenv.load_dotenv(dotenv_path=ENV_PATH, encoding="utf-8")

DB_PATH_STR = os.getenv("DB_PATH")
TABLE_NAME = os.getenv("TABLE_NAME")
START = os.getenv("START_DATE")
END = date.today().strftime("%Y-%m-%d")

if not all([DB_PATH_STR, TABLE_NAME, START]):
    raise ValueError(".env 파일에 DB_PATH, TABLE_NAME, START_DATE가 모두 설정되어 있는지 확인하세요.")

DB_PATH = Path(DB_PATH_STR).expanduser()  ### 중요 : ~ 변환 위해 expnaduser 사용 
print(Path(DB_PATH_STR))
# 상대 경로일 경우 소스코드 폴더 기준으로 변환
# DB_PATH = Path(DB_PATH_STR) if Path(DB_PATH_STR).is_absolute() else BASE_DIR / DB_PATH_STR


def get_target_stocks(db_path: Path, table_name: str) -> list[tuple[str, str]]:
    """SQLite 테이블에서 (종목코드, 종목명) 목록을 조회합니다."""
    if not os.path.exists(db_path):
        raise FileNotFoundError(f"SQLite DB 파일을 찾을 수 없습니다: {db_path}")

    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        # ★ 실제 테이블의 컬럼명(예: code, name)에 맞게 수정하세요
        query = f"SELECT stock_code, stock_name FROM {table_name}"
        cursor.execute(query)
        return cursor.fetchall()


def fetch_and_save(code: str, name: str, start: str, end: str):
    """단일 종목의 주가 데이터를 수집해 CSV로 저장합니다."""
    print(f"[{name}({code})] {start} ~ {end} 수집 중...")
    df = fdr.DataReader(code, start, end)

    if df.empty:
        print(f"  -> [경고] {name}({code}): 데이터를 받지 못했습니다. 건너뜁니다.")
        return

    df = df.reset_index()
    df["Date"] = df["Date"].dt.strftime("%Y-%m-%d")

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    filepath = DATA_DIR / f"{code}_{name}.csv"
    df.to_csv(filepath, index=False, encoding="utf-8-sig")

    print(f"  -> 저장 완료: {filepath.name} (총 {len(df)}행, {df['Date'].iloc[0]} ~ {df['Date'].iloc[-1]})")


def main():
    stocks = get_target_stocks(DB_PATH, TABLE_NAME)
    if not stocks:
        raise SystemExit(f"'{TABLE_NAME}' 테이블에 등록된 종목이 없습니다.")

    print(f"총 {len(stocks)}개 종목 데이터 수집을 시작합니다.\n")

    for code, name in stocks:
        try:
            fetch_and_save(str(code), str(name), START, END)
            time.sleep(0.3)  ### 중요 : 추가하래
        except Exception as e:
            print(f"  -> [오류] {name}({code}) 처리 중 에러 발생: {e}")

    print("\n모든 작업이 완료되었습니다.")


if __name__ == "__main__":
    main()
