from django.db import models
from django.conf import settings

class Stock(models.Model):
    """주식 기본 정보"""
    code = models.CharField("종목 코드", max_length=50, unique=True)
    name = models.CharField("종목명", max_length=255)
    exchange = models.CharField("거래소", max_length=100)
    sector = models.CharField("섹터", max_length=100)

    class Meta:
        verbose_name = "주식"
        verbose_name_plural = "주식 목록"

    def __str__(self):
        return f"{self.name} ({self.code})"


class StockRecommendation(models.Model):
    """추천 매수가·매도가 정보"""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="stock_recommendations",
        verbose_name="회원"
    )
    stock = models.ForeignKey(
        Stock,
        on_delete=models.CASCADE,
        related_name="recommendations",
        verbose_name="주식"
    )
    recommended_buy_price = models.DecimalField("추천 매수가", max_digits=10, decimal_places=2)
    recommended_sell_price = models.DecimalField("추천 매도가", max_digits=10, decimal_places=2)
    recommended_at = models.DateTimeField("추천 시각", auto_now_add=True)

    class Meta:
        verbose_name = "주식 추천"
        verbose_name_plural = "주식 추천 목록"

    def __str__(self):
        return f"{self.user.username} → {self.stock.code}"
