# Uniqlo Price Tracker

A Python-based price tracking tool for Uniqlo products. Track prices, get notified of price drops, and monitor product availability.

## Features

- 📊 Track multiple Uniqlo products simultaneously
- 💰 Get notified when prices drop
- 📉 View price history for each product
- 📧 Email notifications (optional)
- 🔄 Automatic monitoring with customizable check intervals
- 💾 SQLite database for price history storage
- 🌍 Support for multiple Uniqlo regions (US, UK, EU, etc.)

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/uniqlo-price-tracker.git
cd uniqlo-price-tracker
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure settings (optional):
```bash
cp .env.example .env
# Edit .env with your preferences
```

## Quick Start

### Add a product to track

```bash
python main.py add "https://www.uniqlo.com/us/en/products/E12345-000"
```

### Check prices for all tracked products

```bash
python main.py check
```

### List all tracked products

```bash
python main.py list
```

### View price history

```bash
python main.py history <product_id>
```

### Remove a product from tracking

```bash
python main.py remove <product_id>
```

### Start continuous monitoring

```bash
python main.py monitor --interval 6
```

This will check prices every 6 hours. Press Ctrl+C to stop.

## Commands

| Command | Description | Example |
|---------|-------------|---------|
| `add <url>` | Add a Uniqlo product URL to track | `python main.py add "https://www.uniqlo.com/..."` |
| `check` | Check current prices for all products | `python main.py check` |
| `list` | Display all tracked products | `python main.py list` |
| `history <id>` | Show price history for a product | `python main.py history 1` |
| `remove <id>` | Stop tracking a product | `python main.py remove 1` |
| `monitor` | Continuously monitor prices | `python main.py monitor --interval 6` |

## Configuration

Create a `.env` file based on `.env.example`:

```env
# Email notifications (optional)
EMAIL_ENABLED=false
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
EMAIL_SENDER=your-email@gmail.com
EMAIL_PASSWORD=your-app-password
EMAIL_RECEIVER=receiver@gmail.com

# Tracking settings
CHECK_INTERVAL_HOURS=6
PRICE_DROP_THRESHOLD_PERCENT=5
```

### Email Notifications

To enable email notifications:

1. Set `EMAIL_ENABLED=true` in your `.env` file
2. Configure your SMTP settings
3. For Gmail, you'll need to:
   - Enable 2-factor authentication
   - Generate an app password at https://myaccount.google.com/apppasswords
   - Use the app password in `EMAIL_PASSWORD`

## How It Works

1. **Scraping**: The tool fetches product pages from Uniqlo and extracts:
   - Product name
   - Current price
   - Currency
   - Stock availability

2. **Storage**: All data is stored in a local SQLite database (`price_tracker.db`)

3. **Notifications**: When a price drop is detected (above the threshold), you'll receive:
   - Console notification (always)
   - Email notification (if enabled)

4. **Monitoring**: In monitor mode, the tool checks prices at regular intervals and alerts you to any changes

## Database Structure

The tool creates three tables:

- `products`: Stores product information and URLs
- `price_history`: Records all price checks with timestamps
- `notifications`: Logs all sent notifications

## Examples

### Track a specific item

```bash
# Add a product
python main.py add "https://www.uniqlo.com/us/en/products/E461174-000"

# Check it immediately
python main.py check
```

### Set up continuous monitoring

```bash
# Monitor every 3 hours
python main.py monitor --interval 3
```

### View price trends

```bash
# List products to get IDs
python main.py list

# View history for product ID 1
python main.py history 1
```

## Supported Uniqlo Regions

The tracker works with Uniqlo websites from various regions:
- United States (uniqlo.com/us)
- United Kingdom (uniqlo.com/uk)
- Europe (uniqlo.com/eu)
- And other regional sites

## Limitations

- Requires active internet connection
- Relies on Uniqlo's website structure (may break if they redesign)
- Rate limiting: Be respectful with check intervals (recommended: 3-6 hours minimum)

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Disclaimer

This tool is for personal use only. Please respect Uniqlo's terms of service and avoid excessive requests. The author is not responsible for any misuse of this tool.

## Troubleshooting

### "Failed to scrape product data"

- Verify the URL is a valid Uniqlo product page
- Check your internet connection
- The product page structure may have changed

### Email notifications not working

- Verify your SMTP settings
- For Gmail, ensure you're using an app password, not your regular password
- Check that `EMAIL_ENABLED=true` in your `.env` file

### Database errors

- Delete `price_tracker.db` to start fresh (you'll lose history)
- Make sure you have write permissions in the directory

## Future Enhancements

- [ ] Web dashboard for viewing price trends
- [ ] Support for other retailers
- [ ] Telegram/Discord notifications
- [ ] Price prediction using historical data
- [ ] Export price history to CSV
- [ ] Docker container support

## Support

If you encounter any issues or have questions, please open an issue on GitHub.
