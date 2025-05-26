from django.contrib import admin
from .models import Board, Comment


@admin.register(Board)
class BoardAdmin(admin.ModelAdmin):
    """게시판 관리자"""
    list_display = [
        'title', 
        'author', 
        'category', 
        'views', 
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


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    """댓글 관리자"""
    list_display = [
        'get_short_content', 
        'author', 
        'board', 
        'parent_comment',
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


 