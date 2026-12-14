import argparse
import sys
from datetime import datetime, date

from orders import OrderDict, OrderStatusType, create_order
from storage import load, save
from utils.json_date import format_date, parse_date
from utils.validators import END_ORDERS_STATUS


def find_order(orders: list[OrderDict], order_id: str) -> OrderDict | None:
    for order in orders:
        if order["id"] == order_id:
            return order
    return None


def parse_tags(tags_str: str | None) -> set[str]:
    if not tags_str:
        return set()
    return set({t.strip() for t in tags_str.split(",") if t.strip()})


def is_overdue(due: date | None, status: OrderStatusType) -> bool:
    if not due or status.lower() in END_ORDERS_STATUS:
        return False
    try:
        # Ожидаем формат YYYY-MM-DD
        return due < datetime.now().date()
    except ValueError:
        return False


# --- Обработчики команд ---

def cmd_add(args: argparse.Namespace) -> None:
    orders = load()
    new_order = create_order(
        title=args.title,
        amount=args.amount,
        email=args.email,
        status="new",
        due=args.due,
        tags=parse_tags(args.tags),
    )
    orders.append(new_order)
    save(orders)
    print(f"Заказ добавлен. ID: {new_order['id']}")


def cmd_list(args: argparse.Namespace) -> None:
    orders = load()

    if args.overdue:
        orders = [o for o in orders if is_overdue(o.get("due"), o["status"])]

    if args.tag:
        orders = [o for o in orders if args.tag in o.get("tags", [])]

    if args.limit is not None:
        orders = orders[: args.limit]

    if not orders:
        print("Заказы не найдены.")
        return

    # Форматирование таблицы
    headers = ["ID", "TITLE", "AMOUNT", "STATUS", "DUE"]
    row_fmt = "{:<36} | {:<20} | {:>10} | {:<10} | {:<10}"

    print(row_fmt.format(*headers))
    print("-" * 98)
    for o in orders:
        title = (
            (o["title"][:17] + "...")
            if len(o["title"]) > 20
            else o["title"]
        )
        
        due_str = format_date(o["due"]) if o["due"] else "-"
        print(
            row_fmt.format(
                o["id"], title, f"{o['amount']:.2f}", o["status"], due_str
            )
        )


def cmd_remove(args: argparse.Namespace) -> None:
    orders = load()
    updated_orders = [o for o in orders if o["id"] != args.id]

    if len(orders) == len(updated_orders):
        print(f"Ошибка: заказ с ID {args.id} не найден.", file=sys.stderr)
        sys.exit(1)

    save(updated_orders)
    print(f"Заказ {args.id} удалён.")


def cmd_edit(args: argparse.Namespace) -> None:
    orders = load()
    order = find_order(orders, args.id)

    if not order:
        print(f"Ошибка: заказ с ID {args.id} не найден.", file=sys.stderr)
        sys.exit(1)

    if args.title is not None:
        order["title"] = args.title
    if args.amount is not None:
        order["amount"] = args.amount
    if args.email is not None:
        order["email"] = args.email
    if args.due is not None:
        order["due"] = args.due

    save(orders)
    print(f"Заказ {args.id} обновлён.")


def cmd_tags(args: argparse.Namespace) -> None:
    orders = load()
    order = find_order(orders, args.id)

    if not order:
        print(f"Ошибка: заказ с ID {args.id} не найден.", file=sys.stderr)
        sys.exit(1)

    current_tags = set(order.get("tags", []))

    if args.add:
        current_tags.update(parse_tags(args.add))
    if args.remove:
        current_tags.difference_update(parse_tags(args.remove))

    order["tags"] = set(current_tags)
    save(orders)
    print(f"Теги заказа {args.id}: {', '.join(order['tags']) or 'нет'}")


def cmd_status(args: argparse.Namespace) -> None:
    orders = load()
    order = find_order(orders, args.id)

    if not order:
        print(f"Ошибка: заказ с ID {args.id} не найден.", file=sys.stderr)
        sys.exit(1)

    order["status"] = args.new_status
    save(orders)
    print(f"Статус заказа {args.id} изменён на '{args.new_status}'.")


# --- Настройка парсера аргументов ---


def main() -> None:
    parser = argparse.ArgumentParser(
        description="CLI для управления заказами"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # list
    p_list = subparsers.add_parser("list", help="Вывести таблицу заказов")
    p_list.add_argument(
        "--overdue", action="store_true", help="Только просроченные заказы"
    )
    p_list.add_argument("--tag", type=str, help="Фильтр по тегу")
    p_list.add_argument(
        "--limit", type=int, help="Ограничить количество строк"
    )
    p_list.set_defaults(func=cmd_list)

    # add
    p_add = subparsers.add_parser("add", help="Добавить новый заказ")
    p_add.add_argument("--title", required=True, help="Название заказа")
    p_add.add_argument(
        "--amount", required=True, type=float, help="Сумма заказа"
    )
    p_add.add_argument("--email", required=True, help="Email клиента")
    p_add.add_argument("--due", type=parse_date, help="Срок выполнения (YYYY-MM-DD)")
    p_add.add_argument("--tags", help="Теги через запятую (a,b,c)")
    p_add.set_defaults(func=cmd_add)

    # remove
    p_remove = subparsers.add_parser("remove", help="Удалить заказ по ID")
    p_remove.add_argument("--id", required=True, help="id заказа")
    p_remove.set_defaults(func=cmd_remove)

    # edit
    p_edit = subparsers.add_parser("edit", help="Редактировать поля заказа")
    p_edit.add_argument("--id", required=True, help="id заказа")
    p_edit.add_argument("--title", help="Новое название")
    p_edit.add_argument("--amount", type=float, help="Новая сумма")
    p_edit.add_argument("--email", help="Новый email")
    p_edit.add_argument("--due", type=parse_date, help="Новый срок (YYYY-MM-DD)")
    p_edit.set_defaults(func=cmd_edit)

    # tags
    p_tags = subparsers.add_parser("tags", help="Управление тегами заказа")
    p_tags.add_argument("--id", required=True, help="id заказа")
    p_tags.add_argument("--add", help="Добавить теги (через запятую)")
    p_tags.add_argument("--remove", help="Удалить теги (через запятую)")
    p_tags.set_defaults(func=cmd_tags)

    # status
    p_status = subparsers.add_parser(
        "status", help="Изменить статус заказа"
    )
    p_status.add_argument("--id", required=True, help="id заказа")
    p_status.add_argument("new_status", help="Новый статус")
    p_status.set_defaults(func=cmd_status)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
