#!/usr/bin/env python
import os
import sys
import django

# Django 설정
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'right_now.settings')
django.setup()

def test_mock_data():
    print("=== Mock 데이터 테스트 ===")
    
    from stock_recommendations.mock_data import mock_data_generator
    
    # 삼성 검색
    results = mock_data_generator.search_stocks_by_name("삼성")
    print(f"삼성 검색 결과: {len(results)}개")
    
    for result in results:
        print(f"- {result.get('itmsNm')} ({result.get('srtnCd')}): {result.get('clpr')}원")

def test_service():
    print("\n=== Service 테스트 ===")
    
    from stock_recommendations.services import StockDataService
    
    service = StockDataService()
    
    try:
        results = service.search_stocks("삼성")
        print(f"Service 검색 결과: {len(results)}개")
        
        for result in results:
            print(f"- {result.get('description')} ({result.get('symbol')}): {result.get('current_price')}원")
    except Exception as e:
        print(f"Service 오류: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_mock_data()
    test_service() 