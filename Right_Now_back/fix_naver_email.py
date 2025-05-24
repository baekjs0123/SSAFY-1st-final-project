#!/usr/bin/env python
"""
네이버 이메일 설정 문제 해결 스크립트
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

def check_naver_settings():
    """네이버 이메일 설정 확인"""
    print("🔍 네이버 이메일 설정 확인")
    print("=" * 50)
    print(f"EMAIL_BACKEND: {settings.EMAIL_BACKEND}")
    print(f"EMAIL_HOST: {settings.EMAIL_HOST}")
    print(f"EMAIL_PORT: {settings.EMAIL_PORT}")
    print(f"EMAIL_HOST_USER: {settings.EMAIL_HOST_USER}")
    print(f"EMAIL_HOST_PASSWORD: {'*' * len(settings.EMAIL_HOST_PASSWORD) if settings.EMAIL_HOST_PASSWORD else 'None'}")
    print(f"EMAIL_USE_TLS: {settings.EMAIL_USE_TLS}")
    print(f"EMAIL_USE_SSL: {settings.EMAIL_USE_SSL}")
    print(f"DEFAULT_FROM_EMAIL: {settings.DEFAULT_FROM_EMAIL}")
    print()

def naver_setup_guide():
    """네이버 설정 가이드"""
    print("📧 네이버 이메일 설정 가이드")
    print("=" * 50)
    print()
    print("1. 네이버 메일 환경설정")
    print("   - 네이버 메일(mail.naver.com) 로그인")
    print("   - 우측 상단 톱니바퀴 아이콘 > 환경설정")
    print("   - POP3/IMAP 설정")
    print("   - 'POP3/SMTP 사용함' 체크")
    print("   - 'IMAP/SMTP 사용함' 체크")
    print()
    print("2. 네이버 2차 인증 설정")
    print("   - 네이버 로그인 > 내정보")
    print("   - 보안설정 > 2단계 인증")
    print("   - 2단계 인증 설정 완료")
    print()
    print("3. 앱 비밀번호 생성")
    print("   - 보안설정 > 어플리케이션 비밀번호")
    print("   - 새 어플리케이션 비밀번호 생성")
    print("   - 어플리케이션명: 'Right Now Django'")
    print("   - 생성된 비밀번호를 .env 파일에 입력")
    print()

def test_naver_connection():
    """네이버 연결 테스트"""
    print("🧪 네이버 SMTP 연결 테스트")
    print("=" * 50)
    
    # 네이버 설정 확인
    if settings.EMAIL_HOST != 'smtp.naver.com':
        print("❌ EMAIL_HOST가 smtp.naver.com이 아닙니다.")
        return False
    
    if settings.EMAIL_PORT != 587:
        print("❌ EMAIL_PORT가 587이 아닙니다.")
        return False
    
    if not settings.EMAIL_HOST_USER:
        print("❌ EMAIL_HOST_USER가 설정되지 않았습니다.")
        return False
    
    if not settings.EMAIL_HOST_PASSWORD:
        print("❌ EMAIL_HOST_PASSWORD가 설정되지 않았습니다.")
        return False
    
    # 실제 이메일 발송 테스트
    try:
        print("테스트 이메일 발송 중...")
        send_mail(
            subject='[Right Now] 네이버 SMTP 테스트',
            message='네이버 SMTP 설정이 정상적으로 작동합니다.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.EMAIL_HOST_USER],  # 자기 자신에게 발송
            fail_silently=False,
        )
        print("✅ 네이버 SMTP 테스트 성공!")
        print("이제 Django Admin에서 금리를 변경하면 실제 이메일이 발송됩니다.")
        return True
        
    except Exception as e:
        print(f"❌ 네이버 SMTP 테스트 실패: {str(e)}")
        print()
        print("🔧 해결 방법:")
        
        if "Username and Password not accepted" in str(e):
            print("- 네이버 앱 비밀번호를 새로 생성해주세요")
            print("- 2차 인증이 활성화되어 있는지 확인해주세요")
            print("- POP3/SMTP 설정이 활성화되어 있는지 확인해주세요")
        elif "Connection refused" in str(e):
            print("- 네트워크 연결을 확인해주세요")
            print("- 방화벽 설정을 확인해주세요")
        else:
            print("- 설정을 다시 확인해주세요")
        
        return False

def create_env_template():
    """올바른 .env 템플릿 생성"""
    print("\n📝 올바른 .env 설정 예시")
    print("=" * 50)
    print("""
# 네이버 이메일 설정
EMAIL_HOST=smtp.naver.com
EMAIL_PORT=587
EMAIL_HOST_USER=baekjs0123@naver.com
EMAIL_HOST_PASSWORD=새로생성한앱비밀번호
EMAIL_USE_TLS=True
EMAIL_USE_SSL=False
DEFAULT_FROM_EMAIL=baekjs0123@naver.com
""")

def main():
    print("🚀 네이버 이메일 설정 진단 및 수정")
    print()
    
    # 1. 현재 설정 확인
    check_naver_settings()
    
    # 2. 네이버 설정 가이드
    naver_setup_guide()
    
    # 3. 연결 테스트
    success = test_naver_connection()
    
    if not success:
        # 4. 올바른 설정 예시
        create_env_template()
        
        print("\n📋 다음 단계:")
        print("1. 위의 가이드에 따라 네이버 설정 완료")
        print("2. .env 파일에 새로 생성한 앱 비밀번호 입력")
        print("3. Django 서버 재시작")
        print("4. 이 스크립트를 다시 실행하여 테스트")

if __name__ == '__main__':
    main() 