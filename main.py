#!/usr/bin/env python3
"""
Uniqlo Price Tracker
Track prices of Uniqlo products and get notified when prices drop
"""

import argparse
import schedule
import time
from tracker import PriceTracker
import config


def main():
    parser = argparse.ArgumentParser(
        description='Uniqlo Price Tracker - Track Uniqlo product prices and get notified of price drops'
    )

    subparsers = parser.add_subparsers(dest='command', help='Commands')

    # Add product command
    add_parser = subparsers.add_parser('add', help='Add a product to track')
    add_parser.add_argument('url', help='Uniqlo product URL')

    # Check command
    check_parser = subparsers.add_parser('check', help='Check prices for all tracked products')

    # List command
    list_parser = subparsers.add_parser('list', help='List all tracked products')

    # History command
    history_parser = subparsers.add_parser('history', help='Show price history for a product')
    history_parser.add_argument('product_id', type=int, help='Product ID')

    # Remove command
    remove_parser = subparsers.add_parser('remove', help='Stop tracking a product')
    remove_parser.add_argument('product_id', type=int, help='Product ID to remove')

    # Monitor command (continuous)
    monitor_parser = subparsers.add_parser('monitor', help='Continuously monitor prices (runs in background)')
    monitor_parser.add_argument(
        '--interval',
        type=int,
        default=config.CHECK_INTERVAL_HOURS,
        help=f'Check interval in hours (default: {config.CHECK_INTERVAL_HOURS})'
    )

    args = parser.parse_args()

    tracker = PriceTracker()

    if args.command == 'add':
        tracker.add_product(args.url)

    elif args.command == 'check':
        tracker.check_all_products()

    elif args.command == 'list':
        tracker.list_products()

    elif args.command == 'history':
        tracker.get_price_history(args.product_id)

    elif args.command == 'remove':
        tracker.remove_product(args.product_id)

    elif args.command == 'monitor':
        print(f"🚀 Starting price monitoring (checking every {args.interval} hour(s))")
        print("Press Ctrl+C to stop\n")

        # Schedule regular checks
        schedule.every(args.interval).hours.do(tracker.check_all_products)

        # Run immediately on start
        tracker.check_all_products()

        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # Check every minute if scheduled task should run
        except KeyboardInterrupt:
            print("\n\n👋 Monitoring stopped")

    else:
        parser.print_help()


if __name__ == '__main__':
    main()
