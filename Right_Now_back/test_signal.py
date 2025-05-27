#!/usr/bin/env python
"""
시그널 동작을 직접 테스트하는 스크립트
"""
#
import os
import sys
import django

# Django 설정
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'right_now.settings')
django.setup()

from finance.models import DepositOptions, UserSubscription
from django.contrib.auth import get_user_model

User = get_user_model()

def test_rate_change():
    """금리 변경 테스트"""
    
    print("=== 금리 변경 시그널 테스트 시작 ===")
    
    # 1. 기존 데이터 확인
    option = DepositOptions.objects.get(pk=1)  # ID=1 옵션 사용
    print(f"테스트 대상 옵션: {option.product.fin_prdt_nm}")
    print(f"현재 기본금리: {option.intr_rate}%")
    print(f"현재 최고금리: {option.intr_rate2}%")
    
    # 2. 가입자 확인
    subscriptions = UserSubscription.objects.filter(
        product_code=option.product.fin_prdt_cd,
        product_type='deposit',
        save_term=option.save_trm
    )
    print(f"가입자 수: {subscriptions.count()}명")
    for sub in subscriptions:
        print(f"  - {sub.user.username} ({sub.user.email})")
    
    if subscriptions.count() == 0:
        print("❌ 가입자가 없습니다!")
        return
    
    # 3. 금리 변경 (기본금리)
    print("\n--- 기본금리 변경 테스트 ---")
    old_rate = option.intr_rate
    new_rate = old_rate + 0.1  # 0.1% 증가
    
    print(f"기본금리 변경: {old_rate}% → {new_rate}%")
    option.intr_rate = new_rate
    option.save()
    print("✓ 기본금리 변경 완료")
    
    # 4. 금리 변경 (최고금리)
    print("\n--- 최고금리 변경 테스트 ---")
    old_rate2 = option.intr_rate2
    new_rate2 = old_rate2 + 0.1  # 0.1% 증가
    
    print(f"최고금리 변경: {old_rate2}% → {new_rate2}%")
    option.intr_rate2 = new_rate2
    option.save()
    print("✓ 최고금리 변경 완료")
    
    print("\n=== 시그널 테스트 완료 ===")
    print("콘솔에 이메일 내용이 출력되었는지 확인하세요!")

if __name__ == '__main__':
    test_rate_change() 