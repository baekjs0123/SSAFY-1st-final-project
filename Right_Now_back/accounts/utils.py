from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.html import strip_tags
import logging

logger = logging.getLogger(__name__)


def send_verification_email(user, verification_code):
    """이메일 인증 코드 발송"""
    try:
        subject = '[Right Now] 로그인 인증 코드'
        
        # HTML 이메일 템플릿
        html_message = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{ font-family: 'Noto Sans KR', Arial, sans-serif; margin: 0; padding: 0; background-color: #f8f9fa; }}
                .container {{ max-width: 600px; margin: 0 auto; background-color: white; }}
                .header {{ background: linear-gradient(135deg, #6366f1, #a855f7); padding: 30px; text-align: center; }}
                .header h1 {{ color: white; margin: 0; font-size: 28px; }}
                .content {{ padding: 40px 30px; }}
                .verification-code {{ 
                    background: linear-gradient(135deg, #6366f1, #a855f7);
                    color: white;
                    font-size: 36px;
                    font-weight: bold;
                    text-align: center;
                    padding: 20px;
                    margin: 30px 0;
                    border-radius: 10px;
                    letter-spacing: 8px;
                }}
                .warning {{ 
                    background-color: #fff3cd;
                    border: 1px solid #ffeaa7;
                    color: #856404;
                    padding: 15px;
                    border-radius: 5px;
                    margin: 20px 0;
                }}
                .footer {{ background-color: #f8f9fa; padding: 20px; text-align: center; color: #6c757d; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🔐 Right Now 로그인 인증</h1>
                </div>
                <div class="content">
                    <h2>안녕하세요, {user.username}님!</h2>
                    <p>Right Now에 로그인하기 위한 인증 코드를 보내드립니다.</p>
                    
                    <div class="verification-code">
                        {verification_code}
                    </div>
                    
                    <p><strong>위 6자리 숫자를 로그인 페이지에 입력해주세요.</strong></p>
                    
                    <div class="warning">
                        <strong>⚠️ 보안 안내</strong><br>
                        • 이 코드는 <strong>5분 후</strong> 자동으로 만료됩니다.<br>
                        • 본인이 요청하지 않은 경우, 이 이메일을 무시하고 비밀번호를 변경해주세요.<br>
                        • 인증 코드를 타인과 공유하지 마세요.
                    </div>
                    
                    <p>Right Now를 이용해주셔서 감사합니다.</p>
                </div>
                <div class="footer">
                    <p>© 2024 Right Now Finance. All rights reserved.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        # 텍스트 버전
        text_message = f"""
        Right Now 로그인 인증 코드
        
        안녕하세요, {user.username}님!
        
        로그인 인증 코드: {verification_code}
        
        위 6자리 숫자를 로그인 페이지에 입력해주세요.
        
        주의사항:
        - 이 코드는 5분 후 자동으로 만료됩니다.
        - 본인이 요청하지 않은 경우, 이 이메일을 무시하고 비밀번호를 변경해주세요.
        - 인증 코드를 타인과 공유하지 마세요.
        
        Right Now Finance
        """
        
        send_mail(
            subject=subject,
            message=text_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            html_message=html_message,
            fail_silently=False,
        )
        
        logger.info(f"인증 이메일 발송 성공: {user.email}")
        return True
        
    except Exception as e:
        logger.error(f"인증 이메일 발송 실패 ({user.email}): {str(e)}")
        return False 