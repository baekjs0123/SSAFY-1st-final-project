import logging
from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from .models import DepositOptions, SavingOptions
from .utils import send_rate_update_email

logger = logging.getLogger(__name__)


@receiver(pre_save, sender=DepositOptions)
def track_deposit_rate_changes(sender, instance, **kwargs):
    """
    예금 옵션의 금리 변경 감지 (pre_save 시그널)
    """
    logger.info(f"pre_save 시그널 호출: DepositOptions ID={instance.pk}")
    
    if instance.pk:  # 기존 객체인 경우에만
        try:
            old_instance = DepositOptions.objects.get(pk=instance.pk)
            # 이전 금리를 인스턴스에 저장
            instance._old_intr_rate = old_instance.intr_rate
            instance._old_intr_rate2 = old_instance.intr_rate2
            logger.info(f"이전 금리 저장: 기본금리={old_instance.intr_rate}, 최고금리={old_instance.intr_rate2}")
        except DepositOptions.DoesNotExist:
            instance._old_intr_rate = None
            instance._old_intr_rate2 = None
            logger.warning(f"DepositOptions ID={instance.pk}를 찾을 수 없음")
    else:
        instance._old_intr_rate = None
        instance._old_intr_rate2 = None
        logger.info("새로운 DepositOptions 생성")


@receiver(post_save, sender=DepositOptions)
def send_deposit_rate_update_email(sender, instance, created, **kwargs):
    """
    예금 옵션의 금리 변경 시 이메일 발송 (post_save 시그널)
    """
    logger.info(f"post_save 시그널 호출: DepositOptions ID={instance.pk}, created={created}")
    
    if created:
        logger.info("새로 생성된 옵션이므로 이메일 발송하지 않음")
        return  # 새로 생성된 경우는 제외
    
    # 기본 금리 변경 확인
    if (hasattr(instance, '_old_intr_rate') and 
        instance._old_intr_rate is not None and 
        instance._old_intr_rate != instance.intr_rate):
        
        try:
            product = instance.product
            logger.info(f"예금 상품 {product.fin_prdt_cd} 기본금리 변경 감지: {instance._old_intr_rate}% → {instance.intr_rate}%")
            send_rate_update_email(product, instance, instance._old_intr_rate, instance.intr_rate)
        except Exception as e:
            logger.error(f"예금 기본금리 변경 이메일 발송 중 오류: {str(e)}")
    
    # 최고 금리 변경 확인
    if (hasattr(instance, '_old_intr_rate2') and 
        instance._old_intr_rate2 is not None and 
        instance._old_intr_rate2 != instance.intr_rate2):
        
        try:
            product = instance.product
            logger.info(f"예금 상품 {product.fin_prdt_cd} 최고금리 변경 감지: {instance._old_intr_rate2}% → {instance.intr_rate2}%")
            send_rate_update_email(product, instance, instance._old_intr_rate2, instance.intr_rate2)
        except Exception as e:
            logger.error(f"예금 최고금리 변경 이메일 발송 중 오류: {str(e)}")


@receiver(pre_save, sender=SavingOptions)
def track_saving_rate_changes(sender, instance, **kwargs):
    """
    적금 옵션의 금리 변경 감지 (pre_save 시그널)
    """
    logger.info(f"pre_save 시그널 호출: SavingOptions ID={instance.pk}")
    
    if instance.pk:  # 기존 객체인 경우에만
        try:
            old_instance = SavingOptions.objects.get(pk=instance.pk)
            # 이전 금리를 인스턴스에 저장
            instance._old_intr_rate = old_instance.intr_rate
            instance._old_intr_rate2 = old_instance.intr_rate2
            logger.info(f"이전 금리 저장: 기본금리={old_instance.intr_rate}, 최고금리={old_instance.intr_rate2}")
        except SavingOptions.DoesNotExist:
            instance._old_intr_rate = None
            instance._old_intr_rate2 = None
            logger.warning(f"SavingOptions ID={instance.pk}를 찾을 수 없음")
    else:
        instance._old_intr_rate = None
        instance._old_intr_rate2 = None
        logger.info("새로운 SavingOptions 생성")


@receiver(post_save, sender=SavingOptions)
def send_saving_rate_update_email(sender, instance, created, **kwargs):
    """
    적금 옵션의 금리 변경 시 이메일 발송 (post_save 시그널)
    """
    logger.info(f"post_save 시그널 호출: SavingOptions ID={instance.pk}, created={created}")
    
    if created:
        logger.info("새로 생성된 옵션이므로 이메일 발송하지 않음")
        return  # 새로 생성된 경우는 제외
    
    # 기본 금리 변경 확인
    if (hasattr(instance, '_old_intr_rate') and 
        instance._old_intr_rate is not None and 
        instance._old_intr_rate != instance.intr_rate):
        
        try:
            product = instance.product
            logger.info(f"적금 상품 {product.fin_prdt_cd} 기본금리 변경 감지: {instance._old_intr_rate}% → {instance.intr_rate}%")
            send_rate_update_email(product, instance, instance._old_intr_rate, instance.intr_rate)
        except Exception as e:
            logger.error(f"적금 기본금리 변경 이메일 발송 중 오류: {str(e)}")
    
    # 최고 금리 변경 확인
    if (hasattr(instance, '_old_intr_rate2') and 
        instance._old_intr_rate2 is not None and 
        instance._old_intr_rate2 != instance.intr_rate2):
        
        try:
            product = instance.product
            logger.info(f"적금 상품 {product.fin_prdt_cd} 최고금리 변경 감지: {instance._old_intr_rate2}% → {instance.intr_rate2}%")
            send_rate_update_email(product, instance, instance._old_intr_rate2, instance.intr_rate2)
        except Exception as e:
            logger.error(f"적금 최고금리 변경 이메일 발송 중 오류: {str(e)}")


# 비동기 처리를 위한 시그널 (Celery 사용 시)
"""
from .utils import send_rate_update_email_task

@receiver(post_save, sender=DepositOptions)
def send_deposit_rate_update_email_async(sender, instance, created, **kwargs):
    if created:
        return
    
    if (hasattr(instance, '_old_intr_rate') and 
        instance._old_intr_rate is not None and 
        instance._old_intr_rate != instance.intr_rate):
        
        send_rate_update_email_task.delay(
            instance.product.id, 
            instance.id, 
            instance._old_intr_rate, 
            instance.intr_rate, 
            'deposit'
        )
    
    if (hasattr(instance, '_old_intr_rate2') and 
        instance._old_intr_rate2 is not None and 
        instance._old_intr_rate2 != instance.intr_rate2):
        
        send_rate_update_email_task.delay(
            instance.product.id, 
            instance.id, 
            instance._old_intr_rate2, 
            instance.intr_rate2, 
            'deposit'
        )
""" 