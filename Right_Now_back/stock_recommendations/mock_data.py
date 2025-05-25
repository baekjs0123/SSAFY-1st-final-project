#!/usr/bin/env python
"""
금융위원회 API 목업 데이터 생성기
실제 API 응답 구조를 기반으로 365일간의 주식 데이터를 시뮬레이션합니다.
"""
import random
import datetime
from typing import Dict, Any, List
from decimal import Decimal

class MockFSCStockData:
    """금융위원회 주식 API 목업 데이터 생성기"""
    
    def __init__(self):
        self.major_stocks = {
            '005930': {'name': '삼성전자', 'base_price': 70000, 'volatility': 0.02},
            '000660': {'name': 'SK하이닉스', 'base_price': 120000, 'volatility': 0.03},
            '035420': {'name': 'NAVER', 'base_price': 180000, 'volatility': 0.025},
            '035720': {'name': '카카오', 'base_price': 45000, 'volatility': 0.035},
            '005380': {'name': '현대차', 'base_price': 160000, 'volatility': 0.028},
            '051910': {'name': 'LG화학', 'base_price': 420000, 'volatility': 0.032},
            '207940': {'name': '삼성바이오로직스', 'base_price': 750000, 'volatility': 0.04},
            '006400': {'name': '삼성SDI', 'base_price': 410000, 'volatility': 0.035},
            '012330': {'name': '현대모비스', 'base_price': 190000, 'volatility': 0.03},
            '028260': {'name': '삼성물산', 'base_price': 105000, 'volatility': 0.025},
        }
    
    def generate_price_history(self, symbol: str, days: int = 365) -> List[Dict[str, Any]]:
        """주식의 과거 가격 히스토리 생성 (365일)"""
        if symbol not in self.major_stocks:
            # 알 수 없는 종목의 경우 기본값 사용
            stock_info = {'name': f'종목{symbol}', 'base_price': 50000, 'volatility': 0.03}
        else:
            stock_info = self.major_stocks[symbol]
        
        base_price = stock_info['base_price']
        volatility = stock_info['volatility']
        
        price_history = []
        current_price = base_price
        
        # 365일 전부터 오늘까지의 데이터 생성
        base_date = datetime.datetime.now() - datetime.timedelta(days=days-1)
        
        for i in range(days):
            date = base_date + datetime.timedelta(days=i)
            
            # 주말 제외 (실제로는 주말에 거래가 없음)
            if date.weekday() >= 5:  # 토요일(5), 일요일(6)
                continue
            
            # 가격 변동 시뮬레이션 (랜덤워크 + 트렌드)
            daily_change = random.gauss(0, volatility)
            
            # 장기 트렌드 추가 (약간의 상승 편향)
            if i > days * 0.7:  # 최근 30% 기간에 약간의 상승 트렌드
                daily_change += 0.001
            
            current_price *= (1 + daily_change)
            current_price = max(current_price, base_price * 0.3)  # 최소 30% 수준 유지
            
            # 시가, 고가, 저가 계산
            open_price = current_price * (1 + random.gauss(0, 0.005))
            high_price = max(open_price, current_price) * (1 + abs(random.gauss(0, 0.01)))
            low_price = min(open_price, current_price) * (1 - abs(random.gauss(0, 0.01)))
            
            # 거래량 계산 (변동성이 클 때 거래량 증가)
            base_volume = 1000000 + random.randint(100000, 500000)
            volume_multiplier = 1 + abs(daily_change) * 10  # 변동성이 클 때 거래량 증가
            volume = int(base_volume * volume_multiplier)
            
            # 전일 대비 계산
            if i > 0:
                prev_price = price_history[-1]['clpr']
                vs = int(current_price - prev_price)
                flt_rt = round((current_price - prev_price) / prev_price * 100, 2)
            else:
                vs = 0
                flt_rt = 0.0
            
            price_data = {
                'itmsNm': stock_info['name'],
                'mrktCtg': 'KOSPI',
                'clpr': int(current_price),  # 종가
                'vs': vs,  # 전일대비
                'fltRt': flt_rt,  # 등락률
                'mkp': int(open_price),  # 시가
                'hipr': int(high_price),  # 고가
                'lopr': int(low_price),  # 저가
                'trqu': volume,  # 거래량
                'trPrc': volume * int(current_price),  # 거래대금
                'lstgStCnt': 5969782550,  # 상장주식수 (삼성전자 기준)
                'basDt': date.strftime('%Y%m%d'),  # 기준일자
                'srtnCd': symbol,  # 단축코드
                'isinCd': f'KR7{symbol}003',  # ISIN코드
                'mrktTotAmt': volume * int(current_price) * 100  # 시가총액 (추정)
            }
            
            price_history.append(price_data)
        
        # 최신 데이터가 먼저 오도록 역순 정렬
        return price_history[::-1]
    
    def search_stocks_by_name(self, search_term: str) -> List[Dict[str, Any]]:
        """종목명으로 주식 검색 시뮬레이션"""
        results = []
        
        for symbol, info in self.major_stocks.items():
            if search_term.upper() in info['name'].upper() or search_term in symbol:
                # 최신 가격 데이터 생성
                latest_data = self.generate_price_history(symbol, 1)[0]
                
                results.append({
                    'srtnCd': symbol,
                    'itmsNm': info['name'],
                    'mrktCtg': 'KOSPI',
                    'clpr': latest_data['clpr'],
                    'vs': latest_data['vs'],
                    'fltRt': latest_data['fltRt'],
                    'mkp': latest_data['mkp'],
                    'hipr': latest_data['hipr'],
                    'lopr': latest_data['lopr'],
                    'trqu': latest_data['trqu'],
                    'trPrc': latest_data['trPrc'],
                    'basDt': latest_data['basDt'],
                    'isinCd': latest_data['isinCd'],
                    'mrktTotAmt': latest_data['mrktTotAmt']
                })
        
        return results
    
    def get_mock_api_response(self, symbol: str = None, search_term: str = None, 
                             num_of_rows: int = 365) -> Dict[str, Any]:
        """금융위원회 API 응답 구조를 모방한 Mock 응답"""
        if search_term:
            # 검색 결과
            items = self.search_stocks_by_name(search_term)
        elif symbol:
            # 특정 종목의 가격 데이터
            items = self.generate_price_history(symbol, num_of_rows)
        else:
            # 전체 종목 리스트 (상위 몇 개)
            items = []
            for symbol in list(self.major_stocks.keys())[:10]:
                latest_data = self.generate_price_history(symbol, 1)[0]
                items.append(latest_data)
        
        # API 응답 구조
        response = {
            "response": {
                "header": {
                    "resultCode": "00",
                    "resultMsg": "NORMAL_SERVICE"
                },
                "body": {
                    "numOfRows": str(num_of_rows),
                    "pageNo": "1",
                    "totalCount": str(len(items)),
                    "items": {
                        "item": items if len(items) > 1 else items[0] if items else []
                    }
                }
            }
        }
        
        return response

# 전역 Mock 인스턴스
mock_data_generator = MockFSCStockData() 