#!/usr/bin/env python
"""
실제 이메일 발송 테스트 스크립트
"""

import os
import sys
import django

# Django 설정
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'right_now.settings')
django.setup()

from django.core.mail import send_mail, EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from django.contrib.auth import get_user_model
from finance.models import DepositProducts, DepositOptions, UserSubscription

User = get_user_model()


def test_simple_email():
    """간단한 이메일 발송 테스트"""
    print("=== 간단한 이메일 발송 테스트 ===")
    
    try:
        send_mail(
            subject='Right Now 시스템 테스트 메일',
            message='이 메일은 Right Now 시스템에서 발송한 테스트 메일입니다.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=['baekjs0123@naver.com'],
            fail_silently=False,
        )
        print("✓ 간단한 이메일 발송 성공!")
        return True
    except Exception as e:
        print(f"❌ 간단한 이메일 발송 실패: {str(e)}")
        return False


def test_html_email():
    """HTML 이메일 발송 테스트"""
    print("\n=== HTML 이메일 발송 테스트 ===")
    
    try:
        # 테스트용 컨텍스트 데이터
        context = {
            'user': {'username': 'baekjs0123'},
            'product': {
                'fin_prdt_nm': '테스트 예금상품',
                'kor_co_nm': '테스트은행',
                'fin_prdt_cd': 'TEST001'
            },
            'old_rate': 2.5,
            'new_rate': 3.0,
        }
        
        # 템플릿 렌더링
        text_content = render_to_string('emails/rate_update.txt', context)
        html_content = render_to_string('emails/rate_update.html', context)
        
        # 이메일 생성 및 발송
        email = EmailMultiAlternatives(
            subject='[Right Now] 테스트 금리 변경 알림',
            body=text_content,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=['baekjs0123@naver.com']
        )
        email.attach_alternative(html_content, "text/html")
        email.send()
        
        print("✓ HTML 이메일 발송 성공!")
        return True
    except Exception as e:
        print(f"❌ HTML 이메일 발송 실패: {str(e)}")
        return False


def test_settings():
    """이메일 설정 확인"""
    print("\n=== 이메일 설정 확인 ===")
    print(f"EMAIL_BACKEND: {settings.EMAIL_BACKEND}")
    print(f"EMAIL_HOST: {settings.EMAIL_HOST}")
    print(f"EMAIL_PORT: {settings.EMAIL_PORT}")
    print(f"EMAIL_HOST_USER: {settings.EMAIL_HOST_USER}")
    print(f"EMAIL_HOST_PASSWORD: {'*' * len(settings.EMAIL_HOST_PASSWORD) if settings.EMAIL_HOST_PASSWORD else 'None'}")
    print(f"EMAIL_USE_TLS: {settings.EMAIL_USE_TLS}")
    print(f"EMAIL_USE_SSL: {settings.EMAIL_USE_SSL}")
    print(f"DEFAULT_FROM_EMAIL: {settings.DEFAULT_FROM_EMAIL}")


def test_real_rate_change():
    """실제 금리 변경 시뮬레이션"""
    print("\n=== 실제 금리 변경 시뮬레이션 ===")
    
    try:
        # 실제 데이터 조회
        option = DepositOptions.objects.get(pk=1)
        subscription = UserSubscription.objects.filter(
            product_code=option.product.fin_prdt_cd,
            product_type='deposit'
        ).first()
        
        if not subscription:
            print("❌ 가입자가 없습니다.")
            return False
        
        print(f"테스트 대상: {subscription.user.username} ({subscription.user.email})")
        print(f"상품: {option.product.fin_prdt_nm}")
        
        # 금리 변경 시뮬레이션 (실제로는 변경하지 않음)
        old_rate = option.intr_rate
        new_rate = old_rate + 0.5
        
        print(f"시뮬레이션 금리 변경: {old_rate}% → {new_rate}%")
        
        # 이메일 발송
        from finance.utils import send_rate_update_email
        send_rate_update_email(option.product, option, old_rate, new_rate)
        
        print("✓ 실제 금리 변경 이메일 발송 성공!")
        return True
        
    except Exception as e:
        print(f"❌ 실제 금리 변경 이메일 발송 실패: {str(e)}")
        return False


def main():
    """메인 테스트 함수"""
    print("🚀 이메일 발송 시스템 테스트 시작\n")
    
    # 1. 설정 확인
    test_settings()
    
    # 2. 간단한 이메일 테스트
    simple_success = test_simple_email()
    
    if simple_success:
        # 3. HTML 이메일 테스트
        html_success = test_html_email()
        
        if html_success:
            # 4. 실제 금리 변경 테스트
            real_success = test_real_rate_change()
            
            if real_success:
                print("\n🎉 모든 이메일 테스트가 성공했습니다!")
                print("이제 Django Admin에서 금리를 변경하면 실제 이메일이 발송됩니다.")
            else:
                print("\n⚠️ 실제 금리 변경 이메일 테스트에 실패했습니다.")
        else:
            print("\n⚠️ HTML 이메일 테스트에 실패했습니다.")
    else:
        print("\n❌ 기본 이메일 설정에 문제가 있습니다.")
        print("네이버 메일 설정을 확인해주세요:")
        print("1. 네이버 메일 > 환경설정 > POP3/IMAP 설정 > POP3/SMTP 사용함 체크")
        print("2. 네이버 앱 비밀번호 설정 (2차 인증 필요)")
        print("3. .env 파일의 EMAIL_HOST_PASSWORD에 앱 비밀번호 입력")
        print("4. Django 서버 재시작")
        print("5. 상세한 설정 방법은 '네이버설정가이드.md' 참조")


if __name__ == '__main__':
    main() 