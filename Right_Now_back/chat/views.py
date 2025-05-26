from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.conf import settings
import openai
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import re
import logging

# 로거 설정
logger = logging.getLogger(__name__)

# OpenAI API 키 설정
openai.api_key = settings.OPENAI_API_KEY

@api_view(['POST'])
def web_search(request):
    """
    금융 관련 질문에 대한 응답을 처리하는 뷰
    """
    query = request.data.get('query')
    if not query:
        return Response({'error': '검색어가 필요합니다.'}, status=400)

    try:
        # 금융상품 추천 키워드 체크
        recommendation_keywords = ['추천', '알려줘', '뭐가 좋아', '어떤게 좋아']
        product_types = ['예금', '적금', '보험', '대출', '연금', '저축']
        
        has_recommendation = any(keyword in query for keyword in recommendation_keywords)
        has_product = any(product in query for product in product_types)

        # 금융상품 추천 질문인 경우
        if has_recommendation and has_product:
            logger.info(f"Recommendation query detected: {query}")
            return Response({'type': 'recommendation'})

        # 웹 검색 수행
        search_results = perform_web_search(query)
        
        # OpenAI API를 통한 응답 생성
        logger.info(f"Generating response for query: {query}")
        
        if not settings.OPENAI_API_KEY:
            logger.error("OpenAI API key is not set")
            return Response({
                'error': 'OpenAI API 키가 설정되어 있지 않습니다.',
                'detail': '서버 관리자에게 문의해주세요.'
            }, status=500)

        try:
            current_time = datetime.now().strftime("%Y년 %m월 %d일 %H시 기준")
            
            response = openai.ChatCompletion.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": f"""
                    당신은 금융 분야에 특화된 챗봇입니다. 
                    현재 시각은 {current_time}입니다.
                    
                    다음 지침을 따라 답변해주세요:
                    1. 금/은 시세 관련 질문:
                       - 현재 시세와 최근 추세를 함께 설명
                       - 가격 변동의 주요 원인 간단히 설명
                    
                    2. 부동산 정보 관련 질문:
                       - 해당 지역의 최근 시세 동향 설명
                       - 전/월세 또는 매매가 추이 언급
                       - 시장 상황에 대한 객관적 설명
                    
                    3. 주식 관련 질문:
                       - 해당 종목의 현재 주가 및 최근 등락
                       - 주요 이슈나 뉴스 간단히 언급
                       - 투자 조언은 하지 말 것
                    
                    답변 형식:
                    - 한국어로 친근하게 답변
                    - 정보의 시점을 반드시 명시
                    - 근거 없는 예측은 하지 말 것
                    - 투자 조언이나 확정적 표현은 피할 것
                    """},
                    {"role": "user", "content": f"""
                    질문: {query}
                    
                    검색된 정보:
                    {search_results}
                    """}
                ],
                temperature=0.7,
                max_tokens=500
            )
            
            answer = response.choices[0].message['content'].strip()
            logger.info(f"Generated response: {answer[:100]}...")
            
            return Response({
                'results': [{
                    'title': '금융 정보',
                    'snippet': answer
                }]
            })
            
        except openai.error.OpenAIError as e:
            logger.error(f"OpenAI API error: {str(e)}")
            return Response({
                'error': '죄송합니다. 현재 AI 서비스에 일시적인 문제가 있습니다.',
                'detail': str(e)
            }, status=503)
            
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}", exc_info=True)
        return Response({
            'error': '죄송합니다. 서비스 처리 중 문제가 발생했습니다.',
            'detail': str(e)
        }, status=500)

@api_view(['POST'])
def summarize_search_results(request):
    """
    검색 결과 요약 API (호환성을 위해 유지)
    """
    return Response({'error': 'This endpoint is deprecated'}, status=410)

def perform_web_search(query):
    """
    웹 스크래핑을 통한 실시간 금융 정보 검색
    """
    results = []
    
    try:
        # 웹 검색 수행 (예: 네이버 금융, 부동산 등)
        if any(keyword in query for keyword in ['금', '금값', '금시세']):
            # 금시세 검색
            url = "https://finance.naver.com/marketindex/goldDetail.naver"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            price_element = soup.select_one('.price')
            change_element = soup.select_one('.change')
            
            if price_element and change_element:
                results.append({
                    'title': '금 시세 정보',
                    'snippet': f"현재 금 시세: {price_element.text.strip()}\n변동: {change_element.text.strip()}"
                })
        
        elif any(keyword in query for keyword in ['주가', '주식']):
            # 주식 정보 검색
            stock_name = extract_stock_name(query)
            if stock_name:
                url = f"https://finance.naver.com/search/search.naver?query={stock_name}"
                headers = {'User-Agent': 'Mozilla/5.0'}
                response = requests.get(url, headers=headers)
                soup = BeautifulSoup(response.text, 'html.parser')
                
                stock_info = soup.select_one('.stock_info')
                if stock_info:
                    results.append({
                        'title': f'{stock_name} 주가 정보',
                        'snippet': stock_info.text.strip()
                    })
        
        elif any(keyword in query for keyword in ['부동산', '아파트', '전세', '월세']):
            # 부동산 정보 검색
            location = extract_location(query)
            url = f"https://land.naver.com/news/trendReport.naver"
            headers = {'User-Agent': 'Mozilla/5.0'}
            response = requests.get(url, headers=headers)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            trend_info = soup.select_one('.trend_info')
            if trend_info:
                results.append({
                    'title': '부동산 시장 동향',
                    'snippet': trend_info.text.strip()
                })
    
    except Exception as e:
        logger.error(f"Web search error: {str(e)}")
        results.append({
            'title': '검색 오류',
            'snippet': '죄송합니다. 현재 정보를 가져올 수 없습니다.'
        })
    
    return results

def scrape_gold_price():
    """
    한국금거래소에서 금값 정보 스크래핑
    """
    try:
        url = "https://www.koreagoldx.co.kr/index"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 금시세 정보 추출 - 구체적인 CSS 선택자 사용
        gold_price_element = soup.select_one('#content-area .real-time-price .price')
        timestamp_element = soup.select_one('#content-area .price-timestamp')
        
        if gold_price_element:
            price = gold_price_element.text.strip()
            timestamp = timestamp_element.text.strip() if timestamp_element else datetime.now().strftime("%Y-%m-%d %H:%M")
            
            return [{
                'title': '현재 금값 시세',
                'snippet': f"현재 금 시세 (기준: {timestamp})\n순금 1돈: {price}\n\n※ 이 정보는 실시간 시세이며, 거래소별로 차이가 있을 수 있습니다."
            }]
        else:
            # 대체 사이트에서 시세 확인 (금값 정보를 제공하는 다른 사이트)
            alt_url = "https://www.kitco.com/gold-price-today-usa/"
            alt_response = requests.get(alt_url, headers=headers)
            alt_soup = BeautifulSoup(alt_response.text, 'html.parser')
            
            gold_price_usd = alt_soup.select_one('.data-price-container .price')
            if gold_price_usd:
                return [{
                    'title': '현재 금값 시세 (해외)',
                    'snippet': f"현재 금 시세 (국제 시세)\n{gold_price_usd.text.strip()}/oz (USD)\n\n※ 이 정보는 실시간 국제 시세이며, 국내 소매가와 차이가 있을 수 있습니다."
                }]
    except Exception as e:
        print(f"금값 스크래핑 오류: {e}")
    
    # 모든 시도가 실패한 경우 기본 메시지 반환
    return [{
        'title': '금값 시세 안내',
        'snippet': '현재 시스템 점검으로 인해 실시간 금시세 조회가 어렵습니다. 금값은 매일 변동되며, 정확한 시세는 금거래소나 은행을 통해 확인하실 수 있습니다.'
    }]

def scrape_stock_price(stock_name):
    """
    네이버 금융에서 주식 시세 정보 스크래핑
    """
    try:
        url = f"https://finance.naver.com/search/search.naver?query={stock_name}"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 주식 정보 추출 (실제 웹사이트 구조에 맞게 수정 필요)
        stock_info = soup.select_one('.stock-info')  # 적절한 CSS 선택자로 수정 필요
        
        return [{
            'title': f'{stock_name} 주가 정보',
            'snippet': f"현재 주가: {stock_info.text if stock_info else '정보를 가져올 수 없습니다.'}"
        }]
    except Exception as e:
        print(f"주식 정보 스크래핑 오류: {e}")
        return [{
            'title': '주식 시세 조회 실패',
            'snippet': '죄송합니다. 현재 주식 정보를 가져올 수 없습니다.'
        }]

def scrape_real_estate_info(query):
    """
    네이버 부동산에서 부동산 시세 정보 스크래핑
    """
    try:
        # 지역명 추출
        location = extract_location(query)
        url = f"https://land.naver.com/search/search.naver?query={location}"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 부동산 정보 추출 (실제 웹사이트 구조에 맞게 수정 필요)
        real_estate_info = soup.select_one('.real-estate-info')  # 적절한 CSS 선택자로 수정 필요
        
        return [{
            'title': f'{location} 부동산 시세',
            'snippet': f"시세 정보: {real_estate_info.text if real_estate_info else '정보를 가져올 수 없습니다.'}"
        }]
    except Exception as e:
        print(f"부동산 정보 스크래핑 오류: {e}")
        return [{
            'title': '부동산 시세 조회 실패',
            'snippet': '죄송합니다. 현재 부동산 정보를 가져올 수 없습니다.'
        }]

def extract_stock_name(query):
    """
    쿼리에서 주식 종목명 추출
    """
    # 주요 기업 이름 패턴
    company_patterns = [
        r'삼성전자',
        r'SK하이닉스',
        r'네이버',
        r'카카오',
        # 필요한 기업 패턴 추가
    ]
    
    for pattern in company_patterns:
        if re.search(pattern, query):
            return pattern
    return None

def extract_location(query):
    """
    쿼리에서 지역명 추출
    """
    # 주요 지역 패턴
    location_patterns = [
        r'서울',
        r'경기',
        r'인천',
        r'부산',
        # 필요한 지역 패턴 추가
    ]
    
    for pattern in location_patterns:
        if re.search(pattern, query):
            return pattern
    return '서울'  # 기본값

def summarize_with_gpt(query, search_results):
    """
    GPT를 사용하여 검색 결과를 요약하는 함수
    """
    try:
        response = openai.ChatCompletion.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": """
                당신은 금융 전문가입니다. 웹 검색 결과를 바탕으로 사용자의 질문에 명확하고 정확하게 답변해주세요.
                실시간 금융 정보를 다룰 때는 반드시 정보의 시점을 명시해주세요.
                불확실한 정보는 제공하지 마세요.
                답변은 친근하고 명확하게 해주세요.
                """},
                {"role": "user", "content": f"""
                질문: {query}
                
                검색 결과:
                {search_results}
                
                위 내용을 바탕으로 질문에 답변해주세요.
                특히 가격이나 시세 정보가 있다면 반드시 포함해서 답변해주세요.
                """}
            ],
            temperature=0.3,
            max_tokens=500
        )
        return response.choices[0].message['content'].strip()
    except Exception as e:
        print(f"GPT 요약 오류: {e}")
        raise Exception("검색 결과 요약 중 오류가 발생했습니다.") 