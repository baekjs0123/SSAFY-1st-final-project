from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# DRF Router 설정
router = DefaultRouter()
router.register(r'boards', views.BoardViewSet, basename='board')
router.register(r'comments', views.CommentViewSet, basename='comment')

app_name = 'crud'

urlpatterns = [
    path('', include(router.urls)),
] 