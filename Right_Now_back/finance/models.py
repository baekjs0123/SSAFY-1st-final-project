from django.db import models


# Create your models here.
    
class DepositProducts(models.Model):

    JOIN_DENY_CHOICES = [
        (1, '제한없음'),
        (2, '서민전용'),
        (3, '일부제한'),
    ]

    fin_prdt_cd = models.TextField(
        unique=True,
        db_column='fin_prdt_cd'
    )
    kor_co_nm = models.TextField(
        db_column='kor_co_nm'
    )
    fin_prdt_nm = models.TextField(
        db_column='fin_prdt_nm'
    )
    etc_note = models.TextField(
        db_column='etc_note'
    )

    join_deny = models.IntegerField(
        choices=JOIN_DENY_CHOICES,
        db_column='join_deny',
        help_text="가입 제한: 1-제한없음, 2-서민전용, 3-일부제한"
    )

    join_member = models.TextField(
        db_column='join_member',
        help_text="가입대상"
    )
    join_way = models.TextField(
        db_column='join_way',
        help_text="가입방법"
    )
    spcl_cnd = models.TextField(
        db_column='spcl_cnd',
        help_text="우대조건"
    )

class DepositOptions(models.Model):
    product = models.ForeignKey(DepositProducts, on_delete=models.CASCADE)
    fin_prdt_cd = models.CharField(max_length=100)
    intr_rate_type_nm = models.CharField(max_length=100)
    intr_rate = models.FloatField()
    intr_rate2 = models.FloatField()
    save_trm = models.IntegerField()

# 적금 상품 모델
class SavingProducts(models.Model):
    JOIN_DENY_CHOICES = [
        (1, '제한없음'),
        (2, '서민전용'),
        (3, '일부제한'),
    ]

    fin_prdt_cd = models.TextField(
        unique=True,
        db_column='fin_prdt_cd'
    )
    kor_co_nm = models.TextField(
        db_column='kor_co_nm'
    )
    fin_prdt_nm = models.TextField(
        db_column='fin_prdt_nm'
    )
    etc_note = models.TextField(
        db_column='etc_note'
    )
    join_deny = models.IntegerField(
        choices=JOIN_DENY_CHOICES,
        db_column='join_deny',
        help_text="가입 제한: 1-제한없음, 2-서민전용, 3-일부제한"
    )
    join_member = models.TextField(
        db_column='join_member',
        help_text="가입대상"
    )
    join_way = models.TextField(
        db_column='join_way',
        help_text="가입방법"
    )
    spcl_cnd = models.TextField(
        db_column='spcl_cnd',
        help_text="우대조건"
    )
    mtrt_int = models.TextField(
        db_column='mtrt_int',
        help_text="만기 후 이자율",
        null=True,
        blank=True
    )

# 적금 옵션 모델
class SavingOptions(models.Model):
    product = models.ForeignKey(SavingProducts, on_delete=models.CASCADE)
    fin_prdt_cd = models.CharField(max_length=100)
    intr_rate_type_nm = models.CharField(max_length=100)
    intr_rate = models.FloatField()
    intr_rate2 = models.FloatField()
    save_trm = models.IntegerField()
    rsrv_type_nm = models.CharField(max_length=100, null=True, blank=True)
    

