from django.urls import path
from . import views

app_name = 'finance'
urlpatterns = [
    path('save-deposit-products/', views.get_save_deposit_products),
    path('save-saving-products/', views.get_save_saving_products),
    path("deposit-products/", views.deposit_products),
    path("saving-products/", views.saving_products),
    path("deposit-product-options/<str:fin_prdt_cd>/",
         views.deposit_product_options),
    path("saving-product-options/<str:fin_prdt_cd>/",
         views.saving_product_options),
    path("commodity-prices/", views.commodity_prices),
    path("crawl-samsung-prices/", views.crawl_samsung_gold_prices),
    path("price-change/", views.get_price_change),

    # 상품 가입 관련 API
    path("subscribe/", views.subscribe_product, name="subscribe_product"),
    path("unsubscribe/", views.unsubscribe_product, name="unsubscribe_product"),
    path("user-subscriptions/", views.user_subscriptions,
         name="user_subscriptions"),
    path("check-subscription/<str:product_type>/<str:product_code>/",
         views.check_subscription_status, name="check_subscription_status"),

    # 챗봇 금융상품 추천 API
    path("chatbot/recommend/", views.chatbot_recommend_products,
         name="chatbot_recommend"),
    path("products-summary/", views.get_financial_products_summary,
         name="products_summary"),
]
