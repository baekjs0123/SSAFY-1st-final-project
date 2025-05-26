from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Board, Comment, BoardLike, CommentLike

User = get_user_model()


class AuthorSerializer(serializers.ModelSerializer):
    """작성자 정보 시리얼라이저"""
    display_name = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = ['id', 'username', 'display_name']
    
    def get_display_name(self, obj):
        """표시용 이름 반환"""
        # 구글 로그인인지 확인 (username이 이메일 형태인 경우)
        if '@' in obj.username:
            # 구글 로그인: @gmail.com을 뺀 앞부분만 표시
            return obj.username.split('@')[0]
        else:
            # 일반 로그인: username 그대로 표시 (예: buriburi)
            return obj.username


class CommentSerializer(serializers.ModelSerializer):
    """댓글 시리얼라이저"""
    author = AuthorSerializer(read_only=True)
    replies = serializers.SerializerMethodField()
    can_edit = serializers.SerializerMethodField()
    can_delete = serializers.SerializerMethodField()
    likes_count = serializers.ReadOnlyField()
    dislikes_count = serializers.ReadOnlyField()
    user_like_status = serializers.SerializerMethodField()
    
    class Meta:
        model = Comment
        fields = [
            'id', 'content', 'author', 'parent_comment',
            'created_at', 'updated_at', 'is_reply',
            'replies', 'can_edit', 'can_delete',
            'likes_count', 'dislikes_count', 'user_like_status'
        ]
        read_only_fields = ['author', 'created_at', 'updated_at']
    
    def get_replies(self, obj):
        """답글 목록 반환"""
        if obj.parent_comment is None:  # 최상위 댓글만 답글을 가져옴
            replies = obj.replies.all()
            return CommentSerializer(replies, many=True, context=self.context).data
        return []
    
    def get_can_edit(self, obj):
        """수정 권한 확인"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.author == request.user
        return False
    
    def get_can_delete(self, obj):
        """삭제 권한 확인"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.author == request.user
        return False
    
    def get_user_like_status(self, obj):
        """현재 사용자의 좋아요/싫어요 상태"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.get_user_like_status(request.user)
        return None


class BoardListSerializer(serializers.ModelSerializer):
    """게시글 목록용 시리얼라이저"""
    author = AuthorSerializer(read_only=True)
    comments_count = serializers.SerializerMethodField()
    category_display = serializers.CharField(source='get_category_display', read_only=True)
    likes_count = serializers.ReadOnlyField()
    dislikes_count = serializers.ReadOnlyField()
    user_like_status = serializers.SerializerMethodField()
    
    class Meta:
        model = Board
        fields = [
            'id', 'title', 'author', 'category', 'category_display',
            'views', 'comments_count', 'likes_count', 'dislikes_count',
            'user_like_status', 'created_at', 'updated_at'
        ]
    
    def get_comments_count(self, obj):
        """댓글 수 반환"""
        return obj.comments.count()
    
    def get_user_like_status(self, obj):
        """현재 사용자의 좋아요/싫어요 상태"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.get_user_like_status(request.user)
        return None


class BoardDetailSerializer(serializers.ModelSerializer):
    """게시글 상세용 시리얼라이저"""
    author = AuthorSerializer(read_only=True)
    comments = serializers.SerializerMethodField()
    comments_count = serializers.SerializerMethodField()
    category_display = serializers.CharField(source='get_category_display', read_only=True)
    can_edit = serializers.SerializerMethodField()
    can_delete = serializers.SerializerMethodField()
    likes_count = serializers.ReadOnlyField()
    dislikes_count = serializers.ReadOnlyField()
    user_like_status = serializers.SerializerMethodField()
    
    class Meta:
        model = Board
        fields = [
            'id', 
            'title', 
            'content', 
            'author', 
            'category', 
            'category_display',
            'views', 
            'likes_count',
            'dislikes_count',
            'user_like_status',
            'created_at', 
            'updated_at', 
            'comments', 
            'comments_count',
            'can_edit', 
            'can_delete'
        ]
        read_only_fields = [
            'author', 
            'views', 
            'created_at', 
            'updated_at'
        ]
    
    def get_comments(self, obj):
        """최상위 댓글만 가져옴 (답글은 각 댓글의 replies 필드에서 처리)"""
        comments = obj.comments.filter(parent_comment__isnull=True)
        return CommentSerializer(comments, many=True, context=self.context).data
    
    def get_comments_count(self, obj):
        """전체 댓글 수 반환 (답글 포함)"""
        return obj.comments.count()
    
    def get_can_edit(self, obj):
        """수정 권한 확인"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.author == request.user
        return False
    
    def get_can_delete(self, obj):
        """삭제 권한 확인"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.author == request.user
        return False
    
    def get_user_like_status(self, obj):
        """현재 사용자의 좋아요/싫어요 상태"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.get_user_like_status(request.user)
        return None


class BoardCreateUpdateSerializer(serializers.ModelSerializer):
    """게시글 생성/수정용 시리얼라이저"""
    
    class Meta:
        model = Board
        fields = [
            'id', 
            'title', 
            'content', 
            'category'
        ]
        read_only_fields = ['id']
    
    def validate_title(self, value):
        """제목 검증"""
        if not value.strip():
            raise serializers.ValidationError("제목을 입력해주세요.")
        if len(value.strip()) < 2:
            raise serializers.ValidationError("제목은 2글자 이상 입력해주세요.")
        return value.strip()
    
    def validate_content(self, value):
        """내용 검증"""
        if not value.strip():
            raise serializers.ValidationError("내용을 입력해주세요.")
        if len(value.strip()) < 2:
            raise serializers.ValidationError("내용은 2글자 이상 입력해주세요.")
        return value.strip()


class CommentCreateUpdateSerializer(serializers.ModelSerializer):
    """댓글 생성/수정용 시리얼라이저"""
    
    class Meta:
        model = Comment
        fields = ['content', 'parent_comment']
    
    def validate_content(self, value):
        """내용 검증"""
        if not value.strip():
            raise serializers.ValidationError("댓글 내용을 입력해주세요.")
        if len(value.strip()) < 2:
            raise serializers.ValidationError("댓글은 2글자 이상 입력해주세요.")
        return value.strip() 