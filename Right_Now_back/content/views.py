from django.shortcuts import render
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from .models import SavedVideo, ChannelSubscription
from .serializers import SavedVideoSerializer, ChannelSubscriptionSerializer
import requests
from django.conf import settings


class SavedVideoListCreateView(generics.ListCreateAPIView):
    """나중에 볼 동영상 목록 조회 및 저장"""
    serializer_class = SavedVideoSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return SavedVideo.objects.filter(user=self.request.user).order_by('-saved_at')



class SavedVideoDeleteView(generics.DestroyAPIView):
    """나중에 볼 동영상 삭제"""
    serializer_class = SavedVideoSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return SavedVideo.objects.filter(user=self.request.user)


class ChannelSubscriptionListCreateView(generics.ListCreateAPIView):
    """채널 구독 목록 조회 및 구독"""
    serializer_class = ChannelSubscriptionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return ChannelSubscription.objects.filter(
            user=self.request.user, 
            status='active'
        ).order_by('-subscribed_at')



class ChannelSubscriptionDeleteView(generics.DestroyAPIView):
    """채널 구독 취소"""
    serializer_class = ChannelSubscriptionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return ChannelSubscription.objects.filter(user=self.request.user)


class SearchYouTubeView(APIView):
    """유튜브 영상 검색 API"""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        query = request.GET.get('q', '')
        if not query:
            return Response(
                {'error': '검색어를 입력해주세요.'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # YouTube API 키 설정 (settings.py에서 가져오기)
        api_key = getattr(settings, 'YOUTUBE_API_KEY', None)
        if not api_key:
            return Response(
                {'error': 'YouTube API 키가 설정되지 않았습니다.'}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        try:
            # YouTube Data API v3 검색
            search_url = 'https://www.googleapis.com/youtube/v3/search'
            search_params = {
                'part': 'snippet',
                'maxResults': 12,
                'q': query,
                'type': 'video',
                'key': api_key
            }
            
            search_response = requests.get(search_url, params=search_params)
            search_response.raise_for_status()
            search_data = search_response.json()
            
            # 검색된 비디오 ID 목록 추출
            video_ids = [item['id']['videoId'] for item in search_data.get('items', [])]
            
            if not video_ids:
                return Response({'items': []})
            
            # 비디오 상세 정보 가져오기
            videos_url = 'https://www.googleapis.com/youtube/v3/videos'
            videos_params = {
                'part': 'snippet,contentDetails,statistics',
                'id': ','.join(video_ids),
                'key': api_key
            }
            
            videos_response = requests.get(videos_url, params=videos_params)
            videos_response.raise_for_status()
            videos_data = videos_response.json()
            
            return Response(videos_data)
            
        except requests.RequestException as e:
            return Response(
                {'error': f'YouTube API 요청 실패: {str(e)}'}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        except Exception as e:
            return Response(
                {'error': f'서버 오류: {str(e)}'}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
