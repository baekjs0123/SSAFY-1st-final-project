from django.urls import path
from . import views

app_name = 'finance'
urlpatterns = [
    path('save-deposit-products/', views.get_save_deposit_products),
    path('save-saving-products/', views.get_save_saving_products),
    path("deposit-products/", views.deposit_products),
    path("saving-products/", views.saving_products),
    path("deposit-product-options/<str:fin_prdt_cd>/", views.deposit_product_options),
    path("saving-product-options/<str:fin_prdt_cd>/", views.saving_product_options),
    path('deposit-products/top-rate/', views.top_rate_deposit_products),
    path('saving-products/top-rate/', views.top_rate_saving_products),
]

