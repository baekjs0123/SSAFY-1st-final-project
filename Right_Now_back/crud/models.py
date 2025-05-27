from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Board(models.Model):
    """게시판 모델"""
    title = models.CharField("제목", max_length=200)
    content = models.TextField("내용")
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="board_posts",
        verbose_name="작성자"
    )
    created_at = models.DateTimeField("생성일", auto_now_add=True)
    updated_at = models.DateTimeField("수정일", auto_now=True)
    views = models.PositiveIntegerField("조회수", default=0)
    
    # 게시판 카테고리
    CATEGORY_CHOICES = [
        ('general', '자유게시판'),
        ('review', '금융상품 리뷰'),
        ('tips', '투자 팁'),
        ('question', 'Q&A'),
    ]
    category = models.CharField(
        "카테고리",
        max_length=20,
        choices=CATEGORY_CHOICES,
        default='general'
    )

    class Meta:
        verbose_name = "게시글"
        verbose_name_plural = "게시글 목록"
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def increment_views(self, user=None, ip_address=None):
        """조회수 증가 (중복 방지)"""
        try:
            # 이미 조회한 기록이 있는지 확인
            if user and user.is_authenticated:
                # 로그인한 사용자의 경우 - user만 고려
                view_record, created = BoardView.objects.get_or_create(
                    board=self,
                    user=user,
                    defaults={'ip_address': ip_address}
                )
            else:
                # 비로그인 사용자의 경우 - IP 주소만 고려
                view_record, created = BoardView.objects.get_or_create(
                    board=self,
                    ip_address=ip_address,
                    user=None
                )
            
            # 새로운 조회인 경우에만 조회수 증가
            if created:
                self.views += 1
                self.save(update_fields=['views'])
                return True
            return False
        except Exception as e:
            # 데이터베이스 오류 발생 시 로그 출력하고 조회수는 증가시키지 않음
            print(f"조회수 증가 중 오류 발생: {e}")
            return False

    @property
    def likes_count(self):
        """좋아요 수"""
        return self.board_likes.filter(like_type='like').count()

    @property
    def dislikes_count(self):
        """싫어요 수"""
        return self.board_likes.filter(like_type='dislike').count()

    def get_user_like_status(self, user):
        """사용자의 좋아요/싫어요 상태 반환"""
        if not user.is_authenticated:
            return None
        try:
            like = self.board_likes.get(user=user)
            return like.like_type
        except BoardLike.DoesNotExist:
            return None


class Comment(models.Model):
    """댓글 모델"""
    board = models.ForeignKey(
        Board,
        on_delete=models.CASCADE,
        related_name="comments",
        verbose_name="게시글"
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="board_comments",
        verbose_name="작성자"
    )
    content = models.TextField("내용")
    parent_comment = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="replies",
        verbose_name="부모 댓글"
    )
    created_at = models.DateTimeField("생성일", auto_now_add=True)
    updated_at = models.DateTimeField("수정일", auto_now=True)

    class Meta:
        verbose_name = "댓글"
        verbose_name_plural = "댓글 목록"
        ordering = ['created_at']

    def __str__(self):
        return f"{self.author.username}의 댓글"

    @property
    def is_reply(self):
        """답글인지 확인"""
        return self.parent_comment is not None

    @property
    def likes_count(self):
        """좋아요 수"""
        return self.comment_likes.filter(like_type='like').count()

    @property
    def dislikes_count(self):
        """싫어요 수"""
        return self.comment_likes.filter(like_type='dislike').count()

    def get_user_like_status(self, user):
        """사용자의 좋아요/싫어요 상태 반환"""
        if not user.is_authenticated:
            return None
        try:
            like = self.comment_likes.get(user=user)
            return like.like_type
        except CommentLike.DoesNotExist:
            return None


class BoardView(models.Model):
    """게시글 조회 기록 모델"""
    board = models.ForeignKey(
        Board,
        on_delete=models.CASCADE,
        related_name="view_records",
        verbose_name="게시글"
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name="사용자"
    )
    ip_address = models.GenericIPAddressField("IP 주소", null=True, blank=True)
    session_key = models.CharField("세션 키", max_length=40, null=True, blank=True)
    viewed_at = models.DateTimeField("조회 시간", auto_now_add=True)

    class Meta:
        verbose_name = "조회 기록"
        verbose_name_plural = "조회 기록 목록"
        constraints = [
            models.UniqueConstraint(
                fields=['board', 'user'],
                condition=models.Q(user__isnull=False),
                name='unique_board_user_view'
            ),
            models.UniqueConstraint(
                fields=['board', 'ip_address'],
                condition=models.Q(user__isnull=True),
                name='unique_board_ip_view'
            ),
        ]
        ordering = ['-viewed_at']

    def __str__(self):
        if self.user:
            return f"{self.user.username}이 {self.board.title} 조회"
        return f"{self.ip_address}가 {self.board.title} 조회"


class BoardLike(models.Model):
    """게시글 좋아요/싫어요 모델"""
    LIKE_CHOICES = [
        ('like', '좋아요'),
        ('dislike', '싫어요'),
    ]
    
    board = models.ForeignKey(
        Board,
        on_delete=models.CASCADE,
        related_name="board_likes",
        verbose_name="게시글"
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="board_likes",
        verbose_name="사용자"
    )
    like_type = models.CharField(
        "좋아요 타입",
        max_length=10,
        choices=LIKE_CHOICES
    )
    created_at = models.DateTimeField("생성일", auto_now_add=True)

    class Meta:
        verbose_name = "게시글 좋아요"
        verbose_name_plural = "게시글 좋아요 목록"
        constraints = [
            models.UniqueConstraint(
                fields=['board', 'user'],
                name='unique_board_user_like'
            ),
        ]
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username}이 {self.board.title}에 {self.get_like_type_display()}"


class CommentLike(models.Model):
    """댓글 좋아요/싫어요 모델"""
    LIKE_CHOICES = [
        ('like', '좋아요'),
        ('dislike', '싫어요'),
    ]
    
    comment = models.ForeignKey(
        Comment,
        on_delete=models.CASCADE,
        related_name="comment_likes",
        verbose_name="댓글"
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="comment_likes",
        verbose_name="사용자"
    )
    like_type = models.CharField(
        "좋아요 타입",
        max_length=10,
        choices=LIKE_CHOICES
    )
    created_at = models.DateTimeField("생성일", auto_now_add=True)

    class Meta:
        verbose_name = "댓글 좋아요"
        verbose_name_plural = "댓글 좋아요 목록"
        constraints = [
            models.UniqueConstraint(
                fields=['comment', 'user'],
                name='unique_comment_user_like'
            ),
        ]
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username}이 댓글에 {self.get_like_type_display()}" 