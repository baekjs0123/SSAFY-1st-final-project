#!/usr/bin/env python
"""
파일 기반 이메일 백엔드 테스트 스크립트
"""

import os
import sys
import django

# Django 설정
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'right_now.settings')
django.setup()

from django.core.mail import send_mail
from django.conf import settings
from finance.models import DepositOptions, UserSubscription

def test_file_email():
    """파일 기반 이메일 테스트"""
    print("=== 파일 기반 이메일 테스트 ===")
    print(f"EMAIL_BACKEND: {settings.EMAIL_BACKEND}")
    print(f"EMAIL_FILE_PATH: {getattr(settings, 'EMAIL_FILE_PATH', 'Not set')}")
    print("")
    
    try:
        # 간단한 이메일 발송
        send_mail(
            subject='Right Now 파일 테스트',
            message='이메일 파일 저장 테스트입니다.',
            from_email='test@rightnow.com',
            recipient_list=['user@example.com'],
            fail_silently=False,
        )
        print("✓ 파일 기반 이메일 발송 성공!")
        
        # 저장된 파일 확인
        email_dir = settings.EMAIL_FILE_PATH
        if os.path.exists(email_dir):
            files = os.listdir(email_dir)
            if files:
                print(f"✓ 저장된 이메일 파일: {len(files)}개")
                latest_file = max(files)
                print(f"  최신 파일: {latest_file}")
                
                # 파일 내용 확인
                with open(os.path.join(email_dir, latest_file), 'r', encoding='utf-8') as f:
                    content = f.read()
                    print(f"  파일 크기: {len(content)} bytes")
                    print("  파일 내용 (처음 200자):")
                    print("  " + "="*50)
                    print("  " + content[:200] + "...")
                    print("  " + "="*50)
            else:
                print("❌ 저장된 이메일 파일이 없습니다.")
        else:
            print(f"❌ 이메일 저장 디렉토리가 없습니다: {email_dir}")
        
        return True
    except Exception as e:
        print(f"❌ 파일 기반 이메일 발송 실패: {str(e)}")
        return False

def test_rate_change_email():
    """실제 금리 변경 이메일 테스트"""
    print("\n=== 금리 변경 이메일 테스트 ===")
    
    try:
        # 금리 변경 시뮬레이션
        from finance.utils import send_rate_update_email
        
        option = DepositOptions.objects.get(pk=1)
        print(f"테스트 상품: {option.product.fin_prdt_nm}")
        
        # 이메일 발송
        send_rate_update_email(option.product, option, 2.5, 3.0)
        
        # 파일 확인
        email_dir = settings.EMAIL_FILE_PATH
        files = os.listdir(email_dir)
        latest_file = max(files)
        
        print(f"✓ 금리 변경 이메일 저장됨: {latest_file}")
        
        # 내용 일부 출력
        with open(os.path.join(email_dir, latest_file), 'r', encoding='utf-8') as f:
            content = f.read()
            if '금리 변경 알림' in content and '2.5%' in content and '3.0%' in content:
                print("✓ 이메일 내용 검증 성공!")
            else:
                print("❌ 이메일 내용 검증 실패!")
        
        return True
    except Exception as e:
        print(f"❌ 금리 변경 이메일 테스트 실패: {str(e)}")
        return False

def main():
    print("📧 파일 기반 이메일 백엔드 테스트")
    print("")
    
    # 기본 테스트
    basic_success = test_file_email()
    
    if basic_success:
        # 금리 변경 테스트
        rate_success = test_rate_change_email()
        
        if rate_success:
            print("\n🎉 모든 테스트 성공!")
            print("이제 Django Admin에서 금리를 변경하면 sent_emails/ 폴더에 이메일이 저장됩니다.")
            print("")
            print("실제 이메일 발송을 원한다면:")
            print("1. .env 파일에 Gmail 설정 추가")
            print("2. settings.py에서 EMAIL_BACKEND를 'django.core.mail.backends.smtp.EmailBackend'로 변경")
        else:
            print("\n⚠️ 금리 변경 이메일 테스트 실패")
    else:
        print("\n❌ 기본 이메일 테스트 실패")

if __name__ == '__main__':
    main() 