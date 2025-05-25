# Right Now Finance - AI 주식 추천 서비스

## 📋 프로젝트 개요

Right Now Finance는 Django + Vue.js로 구축된 금융 서비스 플랫폼으로, AI를 활용한 주식 추천 기능을 제공합니다.

### 주요 기능
- 🏦 **금융 상품 비교**: 예금, 적금 상품 비교 및 추천
- 📈 **AI 주식 추천**: OpenAI와 Finnhub API를 활용한 개인 맞춤형 주식 투자 추천
- 👥 **사용자 커뮤니티**: 투자 정보 공유 및 소통
- 📱 **반응형 UI**: 모던하고 직관적인 사용자 인터페이스

## 🚀 프로젝트 설정 및 실행

### 1. 백엔드 (Django) 설정

#### 가상환경 생성 및 활성화
```bash
cd Right_Now_back
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux  
source venv/bin/activate
```

#### 패키지 설치
```bash
pip install -r requirements.txt
```

#### 환경 변수 설정
`.env` 파일을 프로젝트 루트에 생성하고 다음 내용을 입력하세요:

```env
# Django Settings
SECRET_KEY=django-insecure-rta7+$3d8jue2#tj@oib9+l@w_#b0wisyy82dv0@ggmcsn@azl
DEBUG=True

# API Keys (실제 키로 교체하세요)
API_KEY=your-api-key-here
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret

# OpenAI API Key for AI recommendations
OPENAI_API_KEY=your-openai-api-key-here

# 금융위원회 주식시세정보 API Key
FSC_STOCK_QUOTE_API_KEY=your-fsc-api-key-here
```

#### 데이터베이스 설정
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser  # 관리자 계정 생성
```

#### Django 서버 실행
```bash
python manage.py runserver
```
서버가 `http://127.0.0.1:8000`에서 실행됩니다.

### 2. 프론트엔드 (Vue.js) 설정

새 터미널 창에서:

```bash
cd Right_Now_front
npm install
npm run dev
```
프론트엔드가 `http://127.0.0.1:5173`에서 실행됩니다.

## 🧪 테스트 실행

### 백엔드 테스트
```bash
cd Right_Now_back
python manage.py test stock_recommendations.tests --verbosity=2

# 또는 pytest 사용
pytest stock_recommendations/tests/ -v
```

### 프론트엔드 테스트
```bash
cd Right_Now_front
npm run test        # 인터랙티브 모드
npm run test:run    # 단발성 실행
npm run test:ui     # UI 모드
```

## 📁 프로젝트 구조

```
Right_Now_Finance/
├── Right_Now_back/          # Django 백엔드
│   ├── stock_recommendations/  # AI 주식 추천 앱
│   │   ├── models.py         # 데이터 모델
│   │   ├── services.py       # Finnhub API 연동
│   │   ├── ai_analysis.py    # OpenAI 분석 서비스
│   │   ├── views.py          # API 뷰
│   │   └── tests/            # 테스트 코드
│   ├── accounts/             # 사용자 인증
│   ├── finance/              # 금융 상품
│   └── content/              # 콘텐츠 관리
│
├── Right_Now_front/          # Vue.js 프론트엔드
│   ├── src/
│   │   ├── components/       # Vue 컴포넌트
│   │   ├── views/            # 페이지 뷰
│   │   ├── stores/           # Pinia 상태 관리
│   │   └── tests/            # 프론트엔드 테스트
│   └── package.json
│
└── README.md
```

## 🔧 API 키 설정

### 금융위원회 주식시세정보 API
1. [공공데이터포털](https://www.data.go.kr/data/15094808/openapi.do) 접속
2. 회원가입 및 API 키 발급
3. `.env` 파일에 `FSC_STOCK_QUOTE_API_KEY` 설정

### OpenAI API  
1. [OpenAI Platform](https://platform.openai.com/) 계정 생성
2. API 키 발급  
3. `.env` 파일에 `OPENAI_API_KEY` 설정

## 📚 API 엔드포인트

### 주식 추천 API
- `GET /api/stock-recommendations/subscription/` - 구독 상태 조회
- `GET /api/stock-recommendations/search/` - 주식 검색
- `GET /api/stock-recommendations/quote/{symbol}/` - 주식 시세 조회
- `POST /api/stock-recommendations/recommendations/` - AI 추천 생성
- `GET /api/stock-recommendations/recommendations/` - 추천 목록 조회

### 인증 API
- `POST /accounts/login/` - 로그인
- `POST /accounts/register/` - 회원가입
- `POST /accounts/logout/` - 로그아웃

## 🛠 개발 도구

### 백엔드 기술 스택
- **Django 4.2**: 웹 프레임워크
- **Django REST Framework**: API 개발
- **PostgreSQL/SQLite**: 데이터베이스
- **OpenAI GPT**: AI 분석
- **금융위원회 주식시세정보 API**: 한국 주식 데이터
- **pytest**: 테스트 프레임워크

### 프론트엔드 기술 스택
- **Vue 3**: 프론트엔드 프레임워크
- **Pinia**: 상태 관리
- **Vue Router**: 라우팅
- **Axios**: HTTP 클라이언트
- **Chart.js**: 데이터 시각화
- **Vitest**: 테스트 프레임워크

## 🔒 보안 설정

### 개발 환경
- CORS 설정이 모든 오리진 허용으로 설정됨
- DEBUG 모드 활성화

### 프로덕션 배포 시 주의사항
1. `DEBUG = False` 설정
2. `SECRET_KEY` 변경
3. `ALLOWED_HOSTS` 설정
4. HTTPS 설정
5. 환경 변수 보안 관리

## 🐛 문제 해결

### 일반적인 오류

1. **마이그레이션 오류**
   ```bash
   python manage.py makemigrations --empty stock_recommendations
   python manage.py migrate
   ```

2. **CORS 오류**
   - Django settings.py의 CORS 설정 확인
   - 프론트엔드 주소가 CORS_ALLOWED_ORIGINS에 포함되었는지 확인

3. **API 키 오류**
   - .env 파일의 API 키 확인
   - 환경 변수가 올바르게 로드되는지 확인

## 🤝 기여 방법

1. Fork the Project
2. Create Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to Branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

## 📄 라이선스

이 프로젝트는 MIT 라이선스 하에 있습니다.

## 📞 문의

프로젝트에 대한 문의사항이 있으시면 이슈를 생성해 주세요. 