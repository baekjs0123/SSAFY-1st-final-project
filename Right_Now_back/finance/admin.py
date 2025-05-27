from django.contrib import admin
from .models import (
    DepositProducts, DepositOptions, 
    SavingProducts, SavingOptions, 
    UserSubscription
)


class DepositOptionsInline(admin.TabularInline):
    """예금 옵션 인라인"""
    model = DepositOptions
    extra = 0
    fields = ('intr_rate_type_nm', 'intr_rate', 'intr_rate2', 'save_trm')
    readonly_fields = ('fin_prdt_cd',)


@admin.register(DepositProducts)
class DepositProductsAdmin(admin.ModelAdmin):
    """예금 상품 Admin"""
    list_display = (
        'fin_prdt_cd', 
        'kor_co_nm', 
        'fin_prdt_nm', 
        'join_deny'
    )
    list_filter = (
        'kor_co_nm', 
        'join_deny'
    )
    search_fields = (
        'fin_prdt_cd', 
        'fin_prdt_nm', 
        'kor_co_nm'
    )
    readonly_fields = ('fin_prdt_cd',)
    inlines = [DepositOptionsInline]
    
    fieldsets = (
        ('기본 정보', {
            'fields': ('fin_prdt_cd', 'kor_co_nm', 'fin_prdt_nm')
        }),
        ('가입 조건', {
            'fields': ('join_deny', 'join_member', 'join_way')
        }),
        ('기타 정보', {
            'fields': ('spcl_cnd', 'etc_note')
        }),
    )


@admin.register(DepositOptions)
class DepositOptionsAdmin(admin.ModelAdmin):
    """예금 옵션 Admin"""
    list_display = (
        'get_product_display', 
        'fin_prdt_cd', 
        'intr_rate_type_nm', 
        'intr_rate', 
        'intr_rate2', 
        'save_trm'
    )
    list_filter = (
        'intr_rate_type_nm', 
        'save_trm', 
        'product__kor_co_nm'
    )
    search_fields = (
        'fin_prdt_cd', 
        'product__fin_prdt_nm', 
        'product__kor_co_nm'
    )
    list_editable = (
        'intr_rate', 
        'intr_rate2'
    )  # 금리를 목록에서 바로 수정 가능
    ordering = (
        'product__kor_co_nm', 
        'save_trm'
    )
    
    def get_product_display(self, obj):
        """상품명을 더 명확하게 표시"""
        return f"{obj.product.kor_co_nm} - {obj.product.fin_prdt_nm}"
    get_product_display.short_description = 'PRODUCT'
    get_product_display.admin_order_field = 'product__fin_prdt_nm'
    
    fieldsets = (
        ('상품 정보', {
            'fields': ('product', 'fin_prdt_cd')
        }),
        ('금리 정보', {
            'fields': ('intr_rate_type_nm', 'intr_rate', 'intr_rate2'),
            'classes': ('wide',),
            'description': '금리 변경 시 가입한 유저들에게 자동으로 이메일이 발송됩니다.'
        }),
        ('기간 정보', {
            'fields': ('save_trm',)
        }),
    )


class SavingOptionsInline(admin.TabularInline):
    """적금 옵션 인라인"""
    model = SavingOptions
    extra = 0
    fields = ('intr_rate_type_nm', 'intr_rate', 'intr_rate2', 'save_trm', 'rsrv_type_nm')
    readonly_fields = ('fin_prdt_cd',)


@admin.register(SavingProducts)
class SavingProductsAdmin(admin.ModelAdmin):
    """적금 상품 Admin"""
    list_display = (
        'fin_prdt_cd', 
        'kor_co_nm', 
        'fin_prdt_nm', 
        'join_deny'
    )
    list_filter = (
        'kor_co_nm', 
        'join_deny'
    )
    search_fields = (
        'fin_prdt_cd', 
        'fin_prdt_nm', 
        'kor_co_nm'
    )
    readonly_fields = ('fin_prdt_cd',)
    inlines = [SavingOptionsInline]
    
    fieldsets = (
        ('기본 정보', {
            'fields': ('fin_prdt_cd', 'kor_co_nm', 'fin_prdt_nm')
        }),
        ('가입 조건', {
            'fields': ('join_deny', 'join_member', 'join_way')
        }),
        ('기타 정보', {
            'fields': ('spcl_cnd', 'etc_note', 'mtrt_int')
        }),
    )


@admin.register(SavingOptions)
class SavingOptionsAdmin(admin.ModelAdmin):
    """적금 옵션 Admin"""
    list_display = (
        'get_product_display', 
        'fin_prdt_cd', 
        'intr_rate_type_nm', 
        'intr_rate', 
        'intr_rate2', 
        'save_trm', 
        'rsrv_type_nm'
    )
    list_filter = (
        'intr_rate_type_nm', 
        'save_trm', 
        'rsrv_type_nm', 
        'product__kor_co_nm'
    )
    search_fields = (
        'fin_prdt_cd', 
        'product__fin_prdt_nm', 
        'product__kor_co_nm'
    )
    list_editable = (
        'intr_rate', 
        'intr_rate2'
    )  # 금리를 목록에서 바로 수정 가능
    ordering = (
        'product__kor_co_nm', 
        'save_trm'
    )
    
    def get_product_display(self, obj):
        """상품명을 더 명확하게 표시"""
        return f"{obj.product.kor_co_nm} - {obj.product.fin_prdt_nm}"
    get_product_display.short_description = 'PRODUCT'
    get_product_display.admin_order_field = 'product__fin_prdt_nm'
    
    fieldsets = (
        ('상품 정보', {
            'fields': ('product', 'fin_prdt_cd')
        }),
        ('금리 정보', {
            'fields': ('intr_rate_type_nm', 'intr_rate', 'intr_rate2'),
            'classes': ('wide',),
            'description': '금리 변경 시 가입한 유저들에게 자동으로 이메일이 발송됩니다.'
        }),
        ('기간 정보', {
            'fields': ('save_trm', 'rsrv_type_nm')
        }),
    )


@admin.register(UserSubscription)
class UserSubscriptionAdmin(admin.ModelAdmin):
    """사용자 가입 상품 Admin"""
    list_display = (
        'user', 
        'product_type', 
        'product_name', 
        'bank_name', 
        'interest_rate', 
        'max_interest_rate', 
        'save_term', 
        'subscribed_at'
    )
    list_filter = (
        'product_type', 
        'bank_name', 
        'subscribed_at'
    )
    search_fields = (
        'user__username', 
        'user__email', 
        'product_name', 
        'bank_name', 
        'product_code'
    )
    readonly_fields = ('subscribed_at',)
    date_hierarchy = 'subscribed_at'
    
    fieldsets = (
        ('사용자 정보', {
            'fields': ('user',)
        }),
        ('상품 정보', {
            'fields': ('product_type', 'product_code', 'product_name', 'bank_name')
        }),
        ('금리 정보', {
            'fields': ('interest_rate', 'max_interest_rate', 'save_term')
        }),
        ('가입 정보', {
            'fields': ('subscribed_at',)
        }),
    )
