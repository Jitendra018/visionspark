"""Command line interface for the persistent SQLite inventory."""
import argparse
from contextlib import closing
from repository import (connect, create_product, delete_product, initialize,
                        list_products, sales_report, seed, sell, update_product)


def main():
    parser = argparse.ArgumentParser(description="Local SQLite inventory")
    parser.add_argument("--db", default="inventory.db", help="SQLite database path")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("seed", help="add five sample products if empty")
    commands.add_parser("list", help="list active products")
    add = commands.add_parser("add", help="create a product")
    add.add_argument("sku"); add.add_argument("name")
    add.add_argument("stock", type=int, nargs="?", default=0)
    update = commands.add_parser("update", help="update product details")
    update.add_argument("id", type=int); update.add_argument("--sku"); update.add_argument("--name")
    remove = commands.add_parser("delete", help="soft-delete a product")
    remove.add_argument("id", type=int)
    sale = commands.add_parser("sell", help="sell units and record a movement")
    sale.add_argument("id", type=int); sale.add_argument("quantity", type=int)
    commands.add_parser("report", help="show total units sold by product")
    args = parser.parse_args()
    initialize(args.db)
    with closing(connect(args.db)) as conn:
        if args.command == "seed":
            seed(conn); print("Sample data ready.")
        elif args.command == "list":
            for row in list_products(conn):
                print(f"{row['id']}\t{row['sku']}\t{row['name']}\tstock={row['stock']}")
        elif args.command == "add":
            print(f"Created product ID {create_product(conn, args.sku, args.name, args.stock)}")
        elif args.command == "update":
            update_product(conn, args.id, sku=args.sku, name=args.name); print("Product updated.")
        elif args.command == "delete":
            delete_product(conn, args.id); print("Product marked inactive.")
        elif args.command == "sell":
            sell(conn, args.id, args.quantity); print("Sale recorded.")
        elif args.command == "report":
            for row in sales_report(conn):
                print(f"{row['sku']}\t{row['name']}\tsold={row['quantity_sold']}")


if __name__ == "__main__":
    main()
