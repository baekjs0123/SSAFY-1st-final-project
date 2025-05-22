from django.conf import settings
from rest_framework.decorators import api_view
from django.http import JsonResponse
import requests
from .models import DepositProducts, DepositOptions, SavingProducts, SavingOptions
from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import JSONParser, FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework import status
from .serializers import DepositProductsSerializer, DepositOptionsSerializer, SavingProductsSerializer, SavingOptionsSerializer

# A. 정기예금 상품 목록 및 옵션 목록 저장 (모든 페이지 저장)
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

# B. 전체 정기예금 상품 목록 출력, C. 정기예금 상품 추가하기
@api_view(["GET", "POST"])
@parser_classes([JSONParser, FormParser, MultiPartParser])
def deposit_products(request):
    # — GET: 전체 상품 목록 조회 —
    if request.method == "GET":
        products = DepositProducts.objects.all()
        serializer = DepositProductsSerializer(products, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # — POST: 새 상품 추가 —
    serializer = DepositProductsSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(
        {'message': '이미 있는 데이터이거나, 데이터가 잘못 입력되었습니다.'},
        status=status.HTTP_400_BAD_REQUEST,
    )

# 전체 적금 상품 목록 출력 및 적금 상품 추가하기
@api_view(["GET", "POST"])
@parser_classes([JSONParser, FormParser, MultiPartParser])
def saving_products(request):
    # — GET: 전체 상품 목록 조회 —
    if request.method == "GET":
        products = SavingProducts.objects.all()
        serializer = SavingProductsSerializer(products, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # — POST: 새 상품 추가 —
    serializer = SavingProductsSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(
        {'message': '이미 있는 데이터이거나, 데이터가 잘못 입력되었습니다.'},
        status=status.HTTP_400_BAD_REQUEST,
    )

# D. 특정 상품의 옵션 리스트 출력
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

# E. 금리가 가장 높은 상품의 정보 출력
@api_view(["GET"])
def top_rate_deposit_products(request):
    top_option = DepositOptions.objects.order_by('-intr_rate2').first()
    top_option_serializer = DepositOptionsSerializer(top_option)
    top_product = top_option.product
    top_rate_product_serializer = DepositProductsSerializer(top_product)
    response_data = {
        'deposit_product': top_rate_product_serializer.data,
        'options': top_option_serializer.data,
    }
    
    return Response(response_data, status=status.HTTP_200_OK)

# 금리가 가장 높은 적금 상품의 정보 출력
@api_view(["GET"])
def top_rate_saving_products(request):
    top_option = SavingOptions.objects.order_by('-intr_rate2').first()
    top_option_serializer = SavingOptionsSerializer(top_option)
    top_product = top_option.product
    top_rate_product_serializer = SavingProductsSerializer(top_product)
    response_data = {
        'saving_product': top_rate_product_serializer.data,
        'options': top_option_serializer.data,
    }
    
    return Response(response_data, status=status.HTTP_200_OK)
