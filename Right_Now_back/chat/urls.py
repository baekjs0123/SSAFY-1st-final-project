from django.urls import path
from . import views

app_name = 'chat'

urlpatterns = [
    path('web-search/', views.web_search, name='web_search'),
    path('summarize/', views.summarize_search_results, name='summarize'),
    # 기존 URL 패턴들...
] 