#!/usr/bin/env python
import os
import sys
import django
import requests
import json

# Django 설정
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'right_now.settings')
django.setup()

def test_api():
    """API 테스트"""
    base_url = "http://127.0.0.1:8000/api/stock-recommendations"
    
    # 1. 영어 검색 테스트
    print("=== 영어 검색 테스트 ===")
    try:
        response = requests.get(f"{base_url}/search/", params={"query": "samsung"})
        print(f"상태 코드: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"결과: {json.dumps(data, ensure_ascii=False, indent=2)}")
        else:
            print(f"오류: {response.text}")
    except Exception as e:
        print(f"요청 실패: {e}")
    
    # 2. 종목 코드 검색 테스트
    print("\n=== 종목 코드 검색 테스트 ===")
    try:
        response = requests.get(f"{base_url}/search/", params={"query": "005930"})
        print(f"상태 코드: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"결과: {json.dumps(data, ensure_ascii=False, indent=2)}")
        else:
            print(f"오류: {response.text}")
    except Exception as e:
        print(f"요청 실패: {e}")
    
    # 3. 한글 검색 테스트 (URL 인코딩)
    print("\n=== 한글 검색 테스트 ===")
    try:
        import urllib.parse
        encoded_query = urllib.parse.quote("삼성")
        response = requests.get(f"{base_url}/search/?query={encoded_query}")
        print(f"상태 코드: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"결과: {json.dumps(data, ensure_ascii=False, indent=2)}")
        else:
            print(f"오류: {response.text}")
    except Exception as e:
        print(f"요청 실패: {e}")

if __name__ == "__main__":
    test_api() 