#!/usr/bin/env python
import os
import sys
import django

# Django 설정
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'right_now.settings')
django.setup()

from stock_recommendations.models import StockSymbol

def add_major_korean_stocks():
    """주요 한국 주식 심볼을 데이터베이스에 추가"""
    
    major_stocks = [
        {'code': '005930', 'name': '삼성전자', 'exchange': 'KOSPI'},
        {'code': '000660', 'name': 'SK하이닉스', 'exchange': 'KOSPI'},
        {'code': '035420', 'name': 'NAVER', 'exchange': 'KOSPI'},
        {'code': '035720', 'name': '카카오', 'exchange': 'KOSPI'},
        {'code': '005380', 'name': '현대차', 'exchange': 'KOSPI'},
        {'code': '051910', 'name': 'LG화학', 'exchange': 'KOSPI'},
        {'code': '207940', 'name': '삼성바이오로직스', 'exchange': 'KOSPI'},
        {'code': '006400', 'name': '삼성SDI', 'exchange': 'KOSPI'},
        {'code': '012330', 'name': '현대모비스', 'exchange': 'KOSPI'},
        {'code': '028260', 'name': '삼성물산', 'exchange': 'KOSPI'},
        {'code': '068270', 'name': '셀트리온', 'exchange': 'KOSPI'},
        {'code': '096770', 'name': 'SK이노베이션', 'exchange': 'KOSPI'},
        {'code': '003550', 'name': 'LG', 'exchange': 'KOSPI'},
        {'code': '017670', 'name': 'SK텔레콤', 'exchange': 'KOSPI'},
        {'code': '030200', 'name': 'KT', 'exchange': 'KOSPI'},
        {'code': '055550', 'name': '신한지주', 'exchange': 'KOSPI'},
        {'code': '105560', 'name': 'KB금융', 'exchange': 'KOSPI'},
        {'code': '086790', 'name': '하나금융지주', 'exchange': 'KOSPI'},
        {'code': '323410', 'name': '카카오뱅크', 'exchange': 'KOSPI'},
        {'code': '377300', 'name': '카카오페이', 'exchange': 'KOSPI'},
    ]
    
    created_count = 0
    updated_count = 0
    
    for stock in major_stocks:
        symbol, created = StockSymbol.objects.get_or_create(
            symbol=stock['code'],
            defaults={
                'description': stock['name'],
                'display_symbol': stock['code'],
                'exchange': stock['exchange'],
                'type': 'Common Stock',
                'currency': 'KRW',
            }
        )
        
        if created:
            created_count += 1
            print(f"✅ 추가됨: {stock['name']} ({stock['code']})")
        else:
            # 기존 데이터 업데이트
            symbol.description = stock['name']
            symbol.exchange = stock['exchange']
            symbol.save()
            updated_count += 1
            print(f"🔄 업데이트됨: {stock['name']} ({stock['code']})")
    
    print(f"\n📊 결과:")
    print(f"   새로 추가된 종목: {created_count}개")
    print(f"   업데이트된 종목: {updated_count}개")
    print(f"   총 종목 수: {StockSymbol.objects.count()}개")

if __name__ == "__main__":
    print("🏢 주요 한국 주식 심볼 추가 중...")
    add_major_korean_stocks()
    print("✨ 완료!") 