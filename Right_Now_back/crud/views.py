from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from django.shortcuts import get_object_or_404
from django.db.models import Q, Count, Case, When, IntegerField
from .models import Board, Comment, BoardLike, CommentLike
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
        """쿼리셋 필터링 및 정렬"""
        queryset = Board.objects.select_related('author').prefetch_related('comments', 'board_likes')
        
        # 좋아요 수 어노테이션 추가
        queryset = queryset.annotate(
            likes_count_db=Count(
                Case(
                    When(board_likes__like_type='like', then=1),
                    output_field=IntegerField()
                )
            ),
            dislikes_count_db=Count(
                Case(
                    When(board_likes__like_type='dislike', then=1),
                    output_field=IntegerField()
                )
            )
        )
        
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
        
        # 정렬 기능 (좋아요 수가 많은 순서대로, 동일하면 최신순)
        ordering = self.request.query_params.get('ordering', 'popular')
        if ordering == 'popular':
            queryset = queryset.order_by('-likes_count_db', '-created_at')
        elif ordering == 'latest':
            queryset = queryset.order_by('-created_at')
        elif ordering == 'oldest':
            queryset = queryset.order_by('created_at')
        elif ordering == 'views':
            queryset = queryset.order_by('-views', '-created_at')
        else:
            queryset = queryset.order_by('-likes_count_db', '-created_at')
        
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
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def like(self, request, pk=None):
        """게시글 좋아요/싫어요"""
        board = self.get_object()
        like_type = request.data.get('like_type')  # 'like' 또는 'dislike'
        
        if like_type not in ['like', 'dislike']:
            return Response(
                {'error': '올바른 좋아요 타입을 선택해주세요.'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 기존 좋아요/싫어요 확인
        existing_like = BoardLike.objects.filter(board=board, user=request.user).first()
        
        if existing_like:
            if existing_like.like_type == like_type:
                # 같은 타입이면 취소 (삭제)
                existing_like.delete()
                message = f"{like_type} 취소"
            else:
                # 다른 타입이면 변경
                existing_like.like_type = like_type
                existing_like.save()
                message = f"{like_type}로 변경"
        else:
            # 새로운 좋아요/싫어요 생성
            BoardLike.objects.create(board=board, user=request.user, like_type=like_type)
            message = f"{like_type} 추가"
        
        # 업데이트된 좋아요/싫어요 수 반환
        return Response({
            'message': message,
            'likes_count': board.likes_count,
            'dislikes_count': board.dislikes_count,
            'user_like_status': board.get_user_like_status(request.user)
        })
    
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
        if self.action in ['create', 'reply', 'like']:
            # 댓글 작성, 답글 작성, 좋아요는 로그인한 사용자 누구나 가능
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
        queryset = Comment.objects.select_related('author').prefetch_related('comment_likes')
        
        if board_pk:
            queryset = queryset.filter(board_id=board_pk)
        
        # 정렬 기능
        ordering = self.request.query_params.get('ordering', 'latest')
        if ordering == 'popular':
            # 좋아요 수 기준 정렬
            queryset = queryset.annotate(
                likes_count_db=Count(
                    Case(
                        When(comment_likes__like_type='like', then=1),
                        output_field=IntegerField()
                    )
                )
            ).order_by('-likes_count_db', '-created_at')
        else:
            # 기본: 최신순
            queryset = queryset.order_by('created_at')
        
        return queryset
    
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
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def like(self, request, pk=None):
        """댓글 좋아요/싫어요"""
        comment = self.get_object()
        like_type = request.data.get('like_type')  # 'like' 또는 'dislike'
        
        if like_type not in ['like', 'dislike']:
            return Response(
                {'error': '올바른 좋아요 타입을 선택해주세요.'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 기존 좋아요/싫어요 확인
        existing_like = CommentLike.objects.filter(comment=comment, user=request.user).first()
        
        if existing_like:
            if existing_like.like_type == like_type:
                # 같은 타입이면 취소 (삭제)
                existing_like.delete()
                message = f"{like_type} 취소"
            else:
                # 다른 타입이면 변경
                existing_like.like_type = like_type
                existing_like.save()
                message = f"{like_type}로 변경"
        else:
            # 새로운 좋아요/싫어요 생성
            CommentLike.objects.create(comment=comment, user=request.user, like_type=like_type)
            message = f"{like_type} 추가"
        
        # 업데이트된 좋아요/싫어요 수 반환
        return Response({
            'message': message,
            'likes_count': comment.likes_count,
            'dislikes_count': comment.dislikes_count,
            'user_like_status': comment.get_user_like_status(request.user)
        })
    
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