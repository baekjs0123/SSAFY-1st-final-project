# YouTube 기능 설정 가이드

## 1. YouTube Data API v3 키 발급

1. [Google Cloud Console](https://console.cloud.google.com/)에 접속
2. 새 프로젝트 생성 또는 기존 프로젝트 선택
3. "API 및 서비스" > "라이브러리"로 이동
4. "YouTube Data API v3" 검색 후 활성화
5. "API 및 서비스" > "사용자 인증 정보"로 이동
6. "사용자 인증 정보 만들기" > "API 키" 선택
7. 생성된 API 키 복사

## 2. 환경변수 설정

프로젝트 루트에 `.env` 파일을 생성하고 다음 내용을 추가:

```env
VITE_YOUTUBE_API_KEY=여기에_발급받은_API_키_입력
```

## 3. 주요 기능

### 영상 검색 (`/search`)
- 검색어 입력으로 YouTube 영상 검색
- 썸네일, 제목, 채널명, 업로드 날짜 표시
- 영상 클릭 시 상세 페이지로 이동

### 영상 상세 (`/video/:id`)
- YouTube iframe으로 영상 재생
- 영상 제목, 설명, 업로드 날짜 표시
- 채널 정보 (프로필, 구독자 수)
- "나중에 보기" 저장 기능
- 채널 즐겨찾기 기능

### 채널 상세 (`/channel/:id`)
- 채널 배너, 프로필 이미지
- 채널 정보 (구독자 수, 동영상 수)
- 최근 업로드 영상 목록
- 채널 즐겨찾기 추가/제거

### 즐겨찾는 채널 (`/favorites`)
- 저장한 채널 목록 표시
- 채널 클릭 시 채널 상세 페이지로 이동
- 채널 삭제 기능

### 나중에 볼 영상 (`/later`)
- 저장한 영상 목록 표시
- 영상 클릭 시 영상 상세 페이지로 이동

## 4. 데이터 저장

모든 데이터는 브라우저의 localStorage에 저장됩니다:
- `favoriteChannels`: 즐겨찾는 채널 목록
- `savedVideos`: 나중에 볼 영상 목록
- `searchResults`: 최근 검색 결과 (임시)

## 5. 주의사항

- YouTube Data API v3는 일일 할당량이 있습니다 (기본 10,000 단위/일)
- API 키는 외부에 노출되지 않도록 주의하세요
- `.env` 파일은 `.gitignore`에 추가하여 버전 관리에서 제외하세요

## 6. 문제 해결

### API 키 오류
- `.env` 파일의 API 키가 올바른지 확인
- Google Cloud Console에서 API가 활성화되었는지 확인
- API 키에 YouTube Data API v3 권한이 있는지 확인

### 할당량 초과
- Google Cloud Console에서 할당량 사용량 확인
- 필요시 할당량 증가 요청 또는 유료 플랜 고려

### CORS 오류
- YouTube Data API는 브라우저에서 직접 호출 가능
- 다른 도메인에서 사용 시 API 키 제한 설정 확인 