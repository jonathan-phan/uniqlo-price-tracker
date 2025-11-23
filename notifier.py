import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import config


class Notifier:
    """Handle notifications for price changes"""

    def __init__(self):
        self.email_enabled = config.EMAIL_ENABLED

    def send_notification(self, product_name: str, old_price: float, new_price: float, currency: str, url: str):
        """Send notification about price change"""
        price_drop = old_price - new_price
        price_drop_percent = (price_drop / old_price) * 100

        message = self._format_message(product_name, old_price, new_price, price_drop_percent, currency, url)

        # Console notification (always)
        print("\n" + "="*60)
        print("🔔 PRICE DROP ALERT!")
        print("="*60)
        print(message)
        print("="*60 + "\n")

        # Email notification (if enabled)
        if self.email_enabled:
            self._send_email(product_name, message)

    def notify_out_of_stock(self, product_name: str, url: str):
        """Notify when product goes out of stock"""
        message = f"Product '{product_name}' is now OUT OF STOCK\nURL: {url}"

        print("\n" + "="*60)
        print("⚠️  OUT OF STOCK ALERT!")
        print("="*60)
        print(message)
        print("="*60 + "\n")

        if self.email_enabled:
            self._send_email(f"Out of Stock: {product_name}", message)

    def notify_back_in_stock(self, product_name: str, url: str):
        """Notify when product is back in stock"""
        message = f"Product '{product_name}' is BACK IN STOCK!\nURL: {url}"

        print("\n" + "="*60)
        print("✅ BACK IN STOCK!")
        print("="*60)
        print(message)
        print("="*60 + "\n")

        if self.email_enabled:
            self._send_email(f"Back in Stock: {product_name}", message)

    def _format_message(self, product_name: str, old_price: float, new_price: float,
                       price_drop_percent: float, currency: str, url: str) -> str:
        """Format the notification message"""
        return f"""
Product: {product_name}
Old Price: {currency} {old_price:.2f}
New Price: {currency} {new_price:.2f}
Discount: {currency} {old_price - new_price:.2f} ({price_drop_percent:.1f}% OFF)
URL: {url}
Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""

    def _send_email(self, subject: str, body: str):
        """Send email notification"""
        try:
            msg = MIMEMultipart()
            msg['From'] = config.EMAIL_SENDER
            msg['To'] = config.EMAIL_RECEIVER
            msg['Subject'] = f"Uniqlo Price Tracker: {subject}"

            msg.attach(MIMEText(body, 'plain'))

            server = smtplib.SMTP(config.SMTP_SERVER, config.SMTP_PORT)
            server.starttls()
            server.login(config.EMAIL_SENDER, config.EMAIL_PASSWORD)
            server.send_message(msg)
            server.quit()

            print(f"✉️  Email sent successfully to {config.EMAIL_RECEIVER}")

        except Exception as e:
            print(f"❌ Failed to send email: {str(e)}")
