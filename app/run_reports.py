from tabulate import tabulate
from db import get_conn

def fetch_all(cur, sql, params=None):
    cur.execute(sql, params or ())
    cols = [d[0] for d in cur.description] if cur.description else []
    rows = cur.fetchall() if cur.description else []
    return cols, rows

def print_block(title: str):
    print("\n" + "=" * 80)
    print(title)
    print("=" * 80)

def print_table(title: str, cols, rows, limit=None):
    print_block(title)
    if limit is not None:
        rows = rows[:limit]
    if not cols:
        print("(немає даних)")
        return
    print(tabulate(rows, headers=cols, tablefmt="grid", stralign="center", numalign="center"))

def show_schema(cur, table_name: str):
    sql = """
    SELECT
      column_name,
      data_type,
      is_nullable,
      column_default
    FROM information_schema.columns
    WHERE table_schema = 'public' AND table_name = %s
    ORDER BY ordinal_position;
    """
    cols, rows = fetch_all(cur, sql, (table_name,))
    print_table(f"Структура таблиці: {table_name}", cols, rows)

def show_constraints(cur, table_name: str):
    sql = """
    SELECT
      tc.constraint_name,
      tc.constraint_type
    FROM information_schema.table_constraints tc
    WHERE tc.table_schema='public' AND tc.table_name=%s
    ORDER BY tc.constraint_type, tc.constraint_name;
    """
    cols, rows = fetch_all(cur, sql, (table_name,))
    print_table(f"Обмеження (constraints) таблиці: {table_name}", cols, rows)

def show_data(cur, table_name: str):
    cols, rows = fetch_all(cur, f"SELECT * FROM {table_name} ORDER BY 1;")
    print_table(f"Дані таблиці: {table_name}", cols, rows)

def load_query_file(path: str):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def main():
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            # 1) Список таблиць
            cols, tables = fetch_all(cur, """
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema='public'
                ORDER BY table_name;
            """)
            table_names = [t[0] for t in tables]

            print_block("ВСІ ТАБЛИЦІ В БД")
            print(", ".join(table_names))

            # 2) Структура + constraints + дані
            for t in table_names:
                show_schema(cur, t)
                show_constraints(cur, t)
                show_data(cur, t)

            # 3) Запити
            queries_text = load_query_file("app/sql/queries.sql")
            # розділимо запити по блоках через ';' (обережно: останній теж)
            raw_queries = [q.strip() for q in queries_text.split(";") if q.strip()]

            print_block("ВИКОНАННЯ ЗАПИТІВ ІЗ ЗАВДАННЯ")

            # 1
            cols, rows = fetch_all(cur, raw_queries[0])
            print_table("Запит 1: оклад > 2000 (сортування за прізвищем)", cols, rows)

            # 2
            cols, rows = fetch_all(cur, raw_queries[1])
            print_table("Запит 2: середня зарплатня (оклад + премія) по відділах", cols, rows)

            # 3 (параметр)
            dept_name = input("\nВведи назву відділу для Запиту 3 (наприклад: програмування): ").strip()
            cols, rows = fetch_all(cur, raw_queries[2], (dept_name,))
            print_table(f"Запит 3: проєкти у відділі '{dept_name}'", cols, rows)

            # 4
            cols, rows = fetch_all(cur, raw_queries[3])
            print_table("Запит 4: кількість працівників у кожному відділі", cols, rows)

            # 5
            cols, rows = fetch_all(cur, raw_queries[4])
            print_table("Запит 5: премія та загальна зарплата кожного співробітника", cols, rows)

            # 6
            cols, rows = fetch_all(cur, raw_queries[5])
            print_table("Запит 6: освіта (перехресний) по відділах", cols, rows)

        print("\n Звіти успішно виведені.")
    finally:
        conn.close()

if __name__ == "__main__":
    main()