<template>
  <footer class="footer">
    <div class="footer-content">

      <!-- 회사 정보 섹션 -->
      <div class="company-info">
        <div class="company-name">Right Now(주)</div>
        <div class="company-details">
          <span>사업자 등록번호 : 123-45-67890</span>
          <span class="separator">ㅣ</span>
          <span>팀장 : <a href="https://github.com/baekjs0123" target="_blank" class="team-link">백종석</a></span>
          <span class="separator">ㅣ</span>
          <span>팀원 : <a href="https://github.com/joonk2" target="_blank" class="team-link">고준환</a></span>
        </div>
        <div class="company-address">
          주소 : 46754 부산 강서구 녹산산업중로 333(삼성청년SW아카데미 부울경캠퍼스)
        </div>
      </div>

      <!-- 면책 조항 -->
      <div class="disclaimer">
        Right Now Finance에서 제공하는 투자 정보는 고객의 투자 판단을 위한 단순 참고용일 뿐, 
        투자 제안 및 권유, 종목 추천을 위해 작성된 것이 아닙니다.
      </div>

      <!-- 저작권 정보 -->
      <div class="copyright">
        © 2025 Right Now. All rights reserved.
      </div>
    </div>
  </footer>
</template>

<script>
export default {
  name: 'Footer'
}
</script>

<style scoped>
:root {
  --hue1: 240;
  --hue2: 200;
  --primary: #6366f1;
  --primary-dark: #4f46e5;
  --secondary: #06b6d4;
  --accent: #a855f7;
  --dark-bg: #111827;
  --darker-bg: #030712;
  --text-primary: #f3f4f6;
  --text-secondary: #9ca3af;
}

.footer {
  background-color: var(--darker-bg, #030712);
  background-image: radial-gradient(
    circle at 50% 50%, 
    rgba(99, 102, 241, 0.08), 
    rgba(17, 24, 39, 0.95)
  );
  border-top: 1px solid rgba(99, 102, 241, 0.2);
  padding: 40px 0 20px;
  margin-top: auto;
  color: var(--text-secondary, #9ca3af);
  font-size: 12px;
  line-height: 1.5;
}

.footer-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.footer-links {
  margin-bottom: 20px;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}

.footer-link {
  color: var(--text-secondary, #9ca3af);
  text-decoration: none;
  transition: color 0.2s;
}

.footer-link:hover {
  color: var(--primary, #6366f1);
  text-decoration: underline;
}

.separator {
  color: rgba(156, 163, 175, 0.5);
  margin: 0 4px;
}

.company-info {
  margin-bottom: 15px;
}

.company-name {
  font-weight: bold;
  color: var(--text-primary, #f3f4f6);
  margin-bottom: 8px;
  font-size: 14px;
}

.company-details {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  margin-bottom: 5px;
}

.company-address {
  margin-bottom: 10px;
}

.disclaimer {
  background-color: rgba(99, 102, 241, 0.1);
  border: 1px solid rgba(99, 102, 241, 0.3);
  border-radius: 4px;
  padding: 12px;
  margin-bottom: 15px;
  color: var(--text-primary, #f3f4f6);
  font-size: 11px;
  line-height: 1.4;
}

.copyright {
  text-align: center;
  font-size: 11px;
  color: var(--text-secondary, #9ca3af);
  border-top: 1px solid rgba(99, 102, 241, 0.2);
  padding-top: 15px;
}

/* 팀 링크 스타일 */
.team-link {
  color: var(--primary, #6366f1);
  text-decoration: none;
  font-weight: bold;
  transition: color 0.2s;
}

.team-link:hover {
  color: var(--secondary, #06b6d4);
  text-decoration: underline;
}

/* 반응형 디자인 */
@media (max-width: 768px) {
  .footer-links {
    flex-direction: column;
    align-items: flex-start;
  }
  
  .footer-link {
    display: block;
    margin-bottom: 5px;
  }
  
  .separator {
    display: none;
  }
  
  .company-details {
    flex-direction: column;
    align-items: flex-start;
  }
  
  .company-details .separator {
    display: none;
  }
}
</style> 