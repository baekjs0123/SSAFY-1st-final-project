from django.db import models
from django.conf import settings

class Post(models.Model):
    """커뮤니티 게시글"""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="posts",
        verbose_name="회원"
    )
    title = models.CharField("제목", max_length=255)
    content = models.TextField("내용")
    created_at = models.DateTimeField("작성일시", auto_now_add=True)

    class Meta:
        verbose_name = "게시글"
        verbose_name_plural = "게시글 목록"

    def __str__(self):
        return self.title


class Comment(models.Model):
    """게시글 댓글"""
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name="comments",
        verbose_name="게시글"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="comments",
        verbose_name="회원"
    )
    content = models.TextField("댓글 내용")
    created_at = models.DateTimeField("작성일시", auto_now_add=True)

    class Meta:
        verbose_name = "댓글"
        verbose_name_plural = "댓글 목록"


class Channel(models.Model):
    """YouTube 채널 정보"""
    channel_id = models.CharField("채널 ID", max_length=255, unique=True)
    name = models.CharField("채널명", max_length=255)
    description = models.TextField("채널 설명", blank=True)
    thumbnail_url = models.URLField("썸네일 URL", blank=True, null=True)
    created_at = models.DateTimeField("생성일", auto_now_add=True)

    class Meta:
        verbose_name = "채널"
        verbose_name_plural = "채널 목록"

    def __str__(self):
        return self.name


class Video(models.Model):
    """YouTube 영상 정보"""
    video_id = models.CharField("영상 ID", max_length=255, unique=True)
    channel = models.ForeignKey(
        Channel,
        on_delete=models.CASCADE,
        related_name="videos",
        verbose_name="채널"
    )
    title = models.CharField("제목", max_length=255)
    published_at = models.DateTimeField("게시일")

    class Meta:
        verbose_name = "영상"
        verbose_name_plural = "영상 목록"

    def __str__(self):
        return self.title


class SavedVideo(models.Model):
    """'나중에 볼 영상' 저장"""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="saved_videos",
        verbose_name="회원"
    )
    video = models.ForeignKey(
        Video,
        on_delete=models.CASCADE,
        related_name="saved_by",
        verbose_name="영상"
    )
    saved_at = models.DateTimeField("저장일시", auto_now_add=True)

    class Meta:
        unique_together = ("user", "video")
        verbose_name = "나중에 볼 영상"
        verbose_name_plural = "나중에 볼 영상 목록"


class ChannelSubscription(models.Model):
    """YouTube 채널 구독 내역"""
    STATUS_CHOICES = [
        ("active", "구독 중"),
        ("cancelled", "구독 취소"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="channel_subscriptions",
        verbose_name="회원"
    )
    channel = models.ForeignKey(
        Channel,
        on_delete=models.CASCADE,
        related_name="subscribers",
        verbose_name="채널"
    )
    subscribed_at = models.DateTimeField("구독일시", auto_now_add=True)
    status = models.CharField("상태", max_length=10, choices=STATUS_CHOICES, default="active")

    class Meta:
        unique_together = ("user", "channel")
        verbose_name = "채널 구독"
        verbose_name_plural = "채널 구독 목록"
