from database import Database
from scraper import UniqloScraper
from notifier import Notifier
import config
from typing import List, Tuple


class PriceTracker:
    """Main price tracking service"""

    def __init__(self):
        self.db = Database()
        self.scraper = UniqloScraper()
        self.notifier = Notifier()

    def add_product(self, url: str) -> bool:
        """Add a product to track"""
        if not self.scraper.validate_url(url):
            print(f"❌ Invalid Uniqlo URL: {url}")
            return False

        print(f"🔍 Fetching product information from {url}...")

        product_data = self.scraper.scrape_product(url)

        if not product_data:
            print(f"❌ Failed to scrape product data from {url}")
            return False

        # Add product to database
        product_id = self.db.add_product(
            url=url,
            product_id=product_data['product_id'],
            name=product_data['name']
        )

        # Add initial price record
        self.db.add_price_record(
            product_id=product_id,
            price=product_data['price'],
            currency=product_data['currency'],
            in_stock=product_data['in_stock']
        )

        print(f"✅ Product added successfully!")
        print(f"   Name: {product_data['name']}")
        print(f"   Current Price: {product_data['currency']} {product_data['price']:.2f}")
        print(f"   In Stock: {'Yes' if product_data['in_stock'] else 'No'}")

        return True

    def check_all_products(self):
        """Check prices for all active products"""
        products = self.db.get_all_active_products()

        if not products:
            print("ℹ️  No products to track. Add some products first!")
            return

        print(f"\n🔄 Checking {len(products)} product(s)...\n")

        for product in products:
            product_id, url, sku, name = product
            self._check_product(product_id, url, name)

    def _check_product(self, product_id: int, url: str, name: str):
        """Check price for a single product"""
        print(f"📦 Checking: {name}")

        # Get current price data
        product_data = self.scraper.scrape_product(url)

        if not product_data:
            print(f"   ⚠️  Failed to fetch data")
            return

        current_price = product_data['price']
        current_stock = product_data['in_stock']
        currency = product_data['currency']

        # Get last known price
        last_record = self.db.get_latest_price(product_id)

        if last_record:
            last_price, last_currency, last_stock, _ = last_record

            # Check for price change
            if current_price != last_price:
                price_diff = last_price - current_price
                price_diff_percent = (price_diff / last_price) * 100

                if price_diff > 0:  # Price dropped
                    print(f"   📉 Price dropped: {currency} {last_price:.2f} → {currency} {current_price:.2f} ({price_diff_percent:.1f}% off)")

                    # Send notification if drop is significant
                    if abs(price_diff_percent) >= config.PRICE_DROP_THRESHOLD_PERCENT:
                        self.notifier.send_notification(name, last_price, current_price, currency, url)
                        self.db.add_notification(product_id, f"Price dropped by {price_diff_percent:.1f}%", "price_drop")
                else:  # Price increased
                    print(f"   📈 Price increased: {currency} {last_price:.2f} → {currency} {current_price:.2f}")

                # Record new price
                self.db.add_price_record(product_id, current_price, currency, current_stock)

            # Check for stock status change
            if current_stock != last_stock:
                if current_stock:
                    print(f"   ✅ Back in stock!")
                    self.notifier.notify_back_in_stock(name, url)
                    self.db.add_notification(product_id, "Back in stock", "stock_available")
                else:
                    print(f"   ❌ Out of stock")
                    self.notifier.notify_out_of_stock(name, url)
                    self.db.add_notification(product_id, "Out of stock", "stock_unavailable")

                # Record stock change
                self.db.add_price_record(product_id, current_price, currency, current_stock)

            if current_price == last_price and current_stock == last_stock:
                print(f"   ✓ No changes (Price: {currency} {current_price:.2f})")

        else:
            # First time checking this product
            self.db.add_price_record(product_id, current_price, currency, current_stock)
            print(f"   ✓ Initial price recorded: {currency} {current_price:.2f}")

        print()

    def list_products(self):
        """List all tracked products"""
        products = self.db.get_all_active_products()

        if not products:
            print("ℹ️  No products being tracked.")
            return

        print(f"\n📋 Tracked Products ({len(products)}):\n")
        print("="*80)

        for product in products:
            product_id, url, sku, name = product
            last_record = self.db.get_latest_price(product_id)

            print(f"ID: {product_id}")
            print(f"Name: {name or 'Unknown'}")
            print(f"URL: {url}")

            if last_record:
                price, currency, in_stock, checked_date = last_record
                print(f"Last Price: {currency} {price:.2f}")
                print(f"In Stock: {'Yes' if in_stock else 'No'}")
                print(f"Last Checked: {checked_date}")

            print("-"*80)

    def get_price_history(self, product_id: int):
        """Display price history for a product"""
        history = self.db.get_price_history(product_id)

        if not history:
            print(f"ℹ️  No price history found for product ID {product_id}")
            return

        print(f"\n📊 Price History for Product ID {product_id}:\n")
        print("="*80)

        for record in history:
            price, currency, in_stock, checked_date = record
            stock_status = "✓" if in_stock else "✗"
            print(f"{checked_date} | {currency} {price:.2f} | Stock: {stock_status}")

        print("="*80)

    def remove_product(self, product_id: int):
        """Stop tracking a product"""
        self.db.deactivate_product(product_id)
        print(f"✅ Product ID {product_id} removed from tracking")
