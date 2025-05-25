#!/usr/bin/env python
"""
FSC API 응답 디버깅 스크립트
"""
import os
import requests
from dotenv import load_dotenv

# 환경 변수 로드
load_dotenv()

def test_fsc_api():
    """FSC API 직접 호출 테스트"""
    api_key = os.getenv('FSC_STOCK_QUOTE_API_KEY')
    if not api_key:
        print("❌ FSC_STOCK_QUOTE_API_KEY가 설정되지 않았습니다.")
        return
    
    print(f"🔑 API Key: {api_key[:20]}...")
    
    # 기본 URL
    base_url = 'http://apis.data.go.kr/1160100/service/GetStockSecuritiesInfoService'
    endpoint = f"{base_url}/getStockPriceInfo"
    
    # 파라미터
    params = {
        'serviceKey': api_key,
        'numOfRows': 10,
        'pageNo': 1,
        'resultType': 'json'
    }
    
    print(f"📞 API URL: {endpoint}")
    print(f"📋 Parameters: {params}")
    
    try:
        response = requests.get(endpoint, params=params, timeout=30)
        print(f"📊 Response Status Code: {response.status_code}")
        print(f"📄 Response Headers: {dict(response.headers)}")
        print(f"📝 Response Content (first 500 chars):")
        print("-" * 50)
        print(response.text[:500])
        print("-" * 50)
        
        if response.status_code == 200:
            try:
                data = response.json()
                print("✅ JSON 파싱 성공!")
                print(f"🔍 Response Structure: {list(data.keys()) if isinstance(data, dict) else 'Not a dict'}")
                
                if isinstance(data, dict) and 'response' in data:
                    resp = data['response']
                    print(f"📂 Response Keys: {list(resp.keys())}")
                    
                    if 'header' in resp:
                        header = resp['header']
                        print(f"📋 Header: {header}")
                        
                    if 'body' in resp:
                        body = resp['body']
                        print(f"📄 Body Keys: {list(body.keys()) if isinstance(body, dict) else 'Not a dict'}")
                        
                        if isinstance(body, dict) and 'items' in body:
                            items = body['items']
                            print(f"📊 Items Type: {type(items)}")
                            if isinstance(items, dict) and 'item' in items:
                                item_list = items['item']
                                print(f"📈 Item Count: {len(item_list) if isinstance(item_list, list) else 1}")
                                if isinstance(item_list, list) and item_list:
                                    print(f"📝 First Item Keys: {list(item_list[0].keys())}")
                                elif isinstance(item_list, dict):
                                    print(f"📝 Item Keys: {list(item_list.keys())}")
                                    
            except Exception as e:
                print(f"❌ JSON 파싱 실패: {e}")
                
    except Exception as e:
        print(f"❌ API 호출 실패: {e}")

def test_with_specific_symbol():
    """특정 종목으로 테스트"""
    api_key = os.getenv('FSC_STOCK_QUOTE_API_KEY')
    if not api_key:
        print("❌ FSC_STOCK_QUOTE_API_KEY가 설정되지 않았습니다.")
        return
    
    print("\n🎯 삼성전자(005930) 테스트")
    
    base_url = 'http://apis.data.go.kr/1160100/service/GetStockSecuritiesInfoService'
    endpoint = f"{base_url}/getStockPriceInfo"
    
    params = {
        'serviceKey': api_key,
        'numOfRows': 5,
        'pageNo': 1,
        'resultType': 'json',
        'srtnCd': '005930'  # 삼성전자
    }
    
    try:
        response = requests.get(endpoint, params=params, timeout=30)
        print(f"📊 Status Code: {response.status_code}")
        print(f"📝 Response (first 1000 chars):")
        print("-" * 50)
        print(response.text[:1000])
        print("-" * 50)
        
    except Exception as e:
        print(f"❌ 삼성전자 테스트 실패: {e}")

if __name__ == "__main__":
    print("🚀 FSC API 디버깅 시작")
    print("=" * 60)
    
    test_fsc_api()
    test_with_specific_symbol()
    
    print("=" * 60)
    print("✨ 디버깅 완료") 