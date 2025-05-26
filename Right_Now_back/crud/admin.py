from django.contrib import admin
from .models import Board, Comment, BoardLike, CommentLike


@admin.register(Board)
class BoardAdmin(admin.ModelAdmin):
    """게시판 관리자"""
    list_display = [
        'title', 
        'author', 
        'category', 
        'views', 
        'get_likes_count',
        'get_dislikes_count',
        'created_at'
    ]
    list_filter = [
        'category', 
        'created_at', 
        'author'
    ]
    search_fields = [
        'title', 
        'content', 
        'author__username'
    ]
    readonly_fields = [
        'views', 
        'created_at', 
        'updated_at'
    ]
    list_per_page = 20
    
    fieldsets = (
        ('기본 정보', {
            'fields': ('title', 'content', 'category', 'author')
        }),
        ('통계', {
            'fields': ('views', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_likes_count(self, obj):
        """좋아요 수"""
        return obj.likes_count
    get_likes_count.short_description = '좋아요'
    
    def get_dislikes_count(self, obj):
        """싫어요 수"""
        return obj.dislikes_count
    get_dislikes_count.short_description = '싫어요'


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    """댓글 관리자"""
    list_display = [
        'get_short_content', 
        'author', 
        'board', 
        'parent_comment',
        'get_likes_count',
        'get_dislikes_count',
        'created_at'
    ]
    list_filter = [
        'created_at', 
        'author'
    ]
    search_fields = [
        'content', 
        'author__username', 
        'board__title'
    ]
    readonly_fields = [
        'created_at', 
        'updated_at'
    ]
    list_per_page = 20
    
    def get_short_content(self, obj):
        """짧은 내용 표시"""
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    get_short_content.short_description = '내용'
    
    def get_likes_count(self, obj):
        """좋아요 수"""
        return obj.likes_count
    get_likes_count.short_description = '좋아요'
    
    def get_dislikes_count(self, obj):
        """싫어요 수"""
        return obj.dislikes_count
    get_dislikes_count.short_description = '싫어요'


@admin.register(BoardLike)
class BoardLikeAdmin(admin.ModelAdmin):
    """게시글 좋아요 관리자"""
    list_display = [
        'board',
        'user',
        'like_type',
        'created_at'
    ]
    list_filter = [
        'like_type',
        'created_at'
    ]
    search_fields = [
        'board__title',
        'user__username'
    ]
    readonly_fields = ['created_at']
    list_per_page = 20


@admin.register(CommentLike)
class CommentLikeAdmin(admin.ModelAdmin):
    """댓글 좋아요 관리자"""
    list_display = [
        'get_comment_content',
        'user',
        'like_type',
        'created_at'
    ]
    list_filter = [
        'like_type',
        'created_at'
    ]
    search_fields = [
        'comment__content',
        'user__username'
    ]
    readonly_fields = ['created_at']
    list_per_page = 20
    
    def get_comment_content(self, obj):
        """댓글 내용 표시"""
        return obj.comment.content[:30] + '...' if len(obj.comment.content) > 30 else obj.comment.content
    get_comment_content.short_description = '댓글 내용' 