#!/usr/bin/env python
"""
365일 데이터 기반 주식 분석 테스트 스크립트
"""
import os
import sys
import django

# Django 설정
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'right_now.settings')
django.setup()

from stock_recommendations.services import StockDataService, FSCStockAPIClient, StockPriceAnalyzer
import json
from datetime import datetime

def test_search_stocks():
    """주식 검색 테스트 (365개 결과)"""
    print("=== 주식 검색 테스트 (365개 결과) ===")
    
    try:
        service = StockDataService()
        
        # 테스트 검색어들
        search_terms = ["삼성", "SK", "LG", "현대", "카카오"]
        
        for term in search_terms:
            print(f"\n검색어: '{term}'")
            results = service.search_stocks(term)
            print(f"검색 결과: {len(results)}개")
            
            # 상위 3개 결과 출력
            for i, result in enumerate(results[:3]):
                print(f"  {i+1}. {result.get('description', 'N/A')} ({result.get('symbol', 'N/A')})")
                print(f"     현재가: {result.get('current_price', 'N/A')}원")
                print(f"     등락률: {result.get('change_rate', 'N/A')}%")
                
    except Exception as e:
        print(f"검색 테스트 실패: {e}")

def test_price_analysis():
    """가격 분석 테스트 (365일 데이터)"""
    print("\n=== 가격 분석 테스트 (365일 데이터) ===")
    
    try:
        service = StockDataService()
        
        # 주요 종목들 테스트
        test_symbols = [
            "005930",  # 삼성전자
            "000660",  # SK하이닉스
            "035420",  # NAVER
            "035720",  # 카카오
            "005380"   # 현대차
        ]
        
        for symbol in test_symbols:
            print(f"\n종목: {symbol}")
            analysis = service.get_price_analysis(symbol, days=365)
            
            if 'error' in analysis:
                print(f"  오류: {analysis['error']}")
                continue
                
            print(f"  종목명: {analysis.get('stock_name', 'N/A')}")
            print(f"  시장: {analysis.get('market', 'N/A')}")
            print(f"  분석 기간: {analysis.get('analysis_period', 'N/A')}")
            print(f"  데이터 품질: {analysis.get('data_quality', 'N/A')}")
            print(f"  현재가: {analysis.get('current_price', 0):,}원")
            print(f"  52주 최고가: {analysis.get('year_high', 0):,}원")
            print(f"  52주 최저가: {analysis.get('year_low', 0):,}원")
            print(f"  추천 매수가: {analysis.get('buy_price', 0):,}원")
            print(f"  추천 매도가: {analysis.get('sell_price', 0):,}원")
            print(f"  투자 전략: {analysis.get('strategy', 'N/A')}")
            print(f"  신뢰도: {analysis.get('confidence', 0)}%")
            print(f"  가격 위치: {analysis.get('price_position', 0)}% (52주 기준)")
            print(f"  변동성: {analysis.get('volatility', 0)}%")
            print(f"  거래량 비율: {analysis.get('volume_ratio', 0)}")
            print(f"  분석: {analysis.get('analysis', 'N/A')}")
            print(f"  추천 이유: {analysis.get('recommendation_reason', 'N/A')}")
            
    except Exception as e:
        print(f"분석 테스트 실패: {e}")

def test_api_direct():
    """FSC API 직접 호출 테스트"""
    print("\n=== FSC API 직접 호출 테스트 ===")
    
    try:
        client = FSCStockAPIClient()
        
        # 검색 테스트
        print("1. 주식 검색 테스트")
        search_results = client.search_stock_by_name("삼성전자", num_of_rows=365)
        print(f"   검색 결과: {len(search_results)}개")
        
        if search_results:
            first_result = search_results[0]
            print(f"   첫 번째 결과: {first_result.get('itmsNm')} ({first_result.get('srtnCd')})")
            
            # 가격 데이터 조회 테스트
            symbol = first_result.get('srtnCd')
            print(f"\n2. 가격 데이터 조회 테스트 ({symbol})")
            price_data = client.get_stock_price_info(symbol, num_of_rows=365)
            
            response_body = price_data.get('response', {}).get('body', {})
            items = []
            if response_body.get('items'):
                items_data = response_body['items']
                if isinstance(items_data, dict) and 'item' in items_data:
                    items = items_data['item']
                    if isinstance(items, dict):
                        items = [items]
                elif isinstance(items_data, list):
                    items = items_data
            
            print(f"   가격 데이터 포인트: {len(items)}개")
            
            if items:
                latest = items[0]
                print(f"   최신 데이터:")
                print(f"     - 기준일: {latest.get('basDt')}")
                print(f"     - 종가: {latest.get('clpr')}원")
                print(f"     - 전일대비: {latest.get('vs')}원 ({latest.get('fltRt')}%)")
                print(f"     - 거래량: {latest.get('trqu'):,}주")
                
                # 분석 테스트
                print(f"\n3. 기술적 분석 테스트")
                analyzer = StockPriceAnalyzer()
                recommendations = analyzer.generate_recommendations(symbol, items)
                
                print(f"   분석 결과:")
                print(f"     - 추천 매수가: {recommendations.get('buy_price', 0):,}원")
                print(f"     - 추천 매도가: {recommendations.get('sell_price', 0):,}원")
                print(f"     - 투자 전략: {recommendations.get('strategy')}")
                print(f"     - 신뢰도: {recommendations.get('confidence')}%")
                print(f"     - 분석: {recommendations.get('analysis')}")
        
    except Exception as e:
        print(f"API 테스트 실패: {e}")

def main():
    """메인 테스트 함수"""
    print("💹 365일 데이터 기반 주식 분석 시스템 테스트")
    print("=" * 60)
    
    # 환경 변수 확인
    api_key = os.getenv('FSC_STOCK_QUOTE_API_KEY')
    if not api_key:
        print("❌ FSC_STOCK_QUOTE_API_KEY 환경 변수가 설정되지 않았습니다.")
        print("   .env 파일에 API 키를 설정해주세요.")
        return
    
    print(f"✅ API Key 확인됨: {api_key[:10]}...")
    
    # 테스트 실행
    test_search_stocks()
    test_price_analysis()
    test_api_direct()
    
    print("\n" + "=" * 60)
    print("🎉 테스트 완료!")
    print("\n✨ 주요 개선사항:")
    print("   📊 365일간의 주식 데이터 분석")
    print("   📈 52주 최고/최저가 기반 가격 위치 분석")
    print("   🎯 변동성과 거래량을 고려한 정교한 매수/매도 추천")
    print("   🧠 AI 신뢰도 스코어링 시스템")
    print("   📋 종합적인 투자 전략 제시")

if __name__ == "__main__":
    main() 