from django.shortcuts import render
from django.conf import settings
import logging
from datetime import datetime, timedelta
from django.utils import timezone
from django.db import transaction
from rest_framework import status, generics, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiResponse

from .models import (
    UserSubscription, StockSymbol, StockQuote, StockCandle, StockRecommendation
)
from .serializers import (
    UserSubscriptionSerializer, StockSymbolSerializer, StockQuoteSerializer,
    StockCandleSerializer, StockRecommendationSerializer,
    StockRecommendationRequestSerializer, StockSearchSerializer,
    StockSearchResultSerializer, StockDataSerializer, SubscriptionStatusSerializer
)
from .permissions import IsSubscribedUser, CanMakeAPICall, IsOwnerOrReadOnly
from .services import StockDataService
from .ai_analysis import StockAnalysisService

logger = logging.getLogger(__name__)


class SubscriptionStatusView(APIView):
    """사용자 구독 상태 조회"""
    permission_classes = [AllowAny]
    
    @extend_schema(
        summary="구독 상태 조회",
        description="현재 사용자의 주식 추천 서비스 구독 상태를 조회합니다.",
        responses={
            200: SubscriptionStatusSerializer,
            404: OpenApiResponse(description="구독 정보 없음")
        }
    )
    def get(self, request):
        # 인증되지 않은 사용자는 기본값 반환
        if not request.user.is_authenticated:
            return Response({
                'is_subscribed': True,  # 기본적으로 사용 가능
                'subscription_type': 'free',
                'api_calls_remaining': 100,
                'api_calls_limit': 100,
                'expires_at': None
            })
        
        try:
            subscription = UserSubscription.objects.get(user=request.user)
            data = {
                'is_subscribed': True,
                'subscription_type': subscription.subscription_type,
                'api_calls_remaining': subscription.api_calls_limit - subscription.api_calls_count,
                'api_calls_limit': subscription.api_calls_limit,
                'expires_at': subscription.end_date
            }
            
            if not subscription.is_subscription_valid():
                data['is_subscribed'] = False
                data['error'] = 'subscription_expired'
                
            return Response(data)
            
        except UserSubscription.DoesNotExist:
            # 구독이 없어도 기본 서비스 제공
            return Response({
                'is_subscribed': True,
                'subscription_type': 'free',
                'api_calls_remaining': 100,
                'api_calls_limit': 100,
                'expires_at': None
            })


class StockSearchView(APIView):
    """주식 검색"""
    permission_classes = [AllowAny]
    
    @extend_schema(
        summary="주식 검색",
        description="주식명 또는 심볼로 주식을 검색합니다.",
        parameters=[
            OpenApiParameter(
                name='query',
                type=str,
                location=OpenApiParameter.QUERY,
                description='검색할 주식명 또는 심볼',
                required=True
            )
        ],
        responses={
            200: StockSearchResultSerializer(many=True),
            400: OpenApiResponse(description="잘못된 요청")
        }
    )
    def get(self, request):
        query = request.query_params.get('query', '').strip()
        
        if not query:
            return Response({
                'error': 'query_required',
                'message': '검색어를 입력해주세요.'
            }, status=status.HTTP_400_BAD_REQUEST)

        try:
            # 한글 인코딩 처리
            import urllib.parse
            decoded_query = urllib.parse.unquote(query)
            
            stock_service = StockDataService()
            results = stock_service.search_stocks(decoded_query)
            
            serializer = StockSearchResultSerializer(results, many=True)
            return Response({
                'query': decoded_query,
                'results': serializer.data,
                'count': len(results)
            })
            
        except Exception as e:
            logger.error(f"Stock search error: {e}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            return Response({
                'error': 'search_failed',
                'message': '검색 중 오류가 발생했습니다.',
                'debug': str(e) if settings.DEBUG else None
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class StockQuoteView(APIView):
    """실시간 주식 시세 조회"""
    permission_classes = [AllowAny]
    
    @extend_schema(
        summary="실시간 주식 시세 조회",
        description="특정 주식의 실시간 시세를 조회합니다.",
        parameters=[
            OpenApiParameter(
                name='symbol',
                type=str,
                location=OpenApiParameter.PATH,
                description='주식 심볼 (예: 005930)',
                required=True
            )
        ],
        responses={
            200: StockQuoteSerializer,
            404: OpenApiResponse(description="주식 정보 없음")
        }
    )
    def get(self, request, symbol):
        try:
            stock_service = StockDataService()
            quote = stock_service.get_latest_quote(symbol)
            
            if not quote:
                return Response({
                    'error': 'quote_not_found',
                    'message': f'주식 {symbol}의 시세 정보를 찾을 수 없습니다.'
                }, status=status.HTTP_404_NOT_FOUND)
            
            serializer = StockQuoteSerializer(quote)
            return Response(serializer.data)
            
        except Exception as e:
            logger.error(f"Quote retrieval error for {symbol}: {e}")
            return Response({
                'error': 'quote_failed',
                'message': '시세 조회 중 오류가 발생했습니다.'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class StockCandlesView(APIView):
    """주식 캔들 데이터 조회"""
    permission_classes = [AllowAny]
    
    @extend_schema(
        summary="주식 캔들 데이터 조회",
        description="특정 주식의 캔들 데이터를 조회합니다.",
        parameters=[
            OpenApiParameter(
                name='symbol',
                type=str,
                location=OpenApiParameter.PATH,
                description='주식 심볼',
                required=True
            ),
            OpenApiParameter(
                name='resolution',
                type=str,
                location=OpenApiParameter.QUERY,
                description='캔들 해상도 (D, W, M, 1, 5, 15, 30, 60)',
                default='D'
            ),
            OpenApiParameter(
                name='days',
                type=int,
                location=OpenApiParameter.QUERY,
                description='조회할 일수',
                default=30
            )
        ],
        responses={
            200: StockCandleSerializer(many=True),
            404: OpenApiResponse(description="캔들 데이터 없음")
        }
    )
    def get(self, request, symbol):
        resolution = request.query_params.get('resolution', 'D')
        days = int(request.query_params.get('days', 30))
        
        try:
            stock_symbol = StockSymbol.objects.get(symbol=symbol)
            candles = stock_symbol.candles.filter(
                resolution=resolution
            ).order_by('-timestamp')[:days]
            
            if not candles.exists():
                # 데이터가 없으면 API에서 가져오기 시도
                stock_service = StockDataService()
                stock_service.update_candles(symbol, resolution, days)
                
                candles = stock_symbol.candles.filter(
                    resolution=resolution
                ).order_by('-timestamp')[:days]
            
            serializer = StockCandleSerializer(candles, many=True)
            return Response({
                'symbol': symbol,
                'resolution': resolution,
                'candles': serializer.data,
                'count': len(serializer.data)
            })
            
        except StockSymbol.DoesNotExist:
            return Response({
                'error': 'symbol_not_found',
                'message': f'주식 심볼 {symbol}을 찾을 수 없습니다.'
            }, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.error(f"Candles retrieval error for {symbol}: {e}")
            return Response({
                'error': 'candles_failed',
                'message': '캔들 데이터 조회 중 오류가 발생했습니다.'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class StockRecommendationView(APIView):
    """주식 매수/매도 추천"""
    permission_classes = [AllowAny]
    
    @extend_schema(
        summary="주식 추천 요청",
        description="AI를 활용한 주식 매수/매도가 추천을 요청합니다.",
        request=StockRecommendationRequestSerializer,
        responses={
            200: StockRecommendationSerializer,
            400: OpenApiResponse(description="잘못된 요청"),
            403: OpenApiResponse(description="권한 없음 또는 구독 필요")
        }
    )
    def post(self, request):
        serializer = StockRecommendationRequestSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response({
                'error': 'validation_failed',
                'message': '요청 데이터가 올바르지 않습니다.',
                'details': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
        symbol = serializer.validated_data['symbol']
        user_profile = serializer.validated_data.get('user_profile', {})
        risk_tolerance = user_profile.get('risk_tolerance', 'medium')
        investment_amount = user_profile.get('investment_amount', 1000000)
        
        # 심볼에서 거래소 분리 (있는 경우)
        if ':' in symbol:
            symbol_part, exchange_part = symbol.split(':', 1)
        else:
            symbol_part = symbol
            exchange_part = 'KOSPI'
        
        try:
            with transaction.atomic():
                # 인증된 사용자인 경우에만 구독 정보 확인
                subscription = None
                if request.user.is_authenticated:
                    try:
                        subscription = UserSubscription.objects.select_for_update().get(user=request.user)
                        
                        if not subscription.can_make_api_call():
                            return Response({
                                'error': 'api_limit_exceeded',
                                'message': f'월간 API 호출 한도({subscription.api_calls_limit}회)를 초과했습니다.'
                            }, status=status.HTTP_403_FORBIDDEN)
                    except UserSubscription.DoesNotExist:
                        # 구독이 없어도 계속 진행
                        pass
                
                # 주식 심볼 확인 또는 생성
                try:
                    stock_symbol = StockSymbol.objects.get(symbol=symbol_part)
                except StockSymbol.DoesNotExist:
                    # 새로운 심볼이면 기본 정보로 생성
                    stock_symbol = StockSymbol.objects.create(
                        symbol=symbol_part,
                        exchange=exchange_part,
                        description=f"{symbol_part} Stock",
                        currency='KRW'
                    )
                
                # 추천 요청 생성 (인증되지 않은 사용자는 user=None)
                recommendation = StockRecommendation.objects.create(
                    user=request.user if request.user.is_authenticated else None,
                    symbol=stock_symbol,
                    current_price=0,  # 임시값, 분석 과정에서 업데이트
                    user_profile_data=user_profile,
                    status='pending'
                )
                
                try:
                    # 금융위원회 API로 가격 분석 및 추천 생성
                    stock_service = StockDataService()
                    analysis_result = stock_service.get_price_analysis(symbol_part)
                    
                    if 'error' in analysis_result:
                        raise Exception(analysis_result['error'])
                    
                    # 현재가 업데이트
                    current_price = analysis_result.get('current_price', 0)
                    recommendation.current_price = current_price
                    
                    # AI 분석 서비스로 종합 추천 생성
                    analysis_service = StockAnalysisService()
                    ai_analysis = analysis_service.analyze_stock_with_market_data(
                        symbol=symbol_part,
                        market_data=analysis_result,
                        risk_tolerance=risk_tolerance,
                        investment_amount=investment_amount
                    )
                    
                    # 매수/매도 추천가 설정
                    buy_price = analysis_result.get('buy_price', 0)
                    sell_price = analysis_result.get('sell_price', 0)
                    
                    # 추천 결과 저장
                    recommendation.recommended_buy_price = buy_price
                    recommendation.recommended_sell_price = sell_price
                    recommendation.confidence_score = ai_analysis.get('confidence', 0.7)
                    recommendation.analysis_data = {
                        'technical_analysis': analysis_result,
                        'ai_analysis': ai_analysis,
                        'buy_price': buy_price,
                        'sell_price': sell_price,
                        'support_level': analysis_result.get('support_level', 0),
                        'resistance_level': analysis_result.get('resistance_level', 0),
                        'volatility': analysis_result.get('volatility', 0),
                        'market_analysis': analysis_result.get('analysis', ''),
                        'stock_name': analysis_result.get('stock_name', ''),
                    }
                    recommendation.status = 'completed'
                    recommendation.completed_at = timezone.now()
                    recommendation.save()
                    
                    # API 호출 횟수 증가 (구독이 있는 경우에만)
                    if subscription:
                        subscription.increment_api_calls()
                    
                    user_info = request.user.username if request.user.is_authenticated else "anonymous"
                    logger.info(f"Generated recommendation for {user_info}: {symbol_part}")
                    
                    serializer = StockRecommendationSerializer(recommendation)
                    return Response(serializer.data)
                    
                except Exception as analysis_error:
                    logger.error(f"Analysis error for {symbol_part}: {analysis_error}")
                    
                    # 분석 실패 시 추천 상태 업데이트
                    recommendation.status = 'failed'
                    recommendation.error_message = str(analysis_error)
                    recommendation.save()
                    
                    return Response({
                        'error': 'analysis_failed',
                        'message': '주식 분석 중 오류가 발생했습니다.',
                        'details': str(analysis_error)
                    }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
                
        # UserSubscription.DoesNotExist 예외는 이미 위에서 처리했으므로 제거
        except Exception as e:
            logger.error(f"Recommendation request error: {e}")
            return Response({
                'error': 'request_failed',
                'message': '추천 요청 중 오류가 발생했습니다.'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @extend_schema(
        summary="사용자 추천 이력 조회",
        description="현재 사용자의 주식 추천 이력을 조회합니다.",
        parameters=[
            OpenApiParameter(
                name='status',
                type=str,
                location=OpenApiParameter.QUERY,
                description='추천 상태 필터 (pending, completed, failed)',
                required=False
            ),
            OpenApiParameter(
                name='symbol',
                type=str,
                location=OpenApiParameter.QUERY,
                description='주식 심볼 필터',
                required=False
            )
        ],
        responses={
            200: StockRecommendationSerializer(many=True)
        }
    )
    def get(self, request):
        # 인증되지 않은 사용자는 빈 결과 반환
        if not request.user.is_authenticated:
            return Response({
                'recommendations': [],
                'count': 0
            })
            
        queryset = StockRecommendation.objects.filter(user=request.user).order_by('-requested_at')
        
        # 필터링
        status_filter = request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        symbol_filter = request.query_params.get('symbol')
        if symbol_filter:
            queryset = queryset.filter(symbol__symbol__icontains=symbol_filter)
        
        # 페이지네이션 (최근 20개)
        queryset = queryset[:20]
        
        serializer = StockRecommendationSerializer(queryset, many=True)
        return Response({
            'recommendations': serializer.data,
            'count': len(serializer.data)
        })


class UserSubscriptionView(generics.RetrieveUpdateAPIView):
    """사용자 구독 정보 조회 및 수정"""
    serializer_class = UserSubscriptionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_object(self):
        subscription, created = UserSubscription.objects.get_or_create(
            user=self.request.user,
            defaults={
                'subscription_type': 'basic',
                'api_calls_limit': 100
            }
        )
        return subscription


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def sync_symbols(request):
    """주요 주식 심볼 동기화 (관리자용)"""
    if not request.user.is_staff:
        return Response({
            'error': 'permission_denied',
            'message': '관리자만 심볼 동기화를 수행할 수 있습니다.'
        }, status=status.HTTP_403_FORBIDDEN)
    
    try:
        stock_service = StockDataService()
        
        # 주요 주식 심볼 동기화
        count = stock_service.sync_stock_symbols()
        
        return Response({
            'message': '주요 주식 심볼 동기화가 완료되었습니다.',
            'symbols_created': count
        })
        
    except Exception as e:
        logger.error(f"Symbol sync error: {e}")
        return Response({
            'error': 'sync_failed',
            'message': '심볼 동기화 중 오류가 발생했습니다.',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def health_check(request):
    """API 상태 확인"""
    return Response({
        'status': 'healthy',
        'timestamp': timezone.now().isoformat(),
        'user': request.user.username if request.user.is_authenticated else None
    })
