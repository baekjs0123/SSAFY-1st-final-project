from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from django.shortcuts import get_object_or_404
from django.db.models import Q
from .models import Board, Comment
from .serializers import (
    BoardListSerializer,
    BoardDetailSerializer,
    BoardCreateUpdateSerializer,
    CommentSerializer,
    CommentCreateUpdateSerializer
)


class IsAuthorOrReadOnly(permissions.BasePermission):
    """작성자만 수정/삭제 가능한 권한 클래스"""
    
    def has_object_permission(self, request, view, obj):
        # 읽기 권한은 모든 요청에 허용
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # 쓰기 권한은 객체의 작성자에게만 허용
        return obj.author == request.user


class BoardViewSet(viewsets.ModelViewSet):
    """게시판 ViewSet"""
    queryset = Board.objects.all()
    permission_classes = [IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]
    
    def get_serializer_class(self):
        """액션에 따른 시리얼라이저 선택"""
        if self.action == 'list':
            return BoardListSerializer
        elif self.action == 'retrieve':
            return BoardDetailSerializer
        elif self.action in ['create', 'update', 'partial_update']:
            return BoardCreateUpdateSerializer
        return BoardDetailSerializer
    
    def get_queryset(self):
        """쿼리셋 필터링"""
        queryset = Board.objects.select_related('author').prefetch_related('comments')
        
        # 카테고리 필터
        category = self.request.query_params.get('category')
        if category:
            queryset = queryset.filter(category=category)
        
        # 검색 기능
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) | 
                Q(content__icontains=search) |
                Q(author__username__icontains=search)
            )
        
        # 작성자 필터 (내가 쓴 글)
        author = self.request.query_params.get('author')
        if author == 'me' and self.request.user.is_authenticated:
            queryset = queryset.filter(author=self.request.user)
        
        return queryset
    
    def perform_create(self, serializer):
        """게시글 생성 시 작성자 설정"""
        serializer.save(author=self.request.user)
    
    def retrieve(self, request, *args, **kwargs):
        """게시글 상세 조회 (조회수 증가)"""
        instance = self.get_object()
        
        # 사용자 IP 주소 가져오기
        def get_client_ip(request):
            x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
            if x_forwarded_for:
                ip = x_forwarded_for.split(',')[0]
            else:
                ip = request.META.get('REMOTE_ADDR')
            return ip
        
        ip_address = get_client_ip(request)
        instance.increment_views(user=request.user, ip_address=ip_address)
        
        serializer = self.get_serializer(instance)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def categories(self, request):
        """카테고리 목록 반환"""
        categories = [
            {'value': choice[0], 'label': choice[1]} 
            for choice in Board.CATEGORY_CHOICES
        ]
        return Response(categories)
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def my_posts(self, request):
        """내가 작성한 게시글 목록"""
        queryset = self.get_queryset().filter(author=request.user)
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class CommentViewSet(viewsets.ModelViewSet):
    """댓글 ViewSet"""
    queryset = Comment.objects.all()
    
    def get_permissions(self):
        """액션별 권한 설정"""
        if self.action in ['create', 'reply']:
            # 댓글 작성과 답글 작성은 로그인한 사용자 누구나 가능
            permission_classes = [IsAuthenticated]
        else:
            # 수정, 삭제는 작성자만 가능
            permission_classes = [IsAuthenticated, IsAuthorOrReadOnly]
        
        return [permission() for permission in permission_classes]
    
    def get_serializer_class(self):
        """액션에 따른 시리얼라이저 선택"""
        if self.action in ['create', 'update', 'partial_update']:
            return CommentCreateUpdateSerializer
        return CommentSerializer
    
    def get_queryset(self):
        """특정 게시글의 댓글만 반환"""
        board_pk = self.request.query_params.get('board')
        if board_pk:
            return Comment.objects.filter(board_id=board_pk).select_related('author')
        return Comment.objects.select_related('author')
    
    def perform_create(self, serializer):
        """댓글 생성"""
        board_id = self.request.data.get('board')
        board = get_object_or_404(Board, id=board_id)
        serializer.save(author=self.request.user, board=board)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def reply(self, request, pk=None):
        """답글 작성"""
        parent_comment = self.get_object()
        serializer = CommentCreateUpdateSerializer(data=request.data)
        
        if serializer.is_valid():
            serializer.save(
                author=request.user,
                board=parent_comment.board,
                parent_comment=parent_comment
            )
            
            # 생성된 답글을 CommentSerializer로 반환
            response_serializer = CommentSerializer(
                serializer.instance,
                context={'request': request}
            )
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def my_comments(self, request):
        """내가 작성한 댓글 목록"""
        queryset = self.get_queryset().filter(author=request.user)
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data) 