# 365일 데이터 기반 주식 분석 시스템 업그레이드

## 📊 개요

금융위원회 API 응답 구조를 기반으로 365일간의 주식 데이터를 분석하여 정교한 매수/매도 추천을 제공하는 시스템으로 업그레이드되었습니다.

## 🎯 주요 개선사항

### 1. 365일 데이터 분석
- **기존**: 30일 데이터 기반 단순 분석
- **개선**: 365일(1년) 데이터 기반 종합 분석
- **효과**: 52주 최고/최저가, 장기 트렌드 분석 가능

### 2. 고도화된 기술적 분석
```python
# 52주 최고/최저가 기반 가격 위치 분석
price_position = (current_price - year_low) / (year_high - year_low)

# 거래량 분석 (최근 20일 평균 대비)
volume_ratio = current_volume / avg_volume

# 변동성 기반 매수/매도가 조정
if volatility < 3.0:  # 변동성 낮음
    buy_candidates.append(current_price * 0.97)  # 3% 아래
elif volatility < 7.0:  # 변동성 보통
    buy_candidates.append(current_price * 0.95)  # 5% 아래
else:  # 변동성 높음
    buy_candidates.append(current_price * 0.92)  # 8% 아래
```

### 3. AI 신뢰도 스코어링 시스템
- **가격 위치별 전략 결정**:
  - 저가권 (0-30%): BUY 전략, 신뢰도 +20%
  - 중간권 (30-70%): HOLD 전략, 신뢰도 +10%
  - 고가권 (70-100%): SELL 전략, 신뢰도 +15%

- **거래량 기반 신뢰도 조정**:
  - 거래량 1.5배 이상: 신뢰도 +10%

### 4. 종합적인 투자 전략 제시
```python
return {
    'buy_price': int(buy_price),           # 추천 매수가
    'sell_price': int(sell_price),         # 추천 매도가
    'current_price': int(current_price),   # 현재가
    'year_high': int(year_high),           # 52주 최고가
    'year_low': int(year_low),             # 52주 최저가
    'support_level': int(support_level),   # 지지선
    'resistance_level': int(resistance_level), # 저항선
    'ma5': int(ma5),                       # 5일 이동평균
    'ma20': int(ma20),                     # 20일 이동평균
    'volatility': volatility,              # 변동성 (%)
    'volume_ratio': round(volume_ratio, 2), # 거래량 비율
    'price_position': round(price_position * 100, 1), # 가격 위치 (%)
    'strategy': strategy,                  # 투자 전략 (buy/hold/sell)
    'confidence': confidence,              # 신뢰도 (%)
    'analysis': analysis,                  # 분석 텍스트
    'recommendation_reason': reason        # 추천 이유
}
```

## 🔧 API 구조 개선

### 금융위원회 API 응답 구조 준수
```json
{
  "response": {
    "header": {
      "resultCode": "00",
      "resultMsg": "NORMAL_SERVICE"
    },
    "body": {
      "numOfRows": "365",
      "pageNo": "1",
      "totalCount": "365",
      "items": {
        "item": [
          {
            "itmsNm": "삼성전자",      // 종목명
            "mrktCtg": "KOSPI",       // 시장구분
            "clpr": "70000",          // 종가
            "vs": "1000",             // 전일대비
            "fltRt": "1.45",          // 등락률
            "mkp": "69500",           // 시가
            "hipr": "70500",          // 고가
            "lopr": "69000",          // 저가
            "trqu": "15000000",       // 거래량
            "trPrc": "1050000000000", // 거래대금
            "lstgStCnt": "5969782550", // 상장주식수
            "basDt": "20250526",      // 기준일자
            "srtnCd": "005930",       // 단축코드
            "isinCd": "KR7005930003", // ISIN코드
            "mrktTotAmt": "417000000000000" // 시가총액
          }
        ]
      }
    }
  }
}
```

### Mock 데이터 시스템
실제 API 키가 없거나 오류 발생 시 Mock 데이터를 사용하여 시스템이 중단되지 않도록 구현:

```python
class MockFSCStockData:
    def __init__(self):
        self.major_stocks = {
            '005930': {'name': '삼성전자', 'base_price': 70000, 'volatility': 0.02},
            '000660': {'name': 'SK하이닉스', 'base_price': 120000, 'volatility': 0.03},
            # ... 더 많은 주요 종목들
        }
    
    def generate_price_history(self, symbol: str, days: int = 365):
        # 365일간의 실제적인 가격 변동 시뮬레이션
        # 랜덤워크 + 트렌드 + 변동성 고려
```

## 📈 분석 결과 예시

### 삼성전자 (005930) 분석 결과
```
종목명: 삼성전자
시장: KOSPI
분석 기간: 261일간 데이터
데이터 품질: excellent
현재가: 82,940원
52주 최고가: 84,032원
52주 최저가: 57,415원
추천 매수가: 69,356원
추천 매도가: 87,087원
투자 전략: sell
신뢰도: 65%
가격 위치: 95.9% (52주 기준)
변동성: 1.54%
거래량 비율: 1.15
분석: 강한 상승 추세, 52주 최고가 근처 (주의 필요), 안정적 움직임
추천 이유: 현재가 82,940원 기준으로 52주 가격대의 95.9% 위치에 있습니다. SELL 전략을 65% 신뢰도로 추천합니다.
```

## 🚀 사용 방법

### 1. 주식 검색 (365개 결과)
```python
service = StockDataService()
results = service.search_stocks("삼성")  # 365개 결과 중 관련 종목 필터링
```

### 2. 가격 분석 (365일 데이터)
```python
analysis = service.get_price_analysis("005930", days=365)
```

### 3. 테스트 실행
```bash
# 가상환경 활성화
source venv/Scripts/activate  # Windows: . venv/Scripts/activate

# 테스트 실행
python test_stock_analysis.py
```

## 🎉 테스트 결과

✅ **주식 검색**: 365개 결과에서 정확한 필터링  
✅ **가격 분석**: 261일간 데이터로 정교한 분석  
✅ **매수/매도 추천**: 다중 지표 기반 추천가 계산  
✅ **투자 전략**: 가격 위치별 BUY/HOLD/SELL 전략  
✅ **신뢰도 스코어**: 60-90% 범위의 신뢰도 제공  

## 🔮 향후 개선 계획

1. **실시간 데이터 연동**: 실제 금융위원회 API 키 등록 시 실시간 데이터 사용
2. **머신러닝 모델**: 과거 추천 성과 기반 모델 학습
3. **포트폴리오 분석**: 여러 종목 조합 최적화
4. **리스크 관리**: VaR(Value at Risk) 계산
5. **백테스팅**: 과거 데이터 기반 전략 검증

---

**개발 완료일**: 2025년 5월 26일  
**개발자**: AI Assistant  
**버전**: v2.0 (365일 데이터 기반) 