# 챗봇 금융상품 추천 기능 설정 가이드

## 🚀 개요

기존 챗봇에 금융상품 추천 기능이 추가되었습니다. OpenAI API를 활용하여 사용자의 상황에 맞는 맞춤형 예금/적금 상품을 추천합니다.

## 📋 주요 기능

1. **사용자 정보 수집**: 연봉, 투자성향, 저축성향, 나이, 기존 가입상품
2. **맞춤형 상품 추천**: DB에 저장된 414개 금융상품 중 적절한 상품 추천
3. **추천 근거 제공**: 추천 이유를 명확히 설명
4. **상품 상세보기**: 추천 상품 클릭시 해당 페이지로 이동

## 🔧 설정 방법

### 1. OpenAI API Key 설정

1. `.env` 파일에 다음 내용을 추가하세요:

```env
# 기존 설정들...
OPENAI_API_KEY=sk-your_openai_api_key_here
```

2. OpenAI API Key는 [OpenAI Platform](https://platform.openai.com/api-keys)에서 발급받으실 수 있습니다.

### 2. 프론트엔드 설정

프론트엔드에서도 일반 금융 질문 응답을 위해 OpenAI API Key가 필요합니다.

1. `Right_Now_front/.env` 파일에 다음 내용을 추가하세요:

```env
VITE_OPENAI_API_KEY=sk-your_openai_api_key_here
```

## 🎯 사용 방법

### 챗봇 이용자 입장

1. 홈페이지 우측 하단의 챗봇 아이콘을 클릭
2. 다음과 같은 키워드로 금융상품 추천 요청:
   - "금융상품 추천해줘"
   - "적금 추천"
   - "예금 상품 추천"
   - "저축 상품 알려줘"

3. 챗봇이 사용자 정보를 차례로 질문
4. 모든 정보 제공 후 맞춤형 상품 추천 받기
5. 추천 상품 클릭하여 상세 정보 확인

### 추천 시스템 로직

- **안정적 성향**: 예금 상품 위주, 높은 기본 금리
- **중립적 성향**: 예금과 적금 균형 추천  
- **공격적 성향**: 적금 상품 위주, 우대조건 활용 가능한 상품
- **고소득자**: 우대조건이 좋은 상품
- **저소득자**: 가입 조건이 관대한 상품

## 🛠 기술적 구현

### 백엔드 (Django)

1. **새로운 API 엔드포인트**:
   - `POST /finance/chatbot/recommend/`: 금융상품 추천
   - `GET /finance/products-summary/`: 상품 요약 정보

2. **주요 함수**:
   - `chatbot_recommend_products()`: 메인 추천 로직
   - `_analyze_if_needs_user_info()`: 사용자 정보 필요성 분석
   - `_extract_recommended_products()`: 추천 상품 추출

### 프론트엔드 (Vue.js)

1. **키워드 감지**: 추천 관련 키워드 자동 감지
2. **하이브리드 접근**: 추천 요청시 백엔드 API, 일반 질문시 프론트엔드 OpenAI API
3. **UI 개선**: 추천 상품 카드 형태로 표시

## 🚨 주의사항

1. **API 키 보안**: 
   - `.env` 파일은 절대 Git에 커밋하지 마세요
   - 프로덕션 환경에서는 환경변수로 관리하세요

2. **API 비용**:
   - OpenAI API 사용량에 따라 비용이 발생합니다
   - 필요시 요청 제한 로직 추가를 권장합니다

3. **성능 최적화**:
   - 현재 상위 10개 상품만 참조하여 응답 속도 최적화
   - 필요시 캐싱 로직 추가 가능

## 🔍 테스트 방법

1. **기본 기능 테스트**:
```bash
# 백엔드 서버 실행
cd Right_Now_back
python manage.py runserver

# 프론트엔드 서버 실행  
cd Right_Now_front
npm run dev
```

2. **API 테스트** (옵션):
```bash
curl -X POST http://127.0.0.1:8000/finance/chatbot/recommend/ \
  -H "Content-Type: application/json" \
  -d '{
    "message": "적금 상품 추천해주세요",
    "user_info": {
      "salary": "4000만원",
      "investment_type": "중립적",
      "saving_type": "장기",
      "age": "30",
      "existing_products": "없음"
    }
  }'
```

## 📞 문의

기능 사용 중 문제가 발생하면 다음을 확인해주세요:

1. OpenAI API Key가 올바르게 설정되었는지
2. 인터넷 연결이 정상인지
3. 백엔드 서버가 정상 실행되고 있는지

---

이제 맞춤형 금융상품 추천 챗봇을 이용하실 수 있습니다! 🎉 