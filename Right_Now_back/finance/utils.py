import logging
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from django.contrib.auth import get_user_model
from .models import UserSubscription, DepositOptions, SavingOptions

logger = logging.getLogger(__name__)

User = get_user_model()


def send_rate_update_email(product, option, old_rate, new_rate):
    """
    금리 변경 시 가입한 유저들에게 이메일을 발송하는 함수
    
    Args:
        product: 변경된 상품 (DepositProducts 또는 SavingProducts)
        option: 변경된 옵션 (DepositOptions 또는 SavingOptions)
        old_rate: 이전 금리
        new_rate: 새로운 금리
    """
    try:
        # 해당 상품에 가입한 유저들 조회
        product_type = 'deposit' if hasattr(product, 'depositoptions_set') else 'saving'
        subscriptions = UserSubscription.objects.filter(
            product_code=product.fin_prdt_cd,
            product_type=product_type,
            save_term=option.save_trm
        ).select_related('user')
        
        if not subscriptions.exists():
            logger.info(f"상품 {product.fin_prdt_cd}에 가입한 유저가 없습니다.")
            return
        
        # 이메일 템플릿 컨텍스트
        context = {
            'product': product,
            'option': option,
            'old_rate': old_rate,
            'new_rate': new_rate,
        }
        
        # 템플릿 렌더링
        text_content = render_to_string('emails/rate_update.txt', context)
        html_content = render_to_string('emails/rate_update.html', context)
        
        # 각 가입 유저에게 이메일 발송
        for subscription in subscriptions:
            user = subscription.user
            if not user.email:
                logger.warning(f"유저 {user.username}의 이메일이 없습니다.")
                continue
            
            # 사용자별 개인화된 컨텍스트
            user_context = context.copy()
            user_context['user'] = user
            
            # 사용자별 템플릿 렌더링
            user_text_content = render_to_string('emails/rate_update.txt', user_context)
            user_html_content = render_to_string('emails/rate_update.html', user_context)
            
            # 이메일 생성
            subject = f"[Right Now] {product.fin_prdt_nm} 금리 변경 알림"
            from_email = settings.DEFAULT_FROM_EMAIL
            to_email = [user.email]
            
            email = EmailMultiAlternatives(
                subject=subject,
                body=user_text_content,
                from_email=from_email,
                to=to_email
            )
            email.attach_alternative(user_html_content, "text/html")
            
            try:
                email.send()
                logger.info(f"유저 {user.username}({user.email})에게 금리 변경 이메일 발송 완료")
                
                # 가입된 상품의 금리 정보도 업데이트
                subscription.interest_rate = option.intr_rate
                subscription.max_interest_rate = option.intr_rate2
                subscription.save()
                
            except Exception as e:
                logger.error(f"유저 {user.username}({user.email})에게 이메일 발송 실패: {str(e)}")
        
        logger.info(f"상품 {product.fin_prdt_cd} 금리 변경 이메일 발송 완료 ({subscriptions.count()}명)")
        
    except Exception as e:
        logger.error(f"금리 변경 이메일 발송 중 오류 발생: {str(e)}")


def send_rate_update_email_async(product_id, option_id, old_rate, new_rate, product_type='deposit'):
    """
    Celery를 사용한 비동기 이메일 발송 함수 (예시)
    
    Args:
        product_id: 상품 ID
        option_id: 옵션 ID
        old_rate: 이전 금리
        new_rate: 새로운 금리
        product_type: 상품 타입 ('deposit' 또는 'saving')
    """
    try:
        # 상품과 옵션 조회
        if product_type == 'deposit':
            from .models import DepositProducts
            product = DepositProducts.objects.get(id=product_id)
            option = DepositOptions.objects.get(id=option_id)
        else:
            from .models import SavingProducts
            product = SavingProducts.objects.get(id=product_id)
            option = SavingOptions.objects.get(id=option_id)
        
        # 동기 함수 호출
        send_rate_update_email(product, option, old_rate, new_rate)
        
    except Exception as e:
        logger.error(f"비동기 이메일 발송 중 오류 발생: {str(e)}")


# Celery task 예시 (실제 사용 시 주석 해제)
"""
from celery import shared_task

@shared_task
def send_rate_update_email_task(product_id, option_id, old_rate, new_rate, product_type='deposit'):
    '''
    Celery를 사용한 비동기 이메일 발송 태스크
    '''
    send_rate_update_email_async(product_id, option_id, old_rate, new_rate, product_type)

# 사용 예시:
# send_rate_update_email_task.delay(product.id, option.id, old_rate, new_rate, 'deposit')
""" 