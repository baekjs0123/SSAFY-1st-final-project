# 커뮤니티 게시판 (CRUD) API

## 개요
회원간 소통을 위한 커뮤니티 게시판 기능입니다. 
- 카테고리별 게시글 작성
- 댓글 및 답글 기능
- 본인 작성글만 수정/삭제 가능
- 검색 기능

## 주요 기능

### 1. 게시판 기능
- 게시글 목록 조회
- 게시글 상세 조회 (조회수 자동 증가)
- 게시글 작성 (로그인 필요)
- 게시글 수정/삭제 (본인 작성글만)
- 카테고리별 필터링
- 검색 기능

### 2. 댓글 기능
- 댓글 작성 (로그인 필요)
- 답글 작성
- 댓글 수정/삭제 (본인 작성 댓글만)

### 3. 카테고리
- `general`: 자유게시판
- `review`: 금융상품 리뷰
- `tips`: 투자 팁
- `question`: Q&A

## API 엔드포인트

### 게시판 API

#### 1. 게시글 목록 조회
```
GET /crud/boards/
```

**쿼리 파라미터:**
- `category`: 카테고리 필터 (예: `general`, `review`, `tips`, `question`)
- `search`: 검색어 (제목, 내용, 작성자에서 검색)
- `author=me`: 내가 작성한 글만 조회 (로그인 필요)

**응답 예시:**
```json
[
  {
    "id": 1,
    "title": "투자 초보자를 위한 팁",
    "author": {
      "id": 1,
      "username": "joonk2",
      "display_name": "고준환"
    },
    "category": "tips",
    "category_display": "투자 팁",
    "views": 15,
    "comments_count": 3,
    "created_at": "2024-01-01T10:00:00Z",
    "updated_at": "2024-01-01T10:00:00Z"
  }
]
```

#### 2. 게시글 상세 조회
```
GET /crud/boards/{id}/
```

**응답 예시:**
```json
{
  "id": 1,
  "title": "투자 초보자를 위한 팁",
  "content": "투자를 시작하는 분들을 위한 기본 가이드입니다...",
  "author": {
    "id": 1,
    "username": "joonk2",
    "display_name": "고준환"
  },
  "category": "tips",
  "category_display": "투자 팁",
  "views": 16,
  "created_at": "2024-01-01T10:00:00Z",
  "updated_at": "2024-01-01T10:00:00Z",
  "can_edit": true,
  "can_delete": true,
  "comments": [
    {
      "id": 1,
      "content": "좋은 정보 감사합니다!",
      "author": {
        "id": 2,
        "username": "user2",
        "display_name": "김철수"
      },
      "parent_comment": null,
      "created_at": "2024-01-01T11:00:00Z",
      "updated_at": "2024-01-01T11:00:00Z",
      "is_reply": false,
      "can_edit": false,
      "can_delete": false,
      "replies": []
    }
  ]
}
```

#### 3. 게시글 작성
```
POST /crud/boards/
Authorization: Bearer <token>
```

**요청 예시:**
```json
{
  "title": "새 투자 팁",
  "content": "내용입니다...",
  "category": "tips"
}
```

#### 4. 게시글 수정
```
PUT /crud/boards/{id}/
Authorization: Bearer <token>
```

#### 5. 게시글 삭제
```
DELETE /crud/boards/{id}/
Authorization: Bearer <token>
```

#### 6. 카테고리 목록 조회
```
GET /crud/boards/categories/
```

**응답 예시:**
```json
[
  {"value": "general", "label": "자유게시판"},
  {"value": "review", "label": "금융상품 리뷰"},
  {"value": "tips", "label": "투자 팁"},
  {"value": "question", "label": "Q&A"}
]
```

#### 7. 내가 작성한 게시글
```
GET /crud/boards/my_posts/
Authorization: Bearer <token>
```

### 댓글 API

#### 1. 댓글 작성
```
POST /crud/comments/
Authorization: Bearer <token>
```

**요청 예시:**
```json
{
  "content": "좋은 글 감사합니다!",
  "board": 1
}
```

#### 2. 답글 작성
```
POST /crud/comments/{comment_id}/reply/
Authorization: Bearer <token>
```

**요청 예시:**
```json
{
  "content": "동의합니다!"
}
```

#### 3. 댓글 수정
```
PUT /crud/comments/{id}/
Authorization: Bearer <token>
```

#### 4. 댓글 삭제
```
DELETE /crud/comments/{id}/
Authorization: Bearer <token>
```

#### 5. 특정 게시글의 댓글 조회
```
GET /crud/comments/?board={board_id}
```

#### 6. 내가 작성한 댓글
```
GET /crud/comments/my_comments/
Authorization: Bearer <token>
```

## 권한 설정

### 게시글
- **조회**: 모든 사용자 (로그인 불필요)
- **작성**: 로그인한 사용자만
- **수정/삭제**: 작성자만 가능

### 댓글
- **조회**: 모든 사용자 (로그인 불필요)
- **작성**: 로그인한 사용자만
- **수정/삭제**: 작성자만 가능

## 검증 규칙

### 게시글
- 제목: 최소 2글자 이상
- 내용: 최소 10글자 이상

### 댓글
- 내용: 최소 2글자 이상

## 사용 예시 (JavaScript)

```javascript
// 게시글 목록 조회
const response = await fetch('/crud/boards/');
const boards = await response.json();

// 게시글 작성
const newBoard = await fetch('/crud/boards/', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'Authorization': `Bearer ${token}`
  },
  body: JSON.stringify({
    title: '새 게시글',
    content: '내용입니다...',
    category: 'general'
  })
});

// 댓글 작성
const newComment = await fetch('/crud/comments/', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'Authorization': `Bearer ${token}`
  },
  body: JSON.stringify({
    content: '댓글 내용',
    board: 1
  })
});
``` 