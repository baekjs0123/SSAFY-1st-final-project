#!/usr/bin/env python
"""
반응형 이메일 템플릿 테스트 스크립트
"""

import os
import sys
import django

# Django 설정
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'right_now.settings')
django.setup()

from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings

def test_responsive_template():
    """반응형 HTML 이메일 템플릿 테스트"""
    print("🧪 반응형 이메일 템플릿 테스트")
    print("=" * 50)
    
    # 다양한 테스트 시나리오
    test_scenarios = [
        {
            'name': '금리 상승 시나리오',
            'user': {'username': 'testuser2'},
            'product': {
                'fin_prdt_nm': 'NH고향사랑기부예금',
                'kor_co_nm': '농협은행주식회사',
                'fin_prdt_cd': '10-003-1387-0001'
            },
            'old_rate': 3.1,
            'new_rate': 4.1,
        },
        {
            'name': '금리 하락 시나리오',
            'user': {'username': 'baekjs0123'},
            'product': {
                'fin_prdt_nm': 'LIVE정기예금',
                'kor_co_nm': '부산은행',
                'fin_prdt_cd': '01030500510002'
            },
            'old_rate': 2.8,
            'new_rate': 2.3,
        }
    ]
    
    for i, scenario in enumerate(test_scenarios, 1):
        print(f"\n--- 테스트 {i}: {scenario['name']} ---")
        
        try:
            # 템플릿 렌더링
            text_content = render_to_string('emails/rate_update.txt', scenario)
            html_content = render_to_string('emails/rate_update.html', scenario)
            
            # 이메일 생성
            email = EmailMultiAlternatives(
                subject=f'[Right Now] {scenario["product"]["fin_prdt_nm"]} 금리 변경 알림',
                body=text_content,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=['baekjs0123@naver.com']  # 실제 이메일 주소
            )
            email.attach_alternative(html_content, "text/html")
            
            # 이메일 발송
            email.send()
            
            print(f"✅ {scenario['name']} 이메일 발송 성공!")
            print(f"   상품: {scenario['product']['fin_prdt_nm']}")
            print(f"   금리: {scenario['old_rate']}% → {scenario['new_rate']}%")
            
        except Exception as e:
            print(f"❌ {scenario['name']} 이메일 발송 실패: {str(e)}")
    
    print("\n" + "=" * 50)
    print("📱 반응형 테스트 안내:")
    print("1. 네이버 메일에서 발송된 이메일을 확인하세요")
    print("2. PC 웹 브라우저에서 이메일을 열어보세요")
    print("3. 모바일에서 동일한 이메일을 열어보세요")
    print("4. 금리 변경 박스가 깔끔하게 배치되었는지 확인하세요")
    print("\n🔍 확인 사항:")
    print("- PC: 금리 박스가 가로로 나란히 배치")
    print("- 모바일: 금리 박스가 세로로 배치")
    print("- 화살표: PC에서는 좌우, 모바일에서는 상하")
    print("- 박스가 컨테이너를 벗어나지 않음")

def main():
    print("🚀 반응형 이메일 템플릿 테스트 시작")
    print(f"현재 이메일 백엔드: {settings.EMAIL_BACKEND}")
    print(f"발송 이메일: {settings.EMAIL_HOST_USER}")
    print()
    
    test_responsive_template()

if __name__ == '__main__':
    main() 