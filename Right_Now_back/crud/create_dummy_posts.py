#!/usr/bin/env python
"""
CRUD 게시판 더미 데이터 생성 스크립트 (JSON Fixture 생성)
"""

import os
import sys
import django
from datetime import datetime, timedelta
import random
import json
from django.utils import timezone

# Django 설정
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'right_now.settings')
django.setup()

from crud.models import Board, Comment
from accounts.models import CustomUser

def create_dummy_posts_json():
    """더미 게시글을 JSON fixture로 생성 (기존 파일에 추가)"""
    
    # 사용자 목록 가져오기
    users = list(CustomUser.objects.all())
    if not users:
        print("❌ 사용자가 없습니다. 먼저 사용자를 생성해주세요.")
        return
    
    # 기존 fixture 파일 확인 및 로드
    # crud/fixtures 디렉토리 사용
    fixtures_dir = os.path.join(os.path.dirname(__file__), 'fixtures')
    output_file = os.path.join(fixtures_dir, 'crud_fixtures.json')
    
    # fixtures 디렉토리가 없으면 생성
    if not os.path.exists(fixtures_dir):
        os.makedirs(fixtures_dir)
        print(f"📁 fixtures 디렉토리를 생성했습니다: {fixtures_dir}")
    
    existing_fixtures = []
    max_board_pk = 0
    max_comment_pk = 0
    
    if os.path.exists(output_file):
        try:
            with open(output_file, 'r', encoding='utf-8') as f:
                existing_fixtures = json.load(f)
            
            # 기존 데이터에서 최대 PK 찾기
            for fixture in existing_fixtures:
                if fixture['model'] == 'crud.board':
                    max_board_pk = max(max_board_pk, fixture['pk'])
                elif fixture['model'] == 'crud.comment':
                    max_comment_pk = max(max_comment_pk, fixture['pk'])
            
            print(f"📁 기존 fixture 파일 발견: {len(existing_fixtures)}개 항목")
            print(f"📊 기존 최대 Board PK: {max_board_pk}, Comment PK: {max_comment_pk}")
        except Exception as e:
            print(f"⚠️ 기존 파일 읽기 실패: {e}")
            existing_fixtures = []
    else:
        print("📁 새로운 fixture 파일을 생성합니다.")
    
    print(f"📝 {len(users)}명의 사용자로 더미 데이터 JSON 생성 시작...")
    
    # 카테고리별 더미 데이터
    dummy_data = {
        'general': {
            'titles': [
                "금융 초보자를 위한 첫 투자 가이드",
                "20대 직장인의 자산관리 노하우",
                "부동산 vs 주식, 어디에 투자할까?",
                "적금 vs 예금, 현명한 선택은?",
                "투자 실패담과 교훈들",
                "경제 뉴스 읽는 법",
                "금융상품 비교 사이트 추천",
                "신용점수 관리 팁",
                "보험 가입 전 체크리스트",
                "은행 수수료 절약하는 방법",
                "투자 포트폴리오 구성법",
                "금융 용어 쉽게 이해하기",
                "재테크 관련 도서 추천",
                "금융 앱 사용 후기",
                "투자 심리학과 감정 관리"
            ],
            'contents': [
                "안녕하세요! 금융 초보자입니다. 처음 투자를 시작하려고 하는데 어떤 것부터 공부해야 할까요? 주식, 펀드, 적금 등 다양한 옵션이 있어서 혼란스럽네요. 경험 있으신 분들의 조언 부탁드립니다.",
                "20대 직장인으로서 월급의 몇 퍼센트를 저축하고 투자해야 할지 고민입니다. 현재 월급 300만원 정도 받고 있는데, 생활비 제외하고 100만원 정도 여유가 있어요. 이 돈을 어떻게 활용하면 좋을까요?",
                "부동산 투자와 주식 투자 중 어느 것이 더 안전하고 수익성이 좋을까요? 각각의 장단점과 현재 시장 상황을 고려한 조언 부탁드립니다.",
                "은행 적금과 예금의 차이점이 무엇인지 정확히 알고 싶습니다. 금리도 비슷한 것 같은데 어떤 기준으로 선택해야 할까요?",
                "투자를 시작한 지 1년 정도 됐는데 손실이 많이 났습니다. 제가 어떤 실수를 했는지 돌아보고 싶어요. 비슷한 경험 있으신 분들의 이야기 들어보고 싶습니다.",
                "경제 뉴스를 봐도 무슨 말인지 이해가 안 됩니다. 금융 초보자도 쉽게 이해할 수 있는 경제 뉴스 읽는 방법이 있을까요?",
                "금융상품을 비교할 때 유용한 사이트나 앱이 있나요? 은행마다 조건이 달라서 비교하기가 어렵네요.",
                "신용점수가 투자나 대출에 어떤 영향을 미치는지 궁금합니다. 신용점수를 올리는 방법도 알고 싶어요.",
                "보험에 가입하려고 하는데 종류가 너무 많아서 어떤 것을 선택해야 할지 모르겠습니다. 꼭 필요한 보험만 추천해주세요.",
                "은행 수수료가 생각보다 많이 나가는 것 같아요. 수수료를 절약할 수 있는 방법이 있을까요?",
                "투자 포트폴리오를 어떻게 구성해야 할지 고민입니다. 나이와 소득에 따라 달라지는 건가요?",
                "금융 용어들이 너무 어려워요. 쉽게 설명해주는 자료나 사이트가 있을까요?",
                "재테크 공부를 위해 책을 읽고 싶은데 초보자에게 추천할 만한 책이 있나요?",
                "요즘 금융 관련 앱들이 많이 나오는데 실제로 사용해보신 분들의 후기가 궁금합니다.",
                "투자할 때 감정적으로 판단하게 되는 경우가 많은데, 이런 심리적 요소를 어떻게 관리해야 할까요?"
            ]
        },
        'review': {
            'titles': [
                "KB국민은행 적금 상품 후기",
                "신한은행 예금 상품 비교 분석",
                "하나은행 펀드 투자 경험담",
                "우리은행 대출 상품 이용 후기",
                "NH농협은행 적금 추천",
                "IBK기업은행 예금 상품 리뷰",
                "카카오뱅크 적금 장단점",
                "토스뱅크 예금 상품 후기",
                "SC제일은행 투자상품 리뷰",
                "씨티은행 외화예금 경험담",
                "DGB대구은행 적금 상품 분석",
                "BNK부산은행 예금 후기",
                "광주은행 특판 적금 리뷰",
                "전북은행 정기예금 추천",
                "제주은행 적금 상품 비교"
            ],
            'contents': [
                "KB국민은행의 '내 맘대로 적금'을 6개월째 이용하고 있습니다. 금리는 3.2%로 나쁘지 않고, 자유적립식이라 부담이 없어요. 다만 중도해지 시 금리가 많이 깎이는 점은 아쉽습니다. 전반적으로 만족하고 있어요.",
                "신한은행의 여러 예금 상품을 비교해봤습니다. '신한 쏠편한 정기예금'이 금리 면에서 가장 좋았고, 인터넷뱅킹으로 쉽게 가입할 수 있어서 편리했습니다. 고객센터 응대도 친절했어요.",
                "하나은행에서 펀드 투자를 시작했는데 초기 상담이 정말 도움이 됐습니다. 리스크 성향에 맞는 상품을 추천해줘서 안정적으로 수익을 내고 있어요. 수수료는 조금 아쉽지만 전문적인 관리가 장점입니다.",
                "우리은행 주택담보대출을 이용했는데 금리가 다른 은행보다 낮았습니다. 대출 심사도 빠르게 진행됐고, 담당자가 친절하게 설명해줘서 좋았어요. 중도상환 수수료도 합리적입니다.",
                "NH농협은행의 '채움적금'을 추천합니다. 농협 특유의 안정감이 있고, 금리도 경쟁력 있어요. 특히 농협카드와 연계하면 추가 혜택이 있어서 더욱 좋습니다.",
                "IBK기업은행의 정기예금을 이용해봤는데 금리가 생각보다 좋았습니다. 기업은행이라 그런지 법인 고객 서비스가 특히 좋더라고요. 개인 고객도 충분히 만족할 만합니다.",
                "카카오뱅크 적금의 가장 큰 장점은 편리함입니다. 앱으로 모든 것이 해결되고, 24시간 언제든 거래 가능해요. 금리도 시중은행과 비슷한 수준이라 만족합니다.",
                "토스뱅크 예금을 이용해봤는데 UI가 정말 직관적이고 사용하기 쉬워요. 금리도 괜찮고 각종 혜택도 많습니다. 다만 오프라인 지점이 없어서 복잡한 업무는 제한적이에요.",
                "SC제일은행의 투자상품을 이용해봤는데 외국계 은행답게 글로벌 투자 옵션이 다양했습니다. 상담사의 전문성도 높고, 투자 정보 제공도 충실해요.",
                "씨티은행에서 외화예금을 해봤는데 환율 우대 혜택이 좋았습니다. 달러, 유로 등 다양한 통화로 예금할 수 있어서 환 분산 효과도 있어요.",
                "DGB대구은행의 지역 특화 적금 상품이 인상적이었습니다. 지역민 우대 금리가 있어서 더욱 유리했고, 지점 접근성도 좋아요.",
                "BNK부산은행 예금을 이용해봤는데 부산 지역 특화 혜택이 많았습니다. 금리도 경쟁력 있고, 지역 상권과 연계된 할인 혜택도 좋아요.",
                "광주은행의 특판 적금을 놓치지 않고 가입했습니다. 한정 기간이라 금리가 특히 좋았고, 가입 조건도 까다롭지 않아서 만족해요.",
                "전북은행 정기예금의 금리가 예상보다 좋았습니다. 지방은행이라 서비스 품질이 걱정됐는데 오히려 더 세심하고 친절했어요.",
                "제주은행의 적금 상품들을 비교해봤는데 제주도민 우대 혜택이 특히 좋았습니다. 관광 관련 제휴 혜택도 있어서 제주 거주자에게는 추천합니다."
            ]
        },
        'tips': {
            'titles': [
                "주식 투자 초보자를 위한 5가지 원칙",
                "분산투자의 중요성과 실전 방법",
                "손절매 타이밍 잡는 법",
                "배당주 투자 전략",
                "ETF 투자의 장점과 선택 기준",
                "가치투자 vs 성장투자 비교",
                "투자 심리학: 감정 조절하는 법",
                "경제 지표 읽는 방법",
                "달러 코스트 애버리징 전략",
                "리밸런싱의 중요성",
                "투자 일기 작성법",
                "세금 효율적인 투자 방법",
                "투자 목표 설정하는 법",
                "시장 타이밍 vs 시간 분산",
                "투자 포트폴리오 점검 주기"
            ],
            'contents': [
                "주식 투자를 시작하는 분들을 위한 5가지 기본 원칙을 공유합니다. 1) 여유자금으로만 투자하기 2) 분산투자하기 3) 장기적 관점 갖기 4) 감정적 판단 피하기 5) 지속적으로 공부하기. 이 원칙들을 지키면 큰 실수는 피할 수 있어요.",
                "분산투자는 투자의 기본입니다. 업종별, 지역별, 자산별로 분산하는 것이 중요해요. 예를 들어 IT, 금융, 제조업 등 다양한 섹터에 투자하고, 국내외 시장에도 분산하는 것이 좋습니다. ETF를 활용하면 쉽게 분산투자할 수 있어요.",
                "손절매는 투자에서 가장 어려운 결정 중 하나입니다. 미리 손절 기준을 정해두고 감정에 휘둘리지 않는 것이 중요해요. 보통 매수가 대비 -10~20% 선에서 손절하는 것을 추천합니다.",
                "배당주 투자는 안정적인 현금흐름을 원하는 투자자에게 좋습니다. 배당수익률뿐만 아니라 배당 성장률, 배당 지속성도 함께 고려해야 해요. 배당귀족주나 배당킹 같은 우량 배당주를 찾아보세요.",
                "ETF는 개별 주식 선택의 부담을 줄여주는 좋은 투자 수단입니다. 시장 전체에 투자하는 효과를 낼 수 있고, 비용도 저렴해요. 국내 ETF뿐만 아니라 해외 ETF도 고려해보세요.",
                "가치투자는 저평가된 기업을 찾아 투자하는 방법이고, 성장투자는 빠르게 성장하는 기업에 투자하는 방법입니다. 각각의 장단점을 이해하고 자신의 투자 성향에 맞는 방법을 선택하세요.",
                "투자에서 감정 조절은 매우 중요합니다. 욕심과 두려움을 조절하는 것이 핵심이에요. 투자 원칙을 미리 정해두고, 시장 상황에 휘둘리지 않는 것이 중요합니다.",
                "경제 지표를 읽는 능력은 투자 판단에 도움이 됩니다. GDP, 물가상승률, 고용지표 등을 주기적으로 확인하고, 이것이 시장에 미치는 영향을 이해해보세요.",
                "달러 코스트 애버리징은 정기적으로 일정 금액을 투자하는 방법입니다. 시장 타이밍을 맞추기 어려운 개인투자자에게 좋은 전략이에요. 변동성을 줄이고 평균 매수단가를 낮출 수 있습니다.",
                "포트폴리오 리밸런싱은 정기적으로 자산 비중을 조정하는 것입니다. 시장 상황에 따라 자산 비중이 변하므로, 원래 계획했던 비중으로 되돌리는 작업이 필요해요.",
                "투자 일기를 작성하면 자신의 투자 패턴을 파악할 수 있습니다. 매수/매도 이유, 시장 상황, 감정 상태 등을 기록해보세요. 나중에 투자 실력 향상에 큰 도움이 됩니다.",
                "세금을 고려한 투자도 중요합니다. ISA, 연금저축 등 세제혜택 계좌를 활용하고, 양도소득세를 고려한 매매 타이밍을 잡는 것이 좋아요.",
                "투자 목표를 명확히 설정하는 것이 중요합니다. 언제까지, 얼마나 모을 것인지 구체적으로 정하고, 이에 맞는 투자 전략을 세우세요.",
                "시장 타이밍을 맞추는 것은 매우 어렵습니다. 대신 시간 분산을 통해 투자하는 것이 더 안전하고 효과적이에요. 정기적으로 투자하는 습관을 기르세요.",
                "포트폴리오는 정기적으로 점검해야 합니다. 분기별 또는 반기별로 점검하여 목표 수익률 달성 여부, 리스크 수준 등을 확인하고 필요시 조정하세요."
            ]
        },
        'question': {
            'titles': [
                "주식 계좌 개설 어디서 하는 게 좋을까요?",
                "ETF와 펀드의 차이점이 뭔가요?",
                "투자 원금 손실이 무서워요",
                "월 50만원으로 어떻게 투자하면 좋을까요?",
                "주식 공부는 어떻게 시작해야 하나요?",
                "은행 적금 vs 주식 투자 고민됩니다",
                "투자 앱 추천해주세요",
                "배당금에도 세금이 붙나요?",
                "해외 주식 투자 방법이 궁금해요",
                "투자 실패 후 재기 방법은?",
                "로보어드바이저 서비스 어떤가요?",
                "투자 관련 유튜브 채널 추천",
                "주식 차트 보는 법을 알고 싶어요",
                "투자 동아리나 스터디 찾고 있어요",
                "은퇴 후 투자 전략이 궁금합니다"
            ],
            'contents': [
                "주식 투자를 시작하려고 하는데 어느 증권사에서 계좌를 개설하는 게 좋을까요? 수수료, 앱 사용성, 정보 제공 등을 고려해서 추천해주세요.",
                "ETF와 펀드의 차이점을 쉽게 설명해주실 수 있나요? 어떤 상황에서 어떤 것을 선택하는 게 좋은지도 궁금합니다.",
                "투자를 시작하고 싶은데 원금 손실이 너무 무서워요. 안전하게 투자할 수 있는 방법이 있을까요?",
                "매월 50만원 정도 투자할 수 있는데 어떻게 배분하면 좋을까요? 주식, 펀드, 적금 등의 비율을 어떻게 잡아야 할지 모르겠어요.",
                "주식 투자 공부를 어떻게 시작해야 할지 막막합니다. 기초부터 차근차근 배울 수 있는 방법을 알려주세요.",
                "안전한 은행 적금과 위험하지만 수익률 높은 주식 투자 사이에서 고민됩니다. 어떤 기준으로 선택해야 할까요?",
                "투자 관련 앱이 너무 많아서 어떤 것을 사용해야 할지 모르겠어요. 실제 사용해보신 분들의 추천 부탁드립니다.",
                "주식 배당금을 받으면 세금을 얼마나 내야 하나요? 세금 계산 방법과 절세 방법이 궁금합니다.",
                "해외 주식에 투자하고 싶은데 어떤 방법이 있나요? 직접 투자와 간접 투자의 차이점도 알고 싶어요.",
                "투자에서 큰 손실을 봤는데 어떻게 재기해야 할까요? 심리적 충격도 크고 다시 시작하기가 두려워요.",
                "로보어드바이저 서비스를 이용해보신 분 계신가요? 장단점과 실제 수익률이 궁금합니다.",
                "투자 공부에 도움이 되는 유튜브 채널을 추천해주세요. 초보자도 이해하기 쉬운 채널이면 좋겠어요.",
                "주식 차트를 보는 방법을 배우고 싶습니다. 기술적 분석의 기초부터 알려주실 수 있나요?",
                "투자 공부를 함께 할 수 있는 동아리나 스터디 그룹을 찾고 있습니다. 어디서 찾을 수 있을까요?",
                "은퇴를 앞두고 있는데 안전한 투자 전략이 궁금합니다. 나이가 들수록 어떻게 포트폴리오를 조정해야 할까요?"
            ]
        }
    }
    
    # JSON fixture 데이터 생성 (기존 데이터에 추가)
    fixtures = existing_fixtures.copy()  # 기존 데이터 복사
    board_pk = max_board_pk + 1  # 기존 최대값 다음부터 시작
    comment_pk = max_comment_pk + 1
    
    # 각 카테고리별로 15개씩 게시글 생성
    total_created = 0
    
    for category, data in dummy_data.items():
        print(f"\n📂 {category} 카테고리 게시글 JSON 생성 중...")
        
        for i in range(15):
            # 랜덤 사용자 선택
            author = random.choice(users)
            
            # 랜덤 생성 시간 (최근 30일 내)
            days_ago = random.randint(0, 30)
            hours_ago = random.randint(0, 23)
            created_time = timezone.now() - timedelta(days=days_ago, hours=hours_ago)
            
            # 게시글 fixture 생성
            board_fixture = {
                "model": "crud.board",
                "pk": board_pk,
                "fields": {
                    "title": data['titles'][i],
                    "content": data['contents'][i],
                    "author": author.pk,
                    "category": category,
                    "views": random.randint(5, 200),
                    "created_at": created_time.isoformat(),
                    "updated_at": created_time.isoformat()
                }
            }
            fixtures.append(board_fixture)
            
            # 랜덤하게 댓글 생성 (0~5개)
            comment_count = random.randint(0, 5)
            for j in range(comment_count):
                comment_author = random.choice(users)
                # 게시글 작성 후 1시간~7일 사이에 댓글 작성
                comment_time = created_time + timedelta(
                    hours=random.randint(1, 168)  # 7일 = 168시간
                )
                
                comment_contents = [
                    "좋은 정보 감사합니다!",
                    "저도 비슷한 경험이 있어요.",
                    "도움이 많이 됐습니다.",
                    "추가 질문이 있는데요...",
                    "다른 의견도 있을 것 같아요.",
                    "실제로 해보니 어떠셨나요?",
                    "더 자세한 설명 부탁드려요.",
                    "저는 다르게 생각해요.",
                    "경험담 공유해주셔서 감사해요.",
                    "참고하겠습니다!"
                ]
                
                comment_fixture = {
                    "model": "crud.comment",
                    "pk": comment_pk,
                    "fields": {
                        "board": board_pk,
                        "author": comment_author.pk,
                        "content": random.choice(comment_contents),
                        "created_at": comment_time.isoformat(),
                        "updated_at": comment_time.isoformat()
                    }
                }
                fixtures.append(comment_fixture)
                comment_pk += 1
            
            board_pk += 1
            total_created += 1
            print(f"  ✅ {data['titles'][i][:30]}... (댓글 {comment_count}개)")
    
    # JSON 파일로 저장
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(fixtures, f, ensure_ascii=False, indent=2)
    
    print(f"\n🎉 총 {total_created}개의 게시글이 추가되었습니다!")
    print(f"📁 파일 위치: {output_file}")
    print(f"📊 전체 fixture 개수: {len(fixtures)}개 (기존 + 새로 추가)")
    print(f"📊 기존 데이터: {len(existing_fixtures)}개")
    print(f"📊 새로 추가된 데이터: {len(fixtures) - len(existing_fixtures)}개")
    
    # 새로 생성된 게시글 통계
    new_boards = [f for f in fixtures[len(existing_fixtures):] if f['model'] == 'crud.board']
    print(f"\n📈 새로 추가된 게시글 통계:")
    for category, _ in dummy_data.items():
        count = sum(1 for fixture in new_boards if fixture['fields']['category'] == category)
        category_name = dict(Board.CATEGORY_CHOICES)[category]
        print(f"  📊 {category_name}: {count}개")
    
    # 전체 게시글 통계
    all_boards = [f for f in fixtures if f['model'] == 'crud.board']
    print(f"\n📊 전체 게시글 통계:")
    for category, _ in dummy_data.items():
        count = sum(1 for fixture in all_boards if fixture['fields']['category'] == category)
        category_name = dict(Board.CATEGORY_CHOICES)[category]
        print(f"  📊 {category_name}: {count}개")
    
    print(f"\n💡 사용법:")
    print(f"   python manage.py loaddata crud/fixtures/crud_fixtures.json")

if __name__ == '__main__':
    create_dummy_posts_json() 