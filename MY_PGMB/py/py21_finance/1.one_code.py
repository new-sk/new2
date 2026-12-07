'''
Python을 사용하여 국내 주식의 과거 주가 데이터를 자동으로 수집하고 CSV 파일로 저장하는 프로그램을 작성해 줘.

**1. 데이터 수집 조건**
- 라이브러리: FinanceDataReader
- 종목명: 삼성전자
- 종목코드: 005930
- 수집 시작일: 2020년 1월 1일
- 수집 종료일: 프로그램 실행 당일
- 수집 항목: 날짜, 시가, 고가, 저가, 종가, 거래량, 등락률
- 종목코드, 종목명, 수집 시작일을 코드 상단에서 쉽게 변경할 수 있도록 변수로 설정

**2. 실행 환경**
- FinanceDataReader 라이브러리가 설치되어 있지 않으면 subprocess와 pip를 이용하여 자동으로 설치
- 별도의 API 키 없이 실행 가능하도록 구성
- Windows와 macOS에서 모두 실행할 수 있도록 pathlib 사용

**3. 데이터 처리 및 저장**
- 날짜 인덱스를 일반 컬럼으로 변환
- 날짜 형식을 YYYY-MM-DD로 통일
- Python 소스코드가 위치한 경로에 data 폴더 자동 생성
- 파일명은 '종목코드_종목명.csv' 형식으로 지정
- Excel에서 한글이 깨지지 않도록 UTF-8-SIG 인코딩 적용
- 불필요한 행 인덱스는 저장하지 않음
- 동일한 파일이 존재하면 최신 데이터로 덮어쓰기

**4. 실행 결과 출력**
- 저장된 파일의 전체 경로
- 수집된 데이터의 총 행 수
- 실제 데이터 수집 시작일과 종료일
- 최근 5거래일의 주가 데이터
- 데이터 수집 결과가 비어 있을 경우 오류 메시지 출력 후 종료

**5. 코드 작성 조건**
- main() 함수를 중심으로 구성
- if __name__ == "__main__": 구조 적용
- 주요 기능에 대한 한국어 주석 작성
- 불필요하게 복잡한 기능은 추가하지 않음
- 복사하여 바로 실행할 수 있는 완성된 Python 코드로 제공 
'''

import subprocess
import sys
from datetime import date
from pathlib import Path

# FinanceDataReader가 없으면 자동 설치
try:
    import FinanceDataReader as fdr
except ImportError:
    print("finance-datareader가 없어 설치합니다...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "finance-datareader"])
    import FinanceDataReader as fdr

CODE = "005930"
NAME = "삼성전자"
START = "2020-01-01"          # 수집 시작일 (원하는 날짜로 변경)
END = date.today().strftime("%Y-%m-%d")   # 오늘 날짜
DATA_DIR = Path(__file__).resolve().parent / "data"   # 소스코드 위치 기준 ./data


def main():
    df = fdr.DataReader(CODE, START, END)
    if df.empty:
        raise SystemExit("데이터를 받지 못했습니다. 네트워크 또는 라이브러리 버전을 확인하세요.")

    df = df.reset_index()                 # 날짜 인덱스를 컬럼으로
    df["Date"] = df["Date"].dt.strftime("%Y-%m-%d")

    DATA_DIR.mkdir(parents=True, exist_ok=True)   # data 폴더가 없으면 생성
    filepath = DATA_DIR / f"{CODE}_{NAME}.csv"
    df.to_csv(filepath, index=False, encoding="utf-8-sig")  # 엑셀에서 한글 안 깨지게

    print(f"저장 완료: {filepath} (총 {len(df)}행, {df['Date'].iloc[0]} ~ {df['Date'].iloc[-1]})")
    print("\n[최근 5거래일]")
    print(df.tail(5).to_string(index=False))


if __name__ == "__main__":
    main()