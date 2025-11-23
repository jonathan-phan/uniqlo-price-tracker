import requests
from bs4 import BeautifulSoup
import re
import json
from typing import Optional, Dict
from urllib.parse import urlparse


class UniqloScraper:
    """Scraper for Uniqlo product pages"""

    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }

    def scrape_product(self, url: str) -> Optional[Dict]:
        """
        Scrape product information from a Uniqlo URL

        Returns:
            Dict with keys: name, price, currency, product_id, in_stock
        """
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            # Try to extract product data from JSON-LD
            product_data = self._extract_from_json_ld(soup)
            if product_data:
                return product_data

            # Fallback to parsing HTML
            return self._extract_from_html(soup, url)

        except Exception as e:
            print(f"Error scraping {url}: {str(e)}")
            return None

    def _extract_from_json_ld(self, soup: BeautifulSoup) -> Optional[Dict]:
        """Extract product data from JSON-LD structured data"""
        try:
            # Look for JSON-LD script tags
            scripts = soup.find_all('script', type='application/ld+json')

            for script in scripts:
                try:
                    data = json.loads(script.string)

                    # Handle both single objects and arrays
                    if isinstance(data, list):
                        data = next((item for item in data if item.get('@type') == 'Product'), None)

                    if data and data.get('@type') == 'Product':
                        price_info = data.get('offers', {})

                        return {
                            'name': data.get('name', ''),
                            'price': float(price_info.get('price', 0)),
                            'currency': price_info.get('priceCurrency', 'USD'),
                            'product_id': data.get('sku', ''),
                            'in_stock': price_info.get('availability', '').endswith('InStock')
                        }
                except (json.JSONDecodeError, ValueError):
                    continue

        except Exception:
            pass

        return None

    def _extract_from_html(self, soup: BeautifulSoup, url: str) -> Optional[Dict]:
        """Extract product data from HTML elements"""
        try:
            product_data = {
                'name': '',
                'price': 0.0,
                'currency': 'USD',
                'product_id': '',
                'in_stock': True
            }

            # Extract product name
            name_selectors = [
                'h1.product-title',
                'h1[class*="product"]',
                '.product-name',
                'h1'
            ]
            for selector in name_selectors:
                name_elem = soup.select_one(selector)
                if name_elem:
                    product_data['name'] = name_elem.text.strip()
                    break

            # Extract price
            price_selectors = [
                '.price-sales',
                '.product-price',
                '[class*="price"]',
                'span[data-test*="price"]'
            ]
            for selector in price_selectors:
                price_elem = soup.select_one(selector)
                if price_elem:
                    price_text = price_elem.text.strip()
                    # Extract numeric price
                    price_match = re.search(r'[\d,]+\.?\d*', price_text)
                    if price_match:
                        product_data['price'] = float(price_match.group().replace(',', ''))
                        # Detect currency
                        if '$' in price_text:
                            product_data['currency'] = 'USD'
                        elif '€' in price_text:
                            product_data['currency'] = 'EUR'
                        elif '£' in price_text:
                            product_data['currency'] = 'GBP'
                        break

            # Extract product ID from URL
            url_match = re.search(r'/(\d+)\.html', url)
            if url_match:
                product_data['product_id'] = url_match.group(1)

            # Check stock status
            out_of_stock_indicators = soup.find_all(string=re.compile(r'out of stock|sold out|not available', re.IGNORECASE))
            product_data['in_stock'] = len(out_of_stock_indicators) == 0

            return product_data if product_data['price'] > 0 else None

        except Exception as e:
            print(f"Error extracting from HTML: {str(e)}")
            return None

    def validate_url(self, url: str) -> bool:
        """Check if URL is a valid Uniqlo product URL"""
        try:
            parsed = urlparse(url)
            return 'uniqlo.com' in parsed.netloc.lower()
        except:
            return False
