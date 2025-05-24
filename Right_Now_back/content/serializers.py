from rest_framework import serializers
from .models import Channel, Video, SavedVideo, ChannelSubscription


class ChannelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Channel
        fields = ['id', 'channel_id', 'name', 'description', 'thumbnail_url', 'created_at']


class VideoSerializer(serializers.ModelSerializer):
    channel = ChannelSerializer(read_only=True)
    
    class Meta:
        model = Video
        fields = ['id', 'video_id', 'channel', 'title', 'published_at']


class SavedVideoSerializer(serializers.ModelSerializer):
    video = VideoSerializer(read_only=True)
    video_id = serializers.CharField(write_only=True)
    channel_id = serializers.CharField(write_only=True)
    title = serializers.CharField(write_only=True)
    published_at = serializers.DateTimeField(write_only=True)
    channel_name = serializers.CharField(write_only=True)
    channel_description = serializers.CharField(write_only=True, required=False, allow_blank=True)
    
    class Meta:
        model = SavedVideo
        fields = [
            'id', 'video', 'saved_at',
            'video_id', 'channel_id', 'title', 
            'published_at', 'channel_name', 'channel_description'
        ]
        read_only_fields = ['id', 'saved_at']
    
    def create(self, validated_data):
        # 비디오 생성용 데이터 추출
        video_id = validated_data.pop('video_id')
        channel_id = validated_data.pop('channel_id')
        title = validated_data.pop('title')
        published_at = validated_data.pop('published_at')
        channel_name = validated_data.pop('channel_name')
        channel_description = validated_data.pop('channel_description', '')
        
        # 채널 생성 또는 가져오기
        channel, created = Channel.objects.get_or_create(
            channel_id=channel_id,
            defaults={
                'name': channel_name,
                'description': channel_description,
                'thumbnail_url': None,  # 채널 썸네일은 별도로 관리
            }
        )
        
        # 비디오 생성 또는 가져오기
        video, created = Video.objects.get_or_create(
            video_id=video_id,
            defaults={
                'channel': channel,
                'title': title,
                'published_at': published_at,
            }
        )
        
        # 저장된 비디오 생성
        saved_video = SavedVideo.objects.create(
            user=self.context['request'].user,
            video=video,
            **validated_data
        )
        
        return saved_video


class ChannelSubscriptionSerializer(serializers.ModelSerializer):
    channel = ChannelSerializer(read_only=True)
    channel_id = serializers.CharField(write_only=True)
    channel_name = serializers.CharField(write_only=True)
    channel_description = serializers.CharField(write_only=True, required=False, allow_blank=True)
    thumbnail_url = serializers.URLField(write_only=True, required=False, allow_null=True)
    
    class Meta:
        model = ChannelSubscription
        fields = [
            'id', 'channel', 'subscribed_at', 'status',
            'channel_id', 'channel_name', 'channel_description', 'thumbnail_url'
        ]
        read_only_fields = ['id', 'subscribed_at']
    
    def create(self, validated_data):
        # 채널 생성용 데이터 추출
        channel_id = validated_data.pop('channel_id')
        channel_name = validated_data.pop('channel_name')
        channel_description = validated_data.pop('channel_description', '')
        thumbnail_url = validated_data.pop('thumbnail_url', None)
        
        # 채널 생성 또는 가져오기
        channel, created = Channel.objects.get_or_create(
            channel_id=channel_id,
            defaults={
                'name': channel_name,
                'description': channel_description,
                'thumbnail_url': thumbnail_url,
            }
        )
        
        # 기존 채널인 경우에도 썸네일 URL 업데이트
        if not created and thumbnail_url and not channel.thumbnail_url:
            channel.thumbnail_url = thumbnail_url
            channel.save()
        
        # 채널 구독 생성
        subscription = ChannelSubscription.objects.create(
            user=self.context['request'].user,
            channel=channel,
            **validated_data
        )
        
        return subscription 