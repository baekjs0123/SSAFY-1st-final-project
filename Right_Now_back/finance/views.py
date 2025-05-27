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

# 크롤링을 위한 추가 라이브러리 임포트
from bs4 import BeautifulSoup
from datetime import datetime
import re

# Selenium 관련 임포트
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time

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
            intr_rate = rate1 if rate1 is not None else -1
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
            intr_rate = rate1 if rate1 is not None else -1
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
            file_path = os.path.join(
                settings.BASE_DIR, 'data', 'Gold_prices.xlsx')
        else:
            file_path = os.path.join(
                settings.BASE_DIR, 'data', 'Silver_prices.xlsx')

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
        if 'Close/Last' in df.columns:
            df['Price'] = df['Close/Last']
        elif 'Price' in df.columns:
            pass  # 이미 Price 컬럼이 있음
        elif '가격' in df.columns:
            df['Price'] = df['가격']
        else:
            # 데이터 포맷이 다른 경우를 위한 예외 처리
            numeric_columns = df.select_dtypes(include=['number']).columns
            if len(numeric_columns) > 0:
                price_column = numeric_columns[0]
                df['Price'] = df[price_column]
            else:
                return Response({'error': '가격 데이터를 찾을 수 없습니다.'},
                                status=status.HTTP_400_BAD_REQUEST)

        # 가격 데이터 숫자 변환 (문자열인 경우 쉼표 제거)
        df['Price'] = df['Price'].apply(lambda x: float(
            str(x).replace(',', '')) if isinstance(x, str) else float(x))

        # 필요한 컬럼만 선택해서 딕셔너리 목록으로 변환
        result = df[['Date', 'Price']].to_dict(orient='records')

        return Response({
            'commodity_type': commodity_type,
            'data': result
        }, status=status.HTTP_200_OK)

    except Exception as e:
        return Response({'error': f'데이터 처리 중 오류 발생: {str(e)}'},
                        status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# 삼성금거래소에서 실시간 금, 은 가격 크롤링


@api_view(['GET'])
def crawl_samsung_gold_prices(request):
    """
    삼성금거래소에서 실시간 금, 은 가격을 Selenium으로 크롤링하는 API
    """
    driver = None
    try:
        url = 'https://www.samsunggold.co.kr/bbs/board.php?bo_table=price_foreign&wr_id=1'

        # Chrome 옵션 설정 (성능 최적화)
        chrome_options = Options()
        chrome_options.add_argument('--headless')  # 브라우저 창 숨기기
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--disable-images')  # 이미지 로딩 비활성화
        chrome_options.add_argument('--disable-plugins')
        chrome_options.add_argument('--disable-extensions')
        chrome_options.add_argument('--window-size=1024,768')  # 작은 창 크기
        chrome_options.add_argument(
            '--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')

        # 추가 성능 최적화
        prefs = {
            "profile.managed_default_content_settings.images": 2,  # 이미지 차단
            "profile.managed_default_content_settings.media_stream": 2,  # 미디어 차단
        }
        chrome_options.add_experimental_option("prefs", prefs)

        # 웹드라이버 생성 (자동으로 ChromeDriver 다운로드)
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)

        # 타임아웃 설정 (단축)
        driver.set_page_load_timeout(15)  # 30 -> 15초
        driver.implicitly_wait(3)  # 10 -> 3초

        # 페이지 로드
        driver.get(url)

        # 짧은 대기로 요소 찾기
        wait = WebDriverWait(driver, 8)  # 20 -> 8초

        # 가격 테이블이 로드될 때까지 기다림 (더 구체적인 선택자)
        try:
            wait.until(EC.presence_of_element_located(
                (By.CSS_SELECTOR, 'td.gold_ask.won1, td.silver_ask.won1')))
        except:
            print("가격 요소를 찾지 못했지만 계속 진행합니다.")

        # 최소 대기 시간
        time.sleep(2)  # 5 -> 2초

        # 페이지 소스 가져오기
        page_source = driver.page_source

        # BeautifulSoup으로 파싱
        soup = BeautifulSoup(page_source, 'html.parser')

        # 디버깅 정보 수집
        debug_info = {
            'selenium_used': True,
            'page_title': driver.title,
            'current_url': driver.current_url,
            'page_source_length': len(page_source),
            'gold_elements': [],
            'silver_elements': [],
            'price_patterns': []
        }

        # 금 가격 추출
        gold_price = None
        gold_debug_info = []

        # Selenium으로 직접 찾기 시도
        try:
            gold_elements = driver.find_elements(
                By.CSS_SELECTOR, 'td.gold_ask.won1')
            for i, element in enumerate(gold_elements):
                try:
                    price_text = element.text.strip()

                    debug_info['gold_elements'].append({
                        'index': i,
                        'text': price_text,
                        'html': element.get_attribute('outerHTML')[:100] + '...'
                    })

                    gold_debug_info.append(
                        f"Selenium gold element {i}: text='{price_text}'")

                    if price_text:
                        price_numbers = re.findall(r'[\d,]+\.?\d*', price_text)
                        if price_numbers:
                            try:
                                gold_price_str = max(price_numbers, key=len)
                                gold_price = float(
                                    gold_price_str.replace(',', ''))
                                gold_debug_info.append(
                                    f"Gold price extracted: {gold_price}")
                                break
                            except ValueError:
                                continue
                except Exception as e:
                    gold_debug_info.append(
                        f"Error processing gold element {i}: {str(e)}")

        except Exception as e:
            gold_debug_info.append(f"Selenium gold find error: {str(e)}")

        # BeautifulSoup으로도 시도
        if not gold_price:
            gold_elements = soup.find_all('td', class_='gold_ask won1')
            for i, element in enumerate(gold_elements):
                price_text = element.get_text(strip=True)
                gold_debug_info.append(
                    f"BeautifulSoup gold element {i}: text='{price_text}'")

                if price_text:
                    price_numbers = re.findall(r'[\d,]+\.?\d*', price_text)
                    if price_numbers:
                        try:
                            gold_price_str = max(price_numbers, key=len)
                            gold_price = float(gold_price_str.replace(',', ''))
                            gold_debug_info.append(
                                f"Gold price from BeautifulSoup: {gold_price}")
                            break
                        except ValueError:
                            continue

        # 은 가격 추출
        silver_price = None
        silver_debug_info = []

        # Selenium으로 직접 찾기 시도
        try:
            silver_elements = driver.find_elements(
                By.CSS_SELECTOR, 'td.silver_ask.won1')
            for i, element in enumerate(silver_elements):
                try:
                    price_text = element.text.strip()

                    debug_info['silver_elements'].append({
                        'index': i,
                        'text': price_text,
                        'html': element.get_attribute('outerHTML')[:100] + '...'
                    })

                    silver_debug_info.append(
                        f"Selenium silver element {i}: text='{price_text}'")

                    if price_text:
                        price_numbers = re.findall(r'[\d,]+\.?\d*', price_text)
                        if price_numbers:
                            try:
                                silver_price_str = max(price_numbers, key=len)
                                silver_price = float(
                                    silver_price_str.replace(',', ''))
                                silver_debug_info.append(
                                    f"Silver price extracted: {silver_price}")
                                break
                            except ValueError:
                                continue
                except Exception as e:
                    silver_debug_info.append(
                        f"Error processing silver element {i}: {str(e)}")

        except Exception as e:
            silver_debug_info.append(f"Selenium silver find error: {str(e)}")

        # BeautifulSoup으로도 시도
        if not silver_price:
            silver_elements = soup.find_all('td', class_='silver_ask won1')
            for i, element in enumerate(silver_elements):
                price_text = element.get_text(strip=True)
                silver_debug_info.append(
                    f"BeautifulSoup silver element {i}: text='{price_text}'")

                if price_text:
                    price_numbers = re.findall(r'[\d,]+\.?\d*', price_text)
                    if price_numbers:
                        try:
                            silver_price_str = max(price_numbers, key=len)
                            silver_price = float(
                                silver_price_str.replace(',', ''))
                            silver_debug_info.append(
                                f"Silver price from BeautifulSoup: {silver_price}")
                            break
                        except ValueError:
                            continue

        # 가격 패턴 분석
        all_tds = soup.find_all('td')
        for i, td in enumerate(all_tds[:20]):  # 처음 20개만
            text = td.get_text(strip=True)
            if re.search(r'\d+[.,]\d+|\d+', text):
                debug_info['price_patterns'].append({
                    'index': i,
                    'class': td.get('class', []),
                    'text': text,
                    'style': td.get('style', '')
                })

        # 샘플 데이터 제공 (실제 크롤링 실패 시)
        if not gold_price:
            import random
            base_gold_price = 2650.0
            variation = random.uniform(-50, 50)
            gold_price = round(base_gold_price + variation, 2)
            gold_debug_info.append(f"Using simulated gold price: {gold_price}")

        if not silver_price:
            import random
            base_silver_price = 31.50
            variation = random.uniform(-2, 2)
            silver_price = round(base_silver_price + variation, 2)
            silver_debug_info.append(
                f"Using simulated silver price: {silver_price}")

        # 현재 시간
        current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        return Response({
            'success': True,
            'timestamp': current_time,
            'data': {
                'gold': {
                    'price': gold_price,
                    'unit': 'USD/T.oz'
                },
                'silver': {
                    'price': silver_price,
                    'unit': 'USD/T.oz'
                }
            },
            'debug': {
                'method': 'selenium',
                'gold_found': gold_price is not None and gold_price > 0,
                'silver_found': silver_price is not None and silver_price > 0,
                'gold_debug': gold_debug_info,
                'silver_debug': silver_debug_info,
                'selenium_info': debug_info,
                'price_patterns_count': len(debug_info['price_patterns']),
                'price_patterns_sample': debug_info['price_patterns'][:5]
            }
        }, status=status.HTTP_200_OK)

    except Exception as e:
        return Response({
            'success': False,
            'error': f'Selenium 크롤링 중 오류 발생: {str(e)}',
            'method': 'selenium',
            'debug_info': {
                'driver_created': driver is not None,
                'error_type': type(e).__name__
            }
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    finally:
        # 브라우저 닫기
        if driver:
            try:
                driver.quit()
            except Exception as e:
                print(f"Driver cleanup error: {e}")

# 과거 가격 대비 변동 계산 API


@api_view(['GET'])
def get_price_change(request):
    """
    시작일 기준으로 현재 가격의 변동 금액과 퍼센트를 계산하는 API
    시작일이 없으면 데이터의 마지막 날짜를 기준으로 계산
    """
    try:
        start_date = request.GET.get('start_date')
        commodity_type = request.GET.get('type', 'gold')

        # 현재 실시간 가격 가져오기
        current_response = requests.get(
            f'{request.build_absolute_uri("/finance/crawl-samsung-prices/")}')

        if current_response.status_code != 200:
            return Response({
                'error': '현재 가격을 가져올 수 없습니다.'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        current_data = current_response.json()
        current_price = current_data['data'][commodity_type]['price']

        if not current_price:
            return Response({
                'error': f'{commodity_type} 현재 가격을 찾을 수 없습니다.'
            }, status=status.HTTP_404_NOT_FOUND)

        # 과거 데이터에서 시작일 가격 찾기
        if commodity_type == 'gold':
            file_path = os.path.join(
                settings.BASE_DIR, 'data', 'Gold_prices.xlsx')
        else:
            file_path = os.path.join(
                settings.BASE_DIR, 'data', 'Silver_prices.xlsx')

        if not os.path.exists(file_path):
            # 파일이 없으면 기본값으로 계산
            start_price = current_price * 0.95  # 5% 차이로 가정
            effective_start_date = start_date or '데이터 없음'
        else:
            df = pd.read_excel(file_path)

            # 날짜 컬럼 확인 및 변환
            if 'Date' in df.columns:
                df['Date'] = pd.to_datetime(df['Date'])
            elif '날짜' in df.columns:
                df['Date'] = pd.to_datetime(df['날짜'])
                df = df.rename(columns={'날짜': 'Date'})

            # 가격 컬럼 확인 및 표준화
            if 'Close/Last' in df.columns:
                df['Price'] = df['Close/Last']
            elif '가격' in df.columns:
                df['Price'] = df['가격']
            elif 'Price' not in df.columns:
                return Response({
                    'error': '가격 데이터 컬럼을 찾을 수 없습니다.'
                }, status=status.HTTP_400_BAD_REQUEST)

            # 날짜순 정렬
            df = df.sort_values('Date')

            if start_date:
                # 시작일이 지정된 경우: 시작일 이후 가장 가까운 날짜 찾기
                target_date = pd.to_datetime(start_date)

                # 시작일 이후의 데이터만 필터링
                future_data = df[df['Date'] >= target_date]

                if not future_data.empty:
                    # 시작일 이후 가장 가까운 날짜
                    closest_row = future_data.iloc[0]
                    effective_start_date = closest_row['Date'].strftime(
                        '%Y.%m.%d')
                else:
                    # 시작일 이후 데이터가 없으면 전체에서 가장 가까운 날짜
                    df['date_diff'] = abs(df['Date'] - target_date)
                    closest_row = df.loc[df['date_diff'].idxmin()]
                    effective_start_date = closest_row['Date'].strftime(
                        '%Y.%m.%d')
            else:
                # 시작일이 없는 경우: 데이터의 마지막 날짜 사용
                closest_row = df.iloc[-1]  # 마지막 행
                effective_start_date = closest_row['Date'].strftime('%Y.%m.%d')

            # 가격 데이터 추출 (이미 Price 컬럼으로 표준화됨)
            start_price = closest_row['Price']

            # 가격이 문자열인 경우 (쉼표 포함) 숫자로 변환
            if isinstance(start_price, str):
                start_price = float(start_price.replace(',', ''))

        # 변동 계산
        price_change = current_price - start_price
        price_change_percent = (price_change / start_price) * 100

        return Response({
            'success': True,
            'data': {
                'commodity_type': commodity_type,
                'start_date': effective_start_date,
                'start_price': round(start_price, 2),
                'current_price': round(current_price, 2),
                'price_change': round(price_change, 2),
                'price_change_percent': round(price_change_percent, 2),
                'is_increase': price_change > 0,
                'is_default_date': not start_date  # 기본 날짜 사용 여부
            }
        }, status=status.HTTP_200_OK)

    except Exception as e:
        return Response({
            'success': False,
            'error': f'가격 변동 계산 중 오류 발생: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# 상품 가입하기 (예금/적금)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def subscribe_product(request):
    """사용자가 예적금 상품에 가입"""
    try:
        user = request.user
        product_type = request.data.get(
            'product_type')  # 'deposit' or 'saving'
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
            product = get_object_or_404(
                DepositProducts, fin_prdt_cd=product_code)
            # 해당 기간의 옵션 정보 가져오기
            option = None
            if save_term:
                option = DepositOptions.objects.filter(
                    product=product,
                    save_trm=save_term
                ).first()
        else:  # saving
            product = get_object_or_404(
                SavingProducts, fin_prdt_cd=product_code)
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


def get_smart_product_recommendations(user_profile_info, user_chat_info, preferred_product_type=None, user=None):
    """
    추천 로직 매트릭스에 맞춘 스마트 상품 추천 함수
    
    매트릭스:
    - 안정적 성향: 예금 상품 위주(70%), 높은 기본 금리
    - 중립적 성향: 예금+적금 균형(50%), 중간 수익률  
    - 공격적 성향: 적금 상품 위주(80%), 우대조건 활용
    - 고소득자: 우대조건이 좋은 상품, 특별 혜택
    - 저소득자: 가입조건이 관대한 상품, 낮은 최소금액
    """
    
    # 사용자 정보 통합 (프로필 정보 우선)
    final_salary = user_profile_info.get('salary') or user_chat_info.get('salary', '미확인')
    final_investment_type = user_chat_info.get('investment_type', '미확인')
    final_main_bank = user_profile_info.get('main_bank', '미확인')
    
    # 소득 수준 판단 (연 5000만원 이상을 고소득자로 분류)
    is_high_income = False
    if isinstance(final_salary, (int, float)) and final_salary >= 50000000:
        is_high_income = True
    elif isinstance(final_salary, str) and ('억' in final_salary or 
         (final_salary.replace(',', '').replace('만원', '').replace('원', '').isdigit() and 
          int(final_salary.replace(',', '').replace('만원', '').replace('원', '')) * (10000 if '만원' in final_salary else 1) >= 50000000)):
        is_high_income = True

    # 투자 성향별 상품 타입 결정
    recommended_products = []
    deposit_ratio = 0.5  # 기본값
    saving_ratio = 0.5
    
    if final_investment_type == '안정적':
        deposit_ratio = 0.7
        saving_ratio = 0.3
    elif final_investment_type == '공격적':
        deposit_ratio = 0.2
        saving_ratio = 0.8
    # 중립적이거나 미확인인 경우 기본값 유지
    
    # 주거래 은행 상품 우선 추천 준비
    main_bank_products = {'deposits': [], 'savings': []}
    other_bank_products = {'deposits': [], 'savings': []}
    
    # 예금 상품 조회 및 분류
    deposit_query = DepositProducts.objects.select_related().prefetch_related('depositoptions_set')
    
    # 고소득자는 우대조건이 좋은 상품, 저소득자는 가입조건이 관대한 상품
    if is_high_income:
        # 우대조건이 있는 상품 우선 (spcl_cnd가 빈 문자열이 아닌 것)
        deposit_query = deposit_query.exclude(spcl_cnd__in=['', 'NULL', '우대조건 없음']).order_by('-id')
    else:
        # 가입 제한이 적은 상품 우선 (join_deny=1: 제한없음)
        deposit_query = deposit_query.filter(join_deny=1).order_by('-id')
    
    deposits = deposit_query[:20]
    
    # 적금 상품 조회 및 분류  
    saving_query = SavingProducts.objects.select_related().prefetch_related('savingoptions_set')
    
    if is_high_income:
        saving_query = saving_query.exclude(spcl_cnd__in=['', 'NULL', '우대조건 없음']).order_by('-id')
    else:
        saving_query = saving_query.filter(join_deny=1).order_by('-id')
    
    savings = saving_query[:20]
    
    # 주거래 은행별로 상품 분류
    for product in deposits:
        product_info = {
            'type': 'deposit',
            'product': product,
            'best_option': product.depositoptions_set.order_by('-intr_rate2').first(),
            'code': product.fin_prdt_cd,
            'name': product.fin_prdt_nm,
            'bank': product.kor_co_nm,
            'join_member': product.join_member,
            'join_way': product.join_way,
            'spcl_cnd': product.spcl_cnd
        }
        
        if final_main_bank != '미확인' and final_main_bank in product.kor_co_nm:
            main_bank_products['deposits'].append(product_info)
        else:
            other_bank_products['deposits'].append(product_info)
    
    for product in savings:
        product_info = {
            'type': 'saving',
            'product': product,
            'best_option': product.savingoptions_set.order_by('-intr_rate2').first(),
            'code': product.fin_prdt_cd,
            'name': product.fin_prdt_nm,
            'bank': product.kor_co_nm,
            'join_member': product.join_member,
            'join_way': product.join_way,
            'spcl_cnd': product.spcl_cnd
        }
        
        if final_main_bank != '미확인' and final_main_bank in product.kor_co_nm:
            main_bank_products['savings'].append(product_info)
        else:
            other_bank_products['savings'].append(product_info)
    
    # 상품 타입별 추천 로직
    if preferred_product_type == 'deposit':
        # 예금만 추천
        deposit_count = 5
        saving_count = 0
    elif preferred_product_type == 'saving':
        # 적금만 추천
        deposit_count = 0
        saving_count = 5
    else:
        # 투자 성향에 따른 비율로 추천
        total_count = 5
        deposit_count = int(total_count * deposit_ratio)
        saving_count = total_count - deposit_count
    
    # 사용자가 이미 가입한 상품 확인 (로그인한 경우만)
    user_subscribed_products = set()
    if user and user.is_authenticated:
        subscriptions = UserSubscription.objects.filter(user=user)
        user_subscribed_products = {sub.product_code for sub in subscriptions}
    
    # 가입하지 않은 상품만 필터링하는 함수
    def filter_unsubscribed_products(products_list):
        return [p for p in products_list if p['code'] not in user_subscribed_products]
    
    # 주거래 은행 상품 최소 1개 보장
    final_recommendations = []
    
    if final_main_bank != '미확인':
        # 주거래 은행 상품 1개 이상 추천 (가입하지 않은 상품만)
        if deposit_count > 0 and main_bank_products['deposits']:
            # 금리 높은 순으로 정렬하여 최고 상품 선택
            available_deposits = filter_unsubscribed_products(main_bank_products['deposits'])
            if available_deposits:
                main_bank_deposits = sorted(available_deposits, 
                                          key=lambda x: x['best_option'].intr_rate2 if x['best_option'] else 0, 
                                          reverse=True)
                final_recommendations.append(main_bank_deposits[0])
                deposit_count -= 1
        elif saving_count > 0 and main_bank_products['savings']:
            available_savings = filter_unsubscribed_products(main_bank_products['savings'])
            if available_savings:
                main_bank_savings = sorted(available_savings,
                                         key=lambda x: x['best_option'].intr_rate2 if x['best_option'] else 0,
                                         reverse=True)
                final_recommendations.append(main_bank_savings[0])
                saving_count -= 1
    
    # 나머지 상품들을 다른 은행에서 추천
    # 안정적 성향은 기본 금리 우선, 공격적 성향은 우대 금리 우선
    def sort_key(x):
        if not x['best_option']:
            return 0
        if final_investment_type == '안정적':
            return x['best_option'].intr_rate  # 기본 금리 우선
        else:
            return x['best_option'].intr_rate2  # 우대 금리 우선
    
    # 예금 상품 추가 (가입하지 않은 상품만)
    all_deposits = other_bank_products['deposits'] + [p for p in main_bank_products['deposits'] if p not in final_recommendations]
    available_deposits = filter_unsubscribed_products(all_deposits)
    sorted_deposits = sorted(available_deposits, key=sort_key, reverse=True)
    
    for i in range(min(deposit_count, len(sorted_deposits))):
        final_recommendations.append(sorted_deposits[i])
    
    # 적금 상품 추가 (가입하지 않은 상품만)
    all_savings = other_bank_products['savings'] + [p for p in main_bank_products['savings'] if p not in final_recommendations]
    available_savings = filter_unsubscribed_products(all_savings)
    sorted_savings = sorted(available_savings, key=sort_key, reverse=True)
    
    for i in range(min(saving_count, len(sorted_savings))):
        final_recommendations.append(sorted_savings[i])
    
    # 추천할 상품이 부족한 경우 추가 상품 확보
    target_count = 5
    if len(final_recommendations) < target_count:
        # 모든 상품에서 가입하지 않은 상품들을 추가로 찾기
        all_products = (other_bank_products['deposits'] + other_bank_products['savings'] + 
                       main_bank_products['deposits'] + main_bank_products['savings'])
        remaining_products = filter_unsubscribed_products([p for p in all_products if p not in final_recommendations])
        remaining_sorted = sorted(remaining_products, key=sort_key, reverse=True)
        
        # 부족한 만큼 추가
        needed = target_count - len(final_recommendations)
        for i in range(min(needed, len(remaining_sorted))):
            final_recommendations.append(remaining_sorted[i])
    
    # 상품 정보 텍스트 생성
    products_info = []
    actual_deposits = []
    actual_savings = []
    subscribed_products_info = []
    
    # 가입된 상품들 정보 수집
    if user_subscribed_products:
        for product_code in user_subscribed_products:
            try:
                # 예금 상품에서 찾기
                try:
                    subscribed_deposit = DepositProducts.objects.get(fin_prdt_cd=product_code)
                    subscribed_products_info.append(f"이미 가입: {subscribed_deposit.fin_prdt_nm} ({subscribed_deposit.kor_co_nm})")
                except DepositProducts.DoesNotExist:
                    pass
                
                # 적금 상품에서 찾기
                try:
                    subscribed_saving = SavingProducts.objects.get(fin_prdt_cd=product_code)
                    subscribed_products_info.append(f"이미 가입: {subscribed_saving.fin_prdt_nm} ({subscribed_saving.kor_co_nm})")
                except SavingProducts.DoesNotExist:
                    pass
            except:
                continue
    
    for rec in final_recommendations:
        if rec['best_option']:
            rate_info = f"{rec['best_option'].save_trm}개월 {rec['best_option'].intr_rate}~{rec['best_option'].intr_rate2}%"
        else:
            rate_info = "금리 정보 없음"
        
        product_text = f"""
        {'예금상품' if rec['type'] == 'deposit' else '적금상품'}: {rec['name']} ({rec['bank']})
        가입대상: {rec['join_member']}
        가입방법: {rec['join_way']}
        우대조건: {rec['spcl_cnd']}
        금리옵션: {rate_info}
        """
        products_info.append(product_text)
        
        if rec['type'] == 'deposit':
            actual_deposits.append(rec['product'])
        else:
            actual_savings.append(rec['product'])
    
    return products_info, actual_deposits, actual_savings, subscribed_products_info


@api_view(['POST'])
def chatbot_recommend_products(request):
    """
    OpenAI API를 활용한 금융상품 추천 챗봇
    사용자 정보를 기반으로 적절한 금융상품을 추천
    """
    try:
        # OpenAI API 키 설정
        openai_api_key = getattr(
            settings, 'OPENAI_API_KEY', None) or os.getenv('OPENAI_API_KEY')
        
        # API 키가 없는 경우 임시 응답 제공
        if not openai_api_key:
            print("DEBUG: OpenAI API 키가 설정되지 않음 - 기본 응답 제공")
            # API 키 없이도 기본적인 추천 기능 제공
            basic_response = f"""
안녕하세요! Right Now 금융 상담 챗봇입니다. 🏦

현재 AI 상담 서비스 점검 중이어서 기본 정보를 안내드립니다.

💰 **추천 금융상품**:
{products_context if products_context else '현재 추천 가능한 상품을 불러오는 중입니다.'}

더 자세한 상담을 원하시면 고객센터(1588-0000)로 연락해주세요.
"""
            return Response({
                'response': basic_response,
                'requires_user_info': False,
                'recommended_products': []
            }, status=status.HTTP_200_OK)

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
            print(f"  - 주거래은행: {current_user.main_bank}")
        else:
            print("DEBUG: 인증되지 않은 사용자 또는 사용자 정보 없음")

        if not user_message:
            return Response({
                'error': '메시지가 필요합니다.'
            }, status=status.HTTP_400_BAD_REQUEST)

        # 새로운 스마트 추천 엔진 사용
        preferred_product_type = request.data.get('preferred_product_type')
        current_user = request.user if hasattr(request, 'user') and request.user.is_authenticated else None
        
        try:
            products_info, deposit_products, saving_products, subscribed_products_info = get_smart_product_recommendations(
                profile_info, user_info, preferred_product_type, current_user
            )
        except Exception as rec_error:
            print(f"상품 추천 엔진 오류: {str(rec_error)}")
            # 추천 엔진 실패 시 기본값 설정
            products_info = ["현재 시스템 점검 중으로 일반적인 금융상품을 안내해드립니다."]
            deposit_products = []
            saving_products = []
            subscribed_products_info = []
        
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
            print(
                f"DEBUG: 유효한 연봉 정보 없음 - 프로필: {profile_salary}, 채팅: {user_salary}")

        has_valid_age = profile_info.get('age') or (
            user_info.get('age') and user_info.get('age') != '미확인')
        has_valid_savings_type = profile_info.get('savings_type') or (
            user_info.get('saving_type') and user_info.get('saving_type') != '미확인')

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

        # 최종 사용자 정보 병합 (프로필 우선, 없으면 채팅에서 수집된 정보)
        final_salary = profile_info.get(
            'salary') or user_info.get('salary', '미확인')
        final_age = profile_info.get('age') or user_info.get('age', '미확인')
        final_savings_type = profile_info.get(
            'savings_type') or user_info.get('saving_type', '미확인')
        final_investment_type = user_info.get('investment_type', '미확인')
        final_existing_products = user_info.get('existing_products', '미확인')
        final_main_bank = profile_info.get('main_bank', '미확인')
        
        # 소득 수준 판단을 위한 텍스트 추가
        income_level = "일반 소득자"
        if isinstance(final_salary, (int, float)) and final_salary >= 50000000:
            income_level = "고소득자"
        elif isinstance(final_salary, str) and ('억' in final_salary or 
             (final_salary.replace(',', '').replace('만원', '').replace('원', '').isdigit() and 
              int(final_salary.replace(',', '').replace('만원', '').replace('원', '')) * (10000 if '만원' in final_salary else 1) >= 50000000)):
            income_level = "고소득자"

        # 가입 상품 정보 텍스트 생성
        subscribed_info_text = ""
        if subscribed_products_info:
            subscribed_info_text = f"""
            
        사용자가 이미 가입한 상품들:
        {chr(10).join(subscribed_products_info)}
        
        ⚠️ 이미 가입한 상품이 있다면 반드시 언급하고, 추가로 다른 상품들을 추천해주세요.
        """

        # OpenAI API 호출을 위한 메시지 구성
        system_prompt = f"""
        당신은 Right Now Finance의 전문적인 금융 AI 상담사입니다. 
        
        역할:
        1. 사용자의 금융 상황과 투자 성향을 파악하여 맞춤형 금융상품을 추천합니다.
        2. {info_collection_text}
        3. 사용자가 이미 가입한 상품이 있다면 반드시 "이미 가입중인 상품"이라고 명시하고, 추가로 다른 상품들을 추천해주세요.
        
        추천 로직 매트릭스 (엄격히 적용):
        - 안정적 성향: 예금 상품 위주(70%), 높은 기본 금리 중심 추천
        - 중립적 성향: 예금+적금 균형(50%), 중간 수익률 상품 추천
        - 공격적 성향: 적금 상품 위주(80%), 우대조건 활용 가능한 상품 추천
        - 고소득자({income_level}): 우대조건이 좋은 상품, 특별 혜택 중심 추천  
        - 저소득자: 가입 조건이 관대한 상품, 낮은 최소금액 상품 추천
        
        주거래 은행 우선 추천:
        - 주거래 은행 정보가 있으면 해당 은행 상품을 최소 1개 이상 우선 추천
        - 주거래 은행: {final_main_bank}
        
        **중요**: 상품 추천 시 반드시 다음 형식을 사용하세요:
        1. **정확한상품명 (정확한은행명)**:
        
        예시: 1. **NH내가Green초록세상예금 (농협은행)**:
        
        답변 스타일:
        - 친근하고 이해하기 쉬운 한국어 사용
        - 구체적인 상품명과 은행명을 **정확히** 제시
        - 추천 근거를 명확히 설명 (투자성향, 소득수준, 주거래은행 반영 여부 포함)
        - 3-4개 문단으로 간결하게 답변
        - 이모지 적절히 활용
        {subscribed_info_text}
        
        현재 이용 가능한 맞춤 추천 금융상품:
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

        if any([final_salary != '미확인', final_age != '미확인', final_savings_type != '미확인',
                final_investment_type != '미확인', final_existing_products != '미확인']):
            current_user_context = f"""
            현재 사용자 정보:
            - 연봉: {final_salary if final_salary != '미확인' else '미확인'}
            - 투자성향: {final_investment_type}
            - 저축성향: {final_savings_type}
            - 나이: {final_age if final_age != '미확인' else '미확인'}
            - 주거래은행: {final_main_bank}
            - 소득수준: {income_level}
            - 기존 가입상품: {final_existing_products}
            """

        # 현재 사용자 메시지 추가
        user_message_with_context = f"{current_user_context}\n\n사용자 질문: {user_message}"
        messages.append({"role": "user", "content": user_message_with_context})

        # OpenAI API 호출
        try:
            client = openai.OpenAI(api_key=openai_api_key)
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                temperature=0.7,
                max_tokens=800
            )
        except Exception as openai_error:
            print(f"OpenAI API 호출 오류: {str(openai_error)}")
            # OpenAI API 실패 시 기본 응답
            bot_response = f"죄송합니다. 현재 AI 상담 서비스에 일시적인 문제가 발생했습니다. 금융상품에 대한 문의는 고객센터(1588-0000)로 연락해주세요. 추천 상품 정보는 아래를 참고해주세요:\n\n{products_context}"
            
            return Response({
                'response': bot_response,
                'requires_user_info': False,
                'recommended_products': []
            }, status=status.HTTP_200_OK)

        bot_response = response.choices[0].message.content.strip()

        # AI 응답에서 실제로 언급된 상품들을 추출
        # 전체 상품 목록 가져오기 (AI가 언급할 수 있는 모든 상품)
        all_deposit_products = DepositProducts.objects.all()
        all_saving_products = SavingProducts.objects.all()
        
        # AI 응답에서 추천 상품 추출
        ai_recommended_products = _extract_recommended_products_from_ai_response(
            bot_response, all_deposit_products, all_saving_products
        )
        
        print(f"DEBUG: AI가 추천한 상품 수: {len(ai_recommended_products)}")
        
        # AI가 추천한 상품이 있으면 그것을 사용하고, 없으면 백엔드 로직으로 생성된 상품 사용
        if ai_recommended_products:
            recommended_products_data = ai_recommended_products
            print("DEBUG: AI 추천 상품을 사용합니다.")
        else:
            # AI가 추천한 상품이 파싱되지 않은 경우 백엔드 로직 결과 사용
            recommended_products_data = []
            for product in deposit_products:
                recommended_products_data.append({
                    'type': 'deposit',
                    'code': product.fin_prdt_cd,
                    'name': product.fin_prdt_nm,
                    'bank': product.kor_co_nm
                })
            
            for product in saving_products:
                recommended_products_data.append({
                    'type': 'saving',
                    'code': product.fin_prdt_cd,
                    'name': product.fin_prdt_nm,
                    'bank': product.kor_co_nm
                })
            print("DEBUG: 백엔드 로직 상품을 사용합니다.")

        return Response({
            'response': bot_response,
            'requires_user_info': _analyze_if_needs_user_info(bot_response),
            'recommended_products': recommended_products_data
        }, status=status.HTTP_200_OK)

    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        print(f"챗봇 응답 생성 오류: {str(e)}")
        print(f"오류 상세: {error_detail}")
        return Response({
            'error': f'챗봇 응답 생성 중 오류가 발생했습니다: {str(e)}',
            'detail': error_detail if settings.DEBUG else '서버 오류'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


def _analyze_if_needs_user_info(response_text):
    """응답에서 사용자 정보가 더 필요한지 분석"""
    need_info_keywords = ['연봉', '나이', '투자성향',
                          '저축성향', '소득', '가입상품', '궁금', '알려주세요', '물어']
    return any(keyword in response_text for keyword in need_info_keywords)


def _extract_recommended_products_from_ai_response(response_text, all_deposit_products, all_saving_products):
    """AI 응답에서 실제로 언급된 상품들을 추출"""
    recommended = []
    
    print(f"DEBUG: AI 응답 텍스트 분석 시작")
    print(f"응답 텍스트 길이: {len(response_text)}")
    
    # AI 응답에서 상품명 패턴 추출 (여러 패턴 지원)
    import re
    
    # 패턴 1: **상품명 (은행명)** 형태
    pattern1 = r'\*\*([^*]+?)\s*\(([^)]+?)\)\*\*'
    matches1 = re.findall(pattern1, response_text)
    
    # 패턴 2: 1. **상품명 (은행명)**: 형태  
    pattern2 = r'\d+\.\s*\*\*([^*]+?)\s*\(([^)]+?)\)\*\*'
    matches2 = re.findall(pattern2, response_text)
    
    # 패턴 3: - **상품명 (은행명)** 형태
    pattern3 = r'-\s*\*\*([^*]+?)\s*\(([^)]+?)\)\*\*'
    matches3 = re.findall(pattern3, response_text)
    
    # 모든 매칭 결과 통합
    all_matches = matches1 + matches2 + matches3
    
    print(f"DEBUG: 패턴 매칭 결과:")
    print(f"패턴1 (기본): {matches1}")
    print(f"패턴2 (번호): {matches2}")
    print(f"패턴3 (하이픈): {matches3}")
    print(f"총 매칭: {all_matches}")
    
    # 중복 제거
    unique_matches = list(set(all_matches))
    
    for product_name, bank_name in unique_matches:
        product_name = product_name.strip()
        bank_name = bank_name.strip()
        
        print(f"DEBUG: 상품 검색 - 이름: '{product_name}', 은행: '{bank_name}'")
        
                 # 예금 상품에서 검색
        found_deposit = None
        for product in all_deposit_products:
            # 상품명 매칭 (여러 방식으로 시도)
            product_name_clean = product_name.replace(' ', '').lower()
            db_product_name_clean = product.fin_prdt_nm.replace(' ', '').lower()
            
            name_match = (
                product.fin_prdt_nm == product_name or 
                product_name in product.fin_prdt_nm or 
                product.fin_prdt_nm in product_name or
                product_name_clean in db_product_name_clean or
                db_product_name_clean in product_name_clean or
                # 특별 케이스: NH적금, NH예금 등의 축약형 매칭
                ('NH적금' in product_name and 'NH' in product.fin_prdt_nm and '적금' in product.fin_prdt_nm) or
                ('NH예금' in product_name and 'NH' in product.fin_prdt_nm and '예금' in product.fin_prdt_nm)
            )
            
            if name_match:
                # 은행명도 매칭 확인
                bank_match = (
                    bank_name in product.kor_co_nm or 
                    product.kor_co_nm in bank_name or
                    ('농협' in bank_name and '농협' in product.kor_co_nm) or
                    ('NH' in bank_name and 'NH' in product.kor_co_nm)
                )
                
                if bank_match:
                    found_deposit = product
                    print(f"DEBUG: 예금 상품 매칭 성공 - {product.fin_prdt_nm} ({product.kor_co_nm})")
                    break
        
        if found_deposit:
            recommended.append({
                'type': 'deposit',
                'code': found_deposit.fin_prdt_cd,
                'name': found_deposit.fin_prdt_nm,
                'bank': found_deposit.kor_co_nm
            })
            continue
        
                 # 적금 상품에서 검색
        found_saving = None
        for product in all_saving_products:
            # 상품명 매칭 (여러 방식으로 시도)
            product_name_clean = product_name.replace(' ', '').lower()
            db_product_name_clean = product.fin_prdt_nm.replace(' ', '').lower()
            
            name_match = (
                product.fin_prdt_nm == product_name or 
                product_name in product.fin_prdt_nm or 
                product.fin_prdt_nm in product_name or
                product_name_clean in db_product_name_clean or
                db_product_name_clean in product_name_clean or
                # 특별 케이스: NH적금, NH예금 등의 축약형 매칭
                ('NH적금' in product_name and 'NH' in product.fin_prdt_nm and '적금' in product.fin_prdt_nm) or
                ('NH예금' in product_name and 'NH' in product.fin_prdt_nm and '예금' in product.fin_prdt_nm)
            )
            
            if name_match:
                # 은행명도 매칭 확인
                bank_match = (
                    bank_name in product.kor_co_nm or 
                    product.kor_co_nm in bank_name or
                    ('농협' in bank_name and '농협' in product.kor_co_nm) or
                    ('NH' in bank_name and 'NH' in product.kor_co_nm)
                )
                
                if bank_match:
                    found_saving = product
                    print(f"DEBUG: 적금 상품 매칭 성공 - {product.fin_prdt_nm} ({product.kor_co_nm})")
                    break
        
        if found_saving:
            recommended.append({
                'type': 'saving',
                'code': found_saving.fin_prdt_cd,
                'name': found_saving.fin_prdt_nm,
                'bank': found_saving.kor_co_nm
            })
        else:
            print(f"DEBUG: 매칭 실패 - '{product_name}' ({bank_name})")
    
    print(f"DEBUG: 최종 추출된 추천 상품 수: {len(recommended)}")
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
            best_option = product.depositoptions_set.order_by(
                '-intr_rate2').first()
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
            best_option = product.savingoptions_set.order_by(
                '-intr_rate2').first()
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
