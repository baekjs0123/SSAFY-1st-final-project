#!/usr/bin/env python
"""
테스트용 데이터를 생성하는 스크립트
"""

import os
import sys
import django

# Django 설정
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'right_now.settings')
django.setup()

from django.contrib.auth import get_user_model
from finance.models import DepositProducts, DepositOptions, UserSubscription

User = get_user_model()

def create_test_data():
    """테스트용 데이터 생성"""
    
    # 1. 테스트 사용자 생성 (이미 있으면 조회)
    user, created = User.objects.get_or_create(
        username='testuser',
        defaults={
            'email': 'testuser@example.com',
            'password': 'pbkdf2_sha256$600000$dummy$dummy'  # 더미 해시
        }
    )
    
    if created:
        user.set_password('testpass123')
        user.save()
        print(f"✓ 테스트 사용자 생성: {user.username} ({user.email})")
    else:
        print(f"✓ 테스트 사용자 존재: {user.username} ({user.email})")
    
    # 2. 기존 예금 상품 조회 (첫 번째 상품 사용)
    deposit_product = DepositProducts.objects.first()
    if not deposit_product:
        print("❌ 예금 상품이 없습니다. 먼저 데이터를 로드해주세요.")
        return
    
    print(f"✓ 사용할 예금 상품: {deposit_product.fin_prdt_nm} ({deposit_product.fin_prdt_cd})")
    
    # 3. 해당 상품의 옵션 조회
    deposit_option = DepositOptions.objects.filter(product=deposit_product).first()
    if not deposit_option:
        print("❌ 해당 상품의 옵션이 없습니다.")
        return
    
    print(f"✓ 사용할 예금 옵션: {deposit_option.save_trm}개월, 기본금리={deposit_option.intr_rate}%, 최고금리={deposit_option.intr_rate2}%")
    
    # 4. 사용자 가입 정보 생성 (이미 있으면 조회)
    subscription, created = UserSubscription.objects.get_or_create(
        user=user,
        product_code=deposit_product.fin_prdt_cd,
        product_type='deposit',
        save_term=deposit_option.save_trm,
        defaults={
            'product_name': deposit_product.fin_prdt_nm,
            'bank_name': deposit_product.kor_co_nm,
            'interest_rate': deposit_option.intr_rate,
            'max_interest_rate': deposit_option.intr_rate2,
        }
    )
    
    if created:
        print(f"✓ 사용자 가입 정보 생성: {user.username} → {deposit_product.fin_prdt_nm}")
    else:
        print(f"✓ 사용자 가입 정보 존재: {user.username} → {deposit_product.fin_prdt_nm}")
    
    # 5. 현재 상태 요약
    print("\n=== 현재 테스트 데이터 상태 ===")
    print(f"사용자: {user.username} ({user.email})")
    print(f"상품: {deposit_product.fin_prdt_nm}")
    print(f"은행: {deposit_product.kor_co_nm}")
    print(f"상품코드: {deposit_product.fin_prdt_cd}")
    print(f"저축기간: {deposit_option.save_trm}개월")
    print(f"현재 기본금리: {deposit_option.intr_rate}%")
    print(f"현재 최고금리: {deposit_option.intr_rate2}%")
    print(f"옵션 ID: {deposit_option.pk}")
    
    print("\n=== 테스트 방법 ===")
    print("1. Django Admin에 로그인: http://127.0.0.1:8000/admin/")
    print("2. Finance > Deposit options 메뉴로 이동")
    print(f"3. ID={deposit_option.pk} 옵션의 금리를 수정")
    print("4. 터미널에서 이메일 발송 로그 확인")
    
    return user, deposit_product, deposit_option, subscription

if __name__ == '__main__':
    create_test_data() 