import os
import tempfile
from unittest.mock import patch, MagicMock
from django.test import TestCase, override_settings
from django.core import mail
from django.contrib.auth import get_user_model
from finance.models import DepositProducts, DepositOptions, SavingProducts, SavingOptions, UserSubscription
from finance.utils import send_rate_update_email
from finance.signals import send_deposit_rate_update_email, send_saving_rate_update_email

User = get_user_model()


@override_settings(
    EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
    DEFAULT_FROM_EMAIL='test@rightnow.com'
)
class RateUpdateEmailTestCase(TestCase):
    """금리 변경 이메일 발송 테스트"""
    
    def setUp(self):
        """테스트 데이터 설정"""
        # 테스트 유저 생성
        self.user1 = User.objects.create_user(
            username='testuser1',
            email='user1@test.com',
            password='testpass123'
        )
        self.user2 = User.objects.create_user(
            username='testuser2',
            email='user2@test.com',
            password='testpass123'
        )
        self.user_no_email = User.objects.create_user(
            username='no_email_user',
            email='',
            password='testpass123'
        )
        
        # 테스트 예금 상품 생성
        self.deposit_product = DepositProducts.objects.create(
            fin_prdt_cd='TEST_DEPOSIT_001',
            kor_co_nm='테스트은행',
            fin_prdt_nm='테스트예금상품',
            etc_note='테스트용 예금',
            join_deny=1,
            join_member='개인',
            join_way='인터넷',
            spcl_cnd='특별조건 없음'
        )
        
        # 테스트 예금 옵션 생성
        self.deposit_option = DepositOptions.objects.create(
            product=self.deposit_product,
            fin_prdt_cd='TEST_DEPOSIT_001',
            intr_rate_type_nm='단리',
            intr_rate=2.5,
            intr_rate2=3.0,
            save_trm=12
        )
        
        # 테스트 적금 상품 생성
        self.saving_product = SavingProducts.objects.create(
            fin_prdt_cd='TEST_SAVING_001',
            kor_co_nm='테스트은행',
            fin_prdt_nm='테스트적금상품',
            etc_note='테스트용 적금',
            join_deny=1,
            join_member='개인',
            join_way='인터넷',
            spcl_cnd='특별조건 없음',
            mtrt_int='만기후 이자'
        )
        
        # 테스트 적금 옵션 생성
        self.saving_option = SavingOptions.objects.create(
            product=self.saving_product,
            fin_prdt_cd='TEST_SAVING_001',
            intr_rate_type_nm='단리',
            intr_rate=2.8,
            intr_rate2=3.2,
            save_trm=12,
            rsrv_type_nm='자유적립식'
        )
        
        # 사용자 가입 정보 생성
        self.subscription1 = UserSubscription.objects.create(
            user=self.user1,
            product_type='deposit',
            product_code='TEST_DEPOSIT_001',
            product_name='테스트예금상품',
            bank_name='테스트은행',
            interest_rate=2.5,
            max_interest_rate=3.0,
            save_term=12
        )
        
        self.subscription2 = UserSubscription.objects.create(
            user=self.user2,
            product_type='deposit',
            product_code='TEST_DEPOSIT_001',
            product_name='테스트예금상품',
            bank_name='테스트은행',
            interest_rate=2.5,
            max_interest_rate=3.0,
            save_term=12
        )
        
        self.subscription_no_email = UserSubscription.objects.create(
            user=self.user_no_email,
            product_type='deposit',
            product_code='TEST_DEPOSIT_001',
            product_name='테스트예금상품',
            bank_name='테스트은행',
            interest_rate=2.5,
            max_interest_rate=3.0,
            save_term=12
        )
        
        # 이메일 초기화
        mail.outbox = []
    
    def test_send_rate_update_email_basic(self):
        """기본 이메일 발송 테스트"""
        # 금리 변경 이메일 발송
        send_rate_update_email(
            product=self.deposit_product,
            option=self.deposit_option,
            old_rate=2.5,
            new_rate=3.0
        )
        
        # 이메일이 발송되었는지 확인 (이메일 있는 유저 2명)
        self.assertEqual(len(mail.outbox), 2)
        
                        # 이메일 내용 확인 (순서는 상관없음)        emails = mail.outbox        email_recipients = [email.to[0] for email in emails]        self.assertIn('user1@test.com', email_recipients)        self.assertIn('user2@test.com', email_recipients)                # 첫 번째 이메일 확인        email = emails[0]        self.assertIn('[Right Now]', email.subject)        self.assertIn('테스트예금상품', email.subject)        self.assertIn('금리 변경 알림', email.subject)        self.assertIn('2.5%', email.body)        self.assertIn('3.0%', email.body)                # HTML 대안 확인        self.assertEqual(len(email.alternatives), 1)        html_content = email.alternatives[0][0]        self.assertIn('2.5%', html_content)        self.assertIn('3.0%', html_content)
    
    def test_send_rate_update_email_no_subscribers(self):
        """가입자가 없는 상품의 이메일 발송 테스트"""
        # 가입자가 없는 새 상품 생성
        new_product = DepositProducts.objects.create(
            fin_prdt_cd='TEST_DEPOSIT_002',
            kor_co_nm='테스트은행2',
            fin_prdt_nm='테스트예금상품2',
            etc_note='테스트용 예금2',
            join_deny=1,
            join_member='개인',
            join_way='인터넷',
            spcl_cnd='특별조건 없음'
        )
        
        new_option = DepositOptions.objects.create(
            product=new_product,
            fin_prdt_cd='TEST_DEPOSIT_002',
            intr_rate_type_nm='단리',
            intr_rate=2.0,
            intr_rate2=2.5,
            save_trm=12
        )
        
        # 이메일 발송
        send_rate_update_email(
            product=new_product,
            option=new_option,
            old_rate=2.0,
            new_rate=2.8
        )
        
        # 이메일이 발송되지 않았는지 확인
        self.assertEqual(len(mail.outbox), 0)
    
    def test_send_rate_update_email_users_without_email(self):
        """이메일이 없는 유저가 포함된 경우 테스트"""
        # 이메일 발송 (이메일 없는 유저 포함)
        with patch('finance.utils.logger') as mock_logger:
            send_rate_update_email(
                product=self.deposit_product,
                option=self.deposit_option,
                old_rate=2.5,
                new_rate=3.0
            )
            
            # 경고 로그가 기록되었는지 확인
            mock_logger.warning.assert_called()
        
        # 이메일 있는 유저들에게만 발송되었는지 확인
        self.assertEqual(len(mail.outbox), 2)
    
    def test_deposit_signal_rate_change(self):
        """예금 시그널을 통한 금리 변경 감지 테스트"""
        # 기존 옵션 금리 변경
        self.deposit_option.intr_rate = 3.0
        self.deposit_option.save()
        
        # 이메일이 발송되었는지 확인
        self.assertEqual(len(mail.outbox), 2)
        
        # 이메일 내용 확인
        email = mail.outbox[0]
        self.assertIn('금리 변경 알림', email.subject)
        self.assertIn('2.5%', email.body)  # 이전 금리
        self.assertIn('3.0%', email.body)  # 새 금리
        
        # 가입 정보가 업데이트되었는지 확인
        self.subscription1.refresh_from_db()
        self.assertEqual(self.subscription1.interest_rate, 3.0)
    
    def test_saving_signal_rate_change(self):
        """적금 시그널을 통한 금리 변경 감지 테스트"""
        # 적금 가입 정보 생성
        saving_subscription = UserSubscription.objects.create(
            user=self.user1,
            product_type='saving',
            product_code='TEST_SAVING_001',
            product_name='테스트적금상품',
            bank_name='테스트은행',
            interest_rate=2.8,
            max_interest_rate=3.2,
            save_term=12
        )
        
        # 메일박스 초기화
        mail.outbox = []
        
        # 적금 옵션 최고 금리 변경
        self.saving_option.intr_rate2 = 3.5
        self.saving_option.save()
        
        # 이메일이 발송되었는지 확인
        self.assertEqual(len(mail.outbox), 1)
        
        # 이메일 내용 확인
        email = mail.outbox[0]
        self.assertIn('테스트적금상품', email.subject)
        self.assertIn('3.2%', email.body)  # 이전 금리
        self.assertIn('3.5%', email.body)  # 새 금리
        
        # 가입 정보가 업데이트되었는지 확인
        saving_subscription.refresh_from_db()
        self.assertEqual(saving_subscription.max_interest_rate, 3.5)
    
    def test_signal_no_rate_change(self):
        """금리 변경이 없는 경우 시그널 테스트"""
        # 금리가 아닌 다른 필드 변경
        self.deposit_option.intr_rate_type_nm = '복리'
        self.deposit_option.save()
        
        # 이메일이 발송되지 않았는지 확인
        self.assertEqual(len(mail.outbox), 0)
    
    def test_rate_update_with_email_send_failure(self):
        """이메일 발송 실패 시 테스트"""
        with patch('finance.utils.EmailMultiAlternatives.send') as mock_send:
            mock_send.side_effect = Exception("이메일 발송 실패")
            
            with patch('finance.utils.logger') as mock_logger:
                send_rate_update_email(
                    product=self.deposit_product,
                    option=self.deposit_option,
                    old_rate=2.5,
                    new_rate=3.0
                )
                
                # 에러 로그가 기록되었는지 확인
                mock_logger.error.assert_called()
    
    def test_subscription_update_after_email_sent(self):
        """이메일 발송 후 가입 정보 업데이트 테스트"""
        # 금리 변경 이메일 발송
        send_rate_update_email(
            product=self.deposit_product,
            option=self.deposit_option,
            old_rate=2.5,
            new_rate=3.5
        )
        
        # 가입 정보가 새 금리로 업데이트되었는지 확인
        self.subscription1.refresh_from_db()
        self.subscription2.refresh_from_db()
        
        self.assertEqual(self.subscription1.interest_rate, self.deposit_option.intr_rate)
        self.assertEqual(self.subscription1.max_interest_rate, self.deposit_option.intr_rate2)
        self.assertEqual(self.subscription2.interest_rate, self.deposit_option.intr_rate)
        self.assertEqual(self.subscription2.max_interest_rate, self.deposit_option.intr_rate2)
    
    def test_different_save_term_no_email(self):
        """다른 저축기간 상품 변경 시 이메일 미발송 테스트"""
        # 24개월 옵션 생성
        option_24m = DepositOptions.objects.create(
            product=self.deposit_product,
            fin_prdt_cd='TEST_DEPOSIT_001',
            intr_rate_type_nm='단리',
            intr_rate=2.7,
            intr_rate2=3.2,
            save_trm=24
        )
        
        # 24개월 옵션의 금리 변경 (12개월 가입자들에게는 영향 없음)
        send_rate_update_email(
            product=self.deposit_product,
            option=option_24m,
            old_rate=2.7,
            new_rate=3.0
        )
        
        # 이메일이 발송되지 않았는지 확인 (가입자는 12개월 상품이므로)
        self.assertEqual(len(mail.outbox), 0)
    
    def tearDown(self):
        """테스트 후 정리"""
        mail.outbox = []


class RateUpdateEmailIntegrationTestCase(TestCase):
    """금리 변경 이메일 통합 테스트"""
    
    def setUp(self):
        """통합 테스트 데이터 설정"""
        self.user = User.objects.create_user(
            username='integration_user',
            email='integration@test.com',
            password='testpass123'
        )
        
        self.product = DepositProducts.objects.create(
            fin_prdt_cd='INTEGRATION_001',
            kor_co_nm='통합테스트은행',
            fin_prdt_nm='통합테스트상품',
            etc_note='통합 테스트용',
            join_deny=1,
            join_member='개인',
            join_way='인터넷',
            spcl_cnd='없음'
        )
        
        self.option = DepositOptions.objects.create(
            product=self.product,
            fin_prdt_cd='INTEGRATION_001',
            intr_rate_type_nm='단리',
            intr_rate=2.0,
            intr_rate2=2.5,
            save_trm=12
        )
        
        self.subscription = UserSubscription.objects.create(
            user=self.user,
            product_type='deposit',
            product_code='INTEGRATION_001',
            product_name='통합테스트상품',
            bank_name='통합테스트은행',
            interest_rate=2.0,
            max_interest_rate=2.5,
            save_term=12
        )
        
        mail.outbox = []
    
    @override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
    def test_full_rate_update_workflow(self):
        """전체 금리 변경 워크플로우 테스트"""
        # 1. 관리자가 금리 변경
        self.option.intr_rate = 2.3
        self.option.intr_rate2 = 2.8
        self.option.save()
        
        # 2. 이메일 발송 확인
        self.assertEqual(len(mail.outbox), 2)  # 기본금리 + 최고금리 변경
        
        # 3. 가입 정보 업데이트 확인
        self.subscription.refresh_from_db()
        self.assertEqual(self.subscription.interest_rate, 2.3)
        self.assertEqual(self.subscription.max_interest_rate, 2.8)
        
        # 4. 이메일 내용 검증
        basic_rate_email = mail.outbox[0]
        max_rate_email = mail.outbox[1]
        
        # 기본금리 변경 이메일
        self.assertIn('2.0%', basic_rate_email.body)
        self.assertIn('2.3%', basic_rate_email.body)
        
        # 최고금리 변경 이메일
        self.assertIn('2.5%', max_rate_email.body)
        self.assertIn('2.8%', max_rate_email.body)
    
    def tearDown(self):
        """통합 테스트 후 정리"""
        mail.outbox = [] 