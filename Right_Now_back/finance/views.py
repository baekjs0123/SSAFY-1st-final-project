from django.conf import settings
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.http import JsonResponse
import requests
from .models import DepositProducts, DepositOptions, SavingProducts, SavingOptions, UserSubscription
from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import JSONParser, FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework import status
from .serializers import DepositProductsSerializer, DepositOptionsSerializer, SavingProductsSerializer, SavingOptionsSerializer
from django.shortcuts import get_object_or_404

import os
import pandas as pd
import openai
import json

# 정기예금 상품 목록 및 옵션 목록 저장 (모든 페이지 저장)
@api_view(['GET'])
def get_save_deposit_products(request):
    try:
        # 1) API 호출 (모든 페이지 데이터 가져오기)
        URL = 'https://finlife.fss.or.kr/finlifeapi/depositProductsSearch.json'
        
        # 첫 페이지를 호출하여 총 페이지 수 확인
        params = {
            'auth': settings.API_KEY,
            'topFinGrpNo': '020000',
            'pageNo': 1,
        }
        
        first_resp = requests.get(URL, params=params)
        first_resp.raise_for_status()
        first_result = first_resp.json().get('result', {})
        
        # 총 상품 수와 페이지 수 계산
        total_count = first_result.get('total_count', 0)
        max_page_no = first_result.get('max_page_no', 1)
        
        # 모든 상품과 옵션을 저장할 리스트
        all_products = []
        all_options = []
        
        # 모든 페이지 처리
        for page_no in range(1, max_page_no + 1):
            params['pageNo'] = page_no
            resp = requests.get(URL, params=params)
            resp.raise_for_status()
            result = resp.json().get('result', {})
            
            # 각 페이지의 상품과 옵션 추가
            all_products.extend(result.get('baseList', []))
            all_options.extend(result.get('optionList', []))

        # 2) 상품 저장(get_or_create)
        saved_products = {}
        for prod in all_products:
            code = prod.get('fin_prdt_cd')
            obj, created = DepositProducts.objects.get_or_create(
                fin_prdt_cd=code,
                defaults={
                    'kor_co_nm':   prod.get('kor_co_nm'),
                    'fin_prdt_nm': prod.get('fin_prdt_nm'),
                    'etc_note':    prod.get('etc_note'),
                    'join_deny':   prod.get('join_deny'),
                    'join_member': prod.get('join_member'),
                    'join_way':    prod.get('join_way'),
                    'spcl_cnd':    prod.get('spcl_cnd'),
                }
            )
            saved_products[code] = obj

        # 3) 옵션 저장(get_or_create + 금리 기본값 처리)
        for opt in all_options:
            code = opt.get('fin_prdt_cd')
            product_obj = saved_products.get(code)
            if not product_obj:
                print(f"Product not found for option: {code}")
                continue

            # 금리 값이 None이면 -1로 대체
            rate1 = opt.get('intr_rate')
            rate2 = opt.get('intr_rate2')
            intr_rate  = rate1 if rate1 is not None else -1
            intr_rate2 = rate2 if rate2 is not None else -1

            DepositOptions.objects.get_or_create(
                product=product_obj,
                fin_prdt_cd=opt.get('fin_prdt_cd'),
                save_trm=opt.get('save_trm'),
                intr_rate_type_nm=opt.get('intr_rate_type_nm'),
                defaults={
                    'intr_rate':  intr_rate,
                    'intr_rate2': intr_rate2,
                }
            )

        return Response({
            'message': 'okay',
            'total_products': len(all_products),
            'total_pages': max_page_no
        })

    except requests.RequestException as e:
        return JsonResponse({'error': f'API 요청 실패: {e}'}, status=502)
    except Exception as e:
        return JsonResponse({'error': f'처리 중 오류 발생: {e}'}, status=500)

# 적금 상품 목록 및 옵션 목록 저장 (모든 페이지 저장)
@api_view(['GET'])
def get_save_saving_products(request):
    try:
        # 1) API 호출 (모든 페이지 데이터 가져오기)
        URL = 'https://finlife.fss.or.kr/finlifeapi/savingProductsSearch.json'
        
        # 첫 페이지를 호출하여 총 페이지 수 확인
        params = {
            'auth': settings.API_KEY,
            'topFinGrpNo': '020000',
            'pageNo': 1,
        }
        
        first_resp = requests.get(URL, params=params)
        first_resp.raise_for_status()
        first_result = first_resp.json().get('result', {})
        
        # 총 상품 수와 페이지 수 계산
        total_count = first_result.get('total_count', 0)
        max_page_no = first_result.get('max_page_no', 1)
        
        # 모든 상품과 옵션을 저장할 리스트
        all_products = []
        all_options = []
        
        # 모든 페이지 처리
        for page_no in range(1, max_page_no + 1):
            params['pageNo'] = page_no
            resp = requests.get(URL, params=params)
            resp.raise_for_status()
            result = resp.json().get('result', {})
            
            # 각 페이지의 상품과 옵션 추가
            all_products.extend(result.get('baseList', []))
            all_options.extend(result.get('optionList', []))

        # 2) 상품 저장(get_or_create)
        saved_products = {}
        for prod in all_products:
            code = prod.get('fin_prdt_cd')
            obj, created = SavingProducts.objects.get_or_create(
                fin_prdt_cd=code,
                defaults={
                    'kor_co_nm':   prod.get('kor_co_nm'),
                    'fin_prdt_nm': prod.get('fin_prdt_nm'),
                    'etc_note':    prod.get('etc_note'),
                    'join_deny':   prod.get('join_deny'),
                    'join_member': prod.get('join_member'),
                    'join_way':    prod.get('join_way'),
                    'spcl_cnd':    prod.get('spcl_cnd'),
                    'mtrt_int':    prod.get('mtrt_int'),
                }
            )
            saved_products[code] = obj

        # 3) 옵션 저장(get_or_create + 금리 기본값 처리)
        for opt in all_options:
            code = opt.get('fin_prdt_cd')
            product_obj = saved_products.get(code)
            if not product_obj:
                print(f"Product not found for option: {code}")
                continue

            # 금리 값이 None이면 -1로 대체
            rate1 = opt.get('intr_rate')
            rate2 = opt.get('intr_rate2')
            intr_rate  = rate1 if rate1 is not None else -1
            intr_rate2 = rate2 if rate2 is not None else -1

            SavingOptions.objects.get_or_create(
                product=product_obj,
                fin_prdt_cd=opt.get('fin_prdt_cd'),
                save_trm=opt.get('save_trm'),
                intr_rate_type_nm=opt.get('intr_rate_type_nm'),
                defaults={
                    'intr_rate':  intr_rate,
                    'intr_rate2': intr_rate2,
                    'rsrv_type_nm': opt.get('rsrv_type_nm'),
                }
            )

        return Response({
            'message': 'okay',
            'total_products': len(all_products),
            'total_pages': max_page_no
        })

    except requests.RequestException as e:
        return JsonResponse({'error': f'API 요청 실패: {e}'}, status=502)
    except Exception as e:
        return JsonResponse({'error': f'처리 중 오류 발생: {e}'}, status=500)

# 전체 정기예금 상품 목록 출력, 정기예금 상품 추가하기
@api_view(["GET", "POST"])
@parser_classes([JSONParser, FormParser, MultiPartParser])
def deposit_products(request):
    # — GET: 전체 상품 목록 조회 —
    if request.method == "GET":
        products = DepositProducts.objects.all()
        serializer = DepositProductsSerializer(products, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

# 전체 적금 상품 목록 출력 및 적금 상품 추가하기
@api_view(["GET", "POST"])
@parser_classes([JSONParser, FormParser, MultiPartParser])
def saving_products(request):
    # — GET: 전체 상품 목록 조회 —
    if request.method == "GET":
        products = SavingProducts.objects.all()
        serializer = SavingProductsSerializer(products, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

# 특정 상품의 옵션 리스트 출력
@api_view(['GET'])
def deposit_product_options(request, fin_prdt_cd):
    # 해당 상품 코드에 연결된 옵션 조회
    options = DepositOptions.objects.filter(fin_prdt_cd=fin_prdt_cd)

    if not options.exists():
        print("No options found")
        return Response({'message': '해당 상품의 옵션이 존재하지 않습니다.'}, status=status.HTTP_404_NOT_FOUND)
    serializer = DepositOptionsSerializer(options, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)

# 특정 적금 상품의 옵션 리스트 출력
@api_view(['GET'])
def saving_product_options(request, fin_prdt_cd):
    # 해당 상품 코드에 연결된 옵션 조회
    options = SavingOptions.objects.filter(fin_prdt_cd=fin_prdt_cd)

    if not options.exists():
        print("No options found")
        return Response({'message': '해당 상품의 옵션이 존재하지 않습니다.'}, status=status.HTTP_404_NOT_FOUND)
    serializer = SavingOptionsSerializer(options, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)

# 금/은 가격 데이터 제공 API
@api_view(['GET'])
def commodity_prices(request):
    commodity_type = request.GET.get('type')  # 기본값은 gold
    
    try:
        # 데이터 파일 경로 설정
        if commodity_type == 'gold':
            file_path = os.path.join(settings.BASE_DIR, 'data', 'Gold_prices.xlsx')
        else:
            file_path = os.path.join(settings.BASE_DIR, 'data', 'Silver_prices.xlsx')
        
        # 파일 존재 여부 확인
        if not os.path.exists(file_path):
            return Response({'error': f'{commodity_type} 가격 데이터 파일을 찾을 수 없습니다.'}, 
                            status=status.HTTP_404_NOT_FOUND)
        
        # 엑셀 파일 읽기
        df = pd.read_excel(file_path)
        
        # 날짜 컬럼이 있는지 확인하고 날짜 형식으로 변환
        if 'Date' in df.columns:
            df['Date'] = pd.to_datetime(df['Date']).dt.strftime('%Y-%m-%d')
        elif '날짜' in df.columns:
            df['Date'] = pd.to_datetime(df['날짜']).dt.strftime('%Y-%m-%d')
            df = df.rename(columns={'날짜': 'Date'})
        
        # 가격 컬럼 확인 및 변환
        if 'Price' in df.columns:
            price_column = 'Price'
        elif '가격' in df.columns:
            price_column = '가격'
            df = df.rename(columns={'가격': 'Price'})
        else:
            # 데이터 포맷이 다른 경우를 위한 예외 처리
            numeric_columns = df.select_dtypes(include=['number']).columns
            if len(numeric_columns) > 0:
                price_column = numeric_columns[0]
                df = df.rename(columns={price_column: 'Price'})
                price_column = 'Price'
            else:
                return Response({'error': '가격 데이터를 찾을 수 없습니다.'}, 
                               status=status.HTTP_400_BAD_REQUEST)
        
        # 필요한 컬럼만 선택해서 딕셔너리 목록으로 변환
        result = df[['Date', 'Price']].to_dict(orient='records')
        
        return Response({
            'commodity_type': commodity_type,
            'data': result
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({'error': f'데이터 처리 중 오류 발생: {str(e)}'}, 
                       status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# 상품 가입하기 (예금/적금)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def subscribe_product(request):
    """사용자가 예적금 상품에 가입"""
    try:
        user = request.user
        product_type = request.data.get('product_type')  # 'deposit' or 'saving'
        product_code = request.data.get('product_code')
        save_term = request.data.get('save_term')  # 가입 기간
        
        if not all([product_type, product_code]):
            return Response({
                'error': '상품 타입과 상품 코드가 필요합니다.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # 이미 가입한 상품인지 확인
        existing_subscription = UserSubscription.objects.filter(
            user=user,
            product_code=product_code,
            product_type=product_type
        ).first()
        
        if existing_subscription:
            return Response({
                'error': '이미 가입한 상품입니다.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # 상품 정보 가져오기
        if product_type == 'deposit':
            product = get_object_or_404(DepositProducts, fin_prdt_cd=product_code)
            # 해당 기간의 옵션 정보 가져오기
            option = None
            if save_term:
                option = DepositOptions.objects.filter(
                    product=product,
                    save_trm=save_term
                ).first()
        else:  # saving
            product = get_object_or_404(SavingProducts, fin_prdt_cd=product_code)
            # 해당 기간의 옵션 정보 가져오기
            option = None
            if save_term:
                option = SavingOptions.objects.filter(
                    product=product,
                    save_trm=save_term
                ).first()
        
        # 가입 정보 저장
        subscription = UserSubscription.objects.create(
            user=user,
            product_type=product_type,
            product_code=product_code,
            product_name=product.fin_prdt_nm,
            bank_name=product.kor_co_nm,
            interest_rate=option.intr_rate if option else None,
            max_interest_rate=option.intr_rate2 if option else None,
            save_term=save_term if save_term else None
        )
        
        return Response({
            'message': '상품 가입이 완료되었습니다.',
            'subscription_id': subscription.id,
            'product_name': subscription.product_name,
            'bank_name': subscription.bank_name
        }, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        return Response({
            'error': f'가입 처리 중 오류가 발생했습니다: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# 상품 가입 취소
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def unsubscribe_product(request):
    """사용자가 가입한 상품을 취소"""
    try:
        user = request.user
        product_type = request.data.get('product_type')
        product_code = request.data.get('product_code')
        
        if not all([product_type, product_code]):
            return Response({
                'error': '상품 타입과 상품 코드가 필요합니다.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        subscription = UserSubscription.objects.filter(
            user=user,
            product_code=product_code,
            product_type=product_type
        ).first()
        
        if not subscription:
            return Response({
                'error': '가입한 상품이 아닙니다.'
            }, status=status.HTTP_404_NOT_FOUND)
        
        product_name = subscription.product_name
        subscription.delete()
        
        return Response({
            'message': f'{product_name} 상품 가입이 취소되었습니다.'
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'error': f'가입 취소 처리 중 오류가 발생했습니다: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# 사용자 가입 상품 목록 조회
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_subscriptions(request):
    """사용자가 가입한 모든 상품 목록 조회"""
    try:
        user = request.user
        subscriptions = UserSubscription.objects.filter(user=user)
        
        subscription_data = []
        for sub in subscriptions:
            subscription_data.append({
                'id': sub.id,
                'product_type': sub.product_type,
                'product_code': sub.product_code,
                'product_name': sub.product_name,
                'bank_name': sub.bank_name,
                'interest_rate': sub.interest_rate,
                'max_interest_rate': sub.max_interest_rate,
                'save_term': sub.save_term,
                'subscribed_at': sub.subscribed_at.strftime('%Y-%m-%d')
            })
        
        return Response({
            'subscriptions': subscription_data,
            'total_count': len(subscription_data)
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'error': f'가입 상품 조회 중 오류가 발생했습니다: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# 상품 가입 상태 확인
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def check_subscription_status(request, product_type, product_code):
    """특정 상품의 가입 상태 확인"""
    try:
        user = request.user
        is_subscribed = UserSubscription.objects.filter(
            user=user,
            product_code=product_code,
            product_type=product_type
        ).exists()
        
        return Response({
            'is_subscribed': is_subscribed
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'error': f'가입 상태 확인 중 오류가 발생했습니다: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
def chatbot_recommend_products(request):
    """
    OpenAI API를 활용한 금융상품 추천 챗봇
    사용자 정보를 기반으로 적절한 금융상품을 추천
    """
    try:
        # OpenAI API 키 설정
        openai_api_key = getattr(settings, 'OPENAI_API_KEY', None) or os.getenv('OPENAI_API_KEY')
        if not openai_api_key:
            return Response({
                'error': 'OpenAI API 키가 설정되지 않았습니다.'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        # 요청 데이터 파싱
        user_message = request.data.get('message', '')
        user_info = request.data.get('user_info', {})
        conversation_history = request.data.get('conversation_history', [])
        
        # 로그인된 사용자의 경우 프로필에서 정보 가져오기
        profile_info = {}
        if hasattr(request, 'user') and request.user.is_authenticated:
            current_user = request.user
            profile_info = {
                'salary': current_user.salary,
                'age': current_user.age,
                'savings_type': current_user.savings_type,
                'main_bank': current_user.main_bank,
                'current_assets': current_user.current_assets
            }
            print(f"DEBUG: 사용자 {current_user.username}의 프로필 정보:")
            print(f"  - 연봉: {current_user.salary}")
            print(f"  - 나이: {current_user.age}")
            print(f"  - 저축성향: {current_user.savings_type}")
        else:
            print("DEBUG: 인증되지 않은 사용자 또는 사용자 정보 없음")
        
        if not user_message:
            return Response({
                'error': '메시지가 필요합니다.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # 현재 DB에 있는 금융상품 정보 조회
        preferred_product_type = request.data.get('preferred_product_type')
        products_info = []

        if preferred_product_type == 'deposit':
            # 예금 상품만 조회
            deposit_products = DepositProducts.objects.all()[:10]
            saving_products = []
            
            for product in deposit_products:
                options = product.depositoptions_set.all()[:3]
                product_text = f"""
                예금상품: {product.fin_prdt_nm} ({product.kor_co_nm})
                가입대상: {product.join_member}
                가입방법: {product.join_way}
                우대조건: {product.spcl_cnd}
                금리옵션: {', '.join([f"{opt.save_trm}개월 {opt.intr_rate}~{opt.intr_rate2}%" for opt in options])}
                """
                products_info.append(product_text)

        elif preferred_product_type == 'saving':
            # 적금 상품만 조회
            deposit_products = []
            saving_products = SavingProducts.objects.all()[:10]
            
            for product in saving_products:
                options = product.savingoptions_set.all()[:3]
                product_text = f"""
                적금상품: {product.fin_prdt_nm} ({product.kor_co_nm})
                가입대상: {product.join_member}
                가입방법: {product.join_way}
                우대조건: {product.spcl_cnd}
                금리옵션: {', '.join([f"{opt.save_trm}개월 {opt.intr_rate}~{opt.intr_rate2}%" for opt in options])}
                """
                products_info.append(product_text)

        else:
            # 타입이 지정되지 않은 경우 모든 상품 조회
            deposit_products = DepositProducts.objects.all()[:10]
            saving_products = SavingProducts.objects.all()[:10]
            
            for product in deposit_products:
                options = product.depositoptions_set.all()[:3]
                product_text = f"""
                예금상품: {product.fin_prdt_nm} ({product.kor_co_nm})
                가입대상: {product.join_member}
                가입방법: {product.join_way}
                우대조건: {product.spcl_cnd}
                금리옵션: {', '.join([f"{opt.save_trm}개월 {opt.intr_rate}~{opt.intr_rate2}%" for opt in options])}
                """
                products_info.append(product_text)
            
            for product in saving_products:
                options = product.savingoptions_set.all()[:3]
                product_text = f"""
                적금상품: {product.fin_prdt_nm} ({product.kor_co_nm})
                가입대상: {product.join_member}
                가입방법: {product.join_way}
                우대조건: {product.spcl_cnd}
                금리옵션: {', '.join([f"{opt.save_trm}개월 {opt.intr_rate}~{opt.intr_rate2}%" for opt in options])}
                """
                products_info.append(product_text)

        products_context = '\n'.join(products_info)
        
        # 사용자 프로필에서 이미 확인된 정보들 확인
        profile_salary = profile_info.get('salary')
        user_salary = user_info.get('salary')
        
        has_valid_salary = False
        if profile_salary and isinstance(profile_salary, (int, float)) and profile_salary >= 1000000:
            has_valid_salary = True
            print(f"DEBUG: 프로필에서 유효한 연봉 확인: {profile_salary:,}원")
        elif user_salary and user_salary != '미확인':
            has_valid_salary = True
            print(f"DEBUG: 채팅에서 수집된 연봉 정보 확인: {user_salary}")
        else:
            print(f"DEBUG: 유효한 연봉 정보 없음 - 프로필: {profile_salary}, 채팅: {user_salary}")
        
        has_valid_age = profile_info.get('age') or (user_info.get('age') and user_info.get('age') != '미확인')
        has_valid_savings_type = profile_info.get('savings_type') or (user_info.get('saving_type') and user_info.get('saving_type') != '미확인')
        
        # 정보 수집이 필요한 항목 목록 생성
        info_to_collect = []
        if not has_valid_salary:
            info_to_collect.append("연봉/소득 (연 100만원 이상)")
        if not (user_info.get('investment_type') and user_info.get('investment_type') != '미확인'):
            info_to_collect.append("투자 성향 (공격적/중립/안정적)")
        if not has_valid_savings_type:
            info_to_collect.append("저축 성향 (단기/중기/장기)")
        if not has_valid_age:
            info_to_collect.append("나이")
        if not (user_info.get('existing_products') and user_info.get('existing_products') != '미확인'):
            info_to_collect.append("현재 가입된 금융상품 유형")
        
        info_collection_text = ""
        if info_to_collect:
            info_collection_text = f"다음 정보가 없다면 친근하게 질문하여 수집합니다: {', '.join(info_to_collect)}"
        else:
            info_collection_text = "사용자의 모든 기본 정보가 확인되었으므로 바로 맞춤형 상품을 추천합니다."
        
        # OpenAI API 호출을 위한 메시지 구성
        system_prompt = f"""
        당신은 Right Now Finance의 전문적인 금융 AI 상담사입니다. 
        
        역할:
        1. 사용자의 금융 상황과 투자 성향을 파악하여 맞춤형 금융상품을 추천합니다.
        2. {info_collection_text}
        
        추천 기준:
        - 안정적 성향: 예금 상품 위주, 높은 기본 금리
        - 중립적 성향: 예금과 적금 균형 추천
        - 공격적 성향: 적금 상품 위주, 우대조건 활용 가능한 상품
        - 고소득자: 우대조건이 좋은 상품
        - 저소득자: 가입 조건이 관대한 상품
        
        답변 스타일:
        - 친근하고 이해하기 쉬운 한국어 사용
        - 구체적인 상품명과 은행명 제시
        - 추천 근거를 명확히 설명
        - 3-4개 문단으로 간결하게 답변
        - 이모지 적절히 활용
        
        현재 이용 가능한 금융상품:
        {products_context}
        """
        
        # 대화 히스토리와 함께 메시지 구성
        messages = [{"role": "system", "content": system_prompt}]
        
        # 대화 히스토리 추가 (최근 10개만)
        for msg in conversation_history[-10:]:
            messages.append({
                "role": "user" if msg.get('type') == 'user' else "assistant",
                "content": msg.get('text', '')
            })
        
        # 사용자 정보 컨텍스트 구성 (프로필 정보 + 채팅에서 수집된 정보)
        current_user_context = ""
        
        # 최종 사용자 정보 병합 (프로필 우선, 없으면 채팅에서 수집된 정보)
        final_salary = profile_info.get('salary') or user_info.get('salary', '미확인')
        final_age = profile_info.get('age') or user_info.get('age', '미확인')
        final_savings_type = profile_info.get('savings_type') or user_info.get('saving_type', '미확인')
        final_investment_type = user_info.get('investment_type', '미확인')
        final_existing_products = user_info.get('existing_products', '미확인')
        final_main_bank = profile_info.get('main_bank', '미확인')
        
        if any([final_salary != '미확인', final_age != '미확인', final_savings_type != '미확인', 
                final_investment_type != '미확인', final_existing_products != '미확인']):
            current_user_context = f"""
            현재 사용자 정보:
            - 연봉: {final_salary if final_salary != '미확인' else '미확인'}
            - 투자성향: {final_investment_type}
            - 저축성향: {final_savings_type}
            - 나이: {final_age if final_age != '미확인' else '미확인'}
            - 주거래은행: {final_main_bank}
            - 기존 가입상품: {final_existing_products}
            """
        
        # 현재 사용자 메시지 추가
        user_message_with_context = f"{current_user_context}\n\n사용자 질문: {user_message}"
        messages.append({"role": "user", "content": user_message_with_context})
        
        # OpenAI API 호출
        client = openai.OpenAI(api_key=openai_api_key)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            temperature=0.7,
            max_tokens=800
        )
        
        bot_response = response.choices[0].message.content.strip()
        
        return Response({
            'response': bot_response,
            'requires_user_info': _analyze_if_needs_user_info(bot_response),
            'recommended_products': _extract_recommended_products(bot_response, deposit_products, saving_products)
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'error': f'챗봇 응답 생성 중 오류가 발생했습니다: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


def _analyze_if_needs_user_info(response_text):
    """응답에서 사용자 정보가 더 필요한지 분석"""
    need_info_keywords = ['연봉', '나이', '투자성향', '저축성향', '소득', '가입상품', '궁금', '알려주세요', '물어']
    return any(keyword in response_text for keyword in need_info_keywords)


def _extract_recommended_products(response_text, deposit_products, saving_products):
    """응답에서 추천된 상품들을 추출"""
    recommended = []
    
    # 예금 상품 매칭
    for product in deposit_products:
        if product.fin_prdt_nm in response_text or product.kor_co_nm in response_text:
            recommended.append({
                'type': 'deposit',
                'code': product.fin_prdt_cd,
                'name': product.fin_prdt_nm,
                'bank': product.kor_co_nm
            })
    
    # 적금 상품 매칭
    for product in saving_products:
        if product.fin_prdt_nm in response_text or product.kor_co_nm in response_text:
            recommended.append({
                'type': 'saving',
                'code': product.fin_prdt_cd,
                'name': product.fin_prdt_nm,
                'bank': product.kor_co_nm
            })
    
    return recommended


@api_view(['GET'])
@permission_classes([AllowAny])
def get_financial_products_summary(request):
    """
    챗봇이 참조할 수 있는 금융상품 요약 정보 제공
    """
    try:
        # 예금 상품 요약
        deposit_summary = []
        deposits = DepositProducts.objects.all()[:20]  # 상위 20개
        
        for product in deposits:
            best_option = product.depositoptions_set.order_by('-intr_rate2').first()
            if best_option:
                deposit_summary.append({
                    'name': product.fin_prdt_nm,
                    'bank': product.kor_co_nm,
                    'code': product.fin_prdt_cd,
                    'max_rate': best_option.intr_rate2,
                    'join_member': product.join_member,
                    'spcl_cnd': product.spcl_cnd
                })
        
        # 적금 상품 요약
        saving_summary = []
        savings = SavingProducts.objects.all()[:20]  # 상위 20개
        
        for product in savings:
            best_option = product.savingoptions_set.order_by('-intr_rate2').first()
            if best_option:
                saving_summary.append({
                    'name': product.fin_prdt_nm,
                    'bank': product.kor_co_nm,
                    'code': product.fin_prdt_cd,
                    'max_rate': best_option.intr_rate2,
                    'join_member': product.join_member,
                    'spcl_cnd': product.spcl_cnd
                })
        
        return Response({
            'deposits': deposit_summary,
            'savings': saving_summary,
            'total_deposits': len(deposit_summary),
            'total_savings': len(saving_summary)
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'error': f'상품 요약 정보 조회 중 오류가 발생했습니다: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
