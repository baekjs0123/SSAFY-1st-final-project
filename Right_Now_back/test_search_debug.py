#!/usr/bin/env python
"""
주식 검색 기능 디버그 스크립트
"""
import os
import sys
import django

# Django 설정
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'right_now.settings')
django.setup()

def test_mock_data_directly():
    """Mock 데이터 직접 테스트"""
    print("=== Mock 데이터 직접 테스트 ===")
    
    from stock_recommendations.mock_data import mock_data_generator
    
    # 1. search_stocks_by_name 직접 테스트
    search_term = "삼성"
    print(f"검색어: '{search_term}'")
    
    results = mock_data_generator.search_stocks_by_name(search_term)
    print(f"Mock 검색 결과: {len(results)}개")
    
    for i, result in enumerate(results):
        print(f"  {i+1}. {result.get('itmsNm')} ({result.get('srtnCd')})")
        print(f"     현재가: {result.get('clpr')}원")

def test_fsc_client():
    """FSC Client 테스트"""
    print("\n=== FSC Client 테스트 ===")
    
    from stock_recommendations.services import FSCStockAPIClient
    
    client = FSCStockAPIClient()
    search_term = "삼성"
    print(f"검색어: '{search_term}'")
    
    results = client.search_stock_by_name(search_term)
    print(f"FSC Client 검색 결과: {len(results)}개")
    
    for i, result in enumerate(results):
        print(f"  {i+1}. {result.get('itmsNm')} ({result.get('srtnCd')})")
        print(f"     현재가: {result.get('clpr')}원")

def test_stock_data_service():
    """Stock Data Service 테스트"""
    print("\n=== Stock Data Service 테스트 ===")
    
    from stock_recommendations.services import StockDataService
    
    service = StockDataService()
    search_term = "삼성"
    print(f"검색어: '{search_term}'")
    
    try:
        results = service.search_stocks(search_term)
        print(f"Service 검색 결과: {len(results)}개")
        
        for i, result in enumerate(results):
            print(f"  {i+1}. {result.get('description')} ({result.get('symbol')})")
            print(f"     현재가: {result.get('current_price')}원")
            print(f"     출처: {result.get('source')}")
            
    except Exception as e:
        print(f"Service 검색 오류: {e}")
        import traceback
        traceback.print_exc()

def test_api_view():
    """API View 테스트"""
    print("\n=== API View 테스트 (Django Client) ===")
    
    from django.test import Client
    from django.urls import reverse
    import json
    
    client = Client()
    
    try:
        # 주식 검색 API 호출
        response = client.get('/api/stock-recommendations/search/', {'query': '삼성'})
        print(f"API 응답 상태: {response.status_code}")
        print(f"API 응답 헤더: {dict(response.headers)}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"API 응답 데이터:")
            print(json.dumps(data, ensure_ascii=False, indent=2))
        else:
            print(f"API 응답 내용: {response.content.decode('utf-8')}")
            
    except Exception as e:
        print(f"API View 테스트 오류: {e}")
        import traceback
        traceback.print_exc()

def test_database_stocks():
    """데이터베이스 주식 데이터 테스트"""
    print("\n=== 데이터베이스 주식 데이터 테스트 ===")
    
    from stock_recommendations.models import StockSymbol
    
    # 주요 종목 추가
    major_stocks = [
        {'code': '005930', 'name': '삼성전자'},
        {'code': '000660', 'name': 'SK하이닉스'},
        {'code': '035420', 'name': 'NAVER'},
        {'code': '035720', 'name': '카카오'},
        {'code': '005380', 'name': '현대차'},
    ]
    
    created_count = 0
    for stock in major_stocks:
        symbol, created = StockSymbol.objects.get_or_create(
            symbol=stock['code'],
            defaults={
                'description': stock['name'],
                'display_symbol': stock['code'],
                'exchange': 'KOSPI',
                'type': 'Common Stock',
                'currency': 'KRW',
            }
        )
        if created:
            created_count += 1
            print(f"  추가됨: {stock['name']} ({stock['code']})")
    
    print(f"데이터베이스에 {created_count}개 새 종목 추가")
    
    # 검색 테스트
    search_term = "삼성"
    from django.db import models
    
    db_results = StockSymbol.objects.filter(
        models.Q(symbol__icontains=search_term) | 
        models.Q(description__icontains=search_term)
    )
    
    print(f"DB 검색 결과 ('{search_term}'): {db_results.count()}개")
    for result in db_results:
        print(f"  - {result.description} ({result.symbol})")

if __name__ == "__main__":
    print("🔍 주식 검색 기능 디버그")
    print("=" * 60)
    
    test_database_stocks()
    test_mock_data_directly()
    test_fsc_client()
    test_stock_data_service()
    test_api_view()
    
    print("\n" + "=" * 60)
    print("🎉 디버그 완료!") 