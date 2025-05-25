from django.core.management.base import BaseCommand
from stock_recommendations.services import StockDataService


class Command(BaseCommand):
    help = 'Sync KRX stock symbols from Finnhub API'

    def handle(self, *args, **options):
        self.stdout.write('Starting KRX symbols synchronization...')
        
        try:
            service = StockDataService()
            created_count = service.sync_krx_symbols()
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'Successfully synced {created_count} new KRX symbols'
                )
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error syncing KRX symbols: {e}')
            ) 