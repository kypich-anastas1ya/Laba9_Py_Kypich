from datetime import date, timedelta
from faker import Faker
from db import get_conn

fake = Faker("uk_UA")

DEPARTMENTS = [
    # назва, телефон, кімната
    ("програмування", "+380-44-701-11-11", 701),
    ("дизайну", "+380-44-702-22-22", 702),
    ("інформаційних технологій", "+380-44-703-33-33", 703),
]

POSITIONS = [
    # посада, оклад, премія %
    ("інженер", 1800, 10),
    ("редактор", 2100, 12),
    ("програміст", 3500, 20),
    ("старший програміст", 5000, 25),
]

PROJECTS = [
    ("HR-портал компанії", 120000),
    ("Редизайн корпоративного сайту", 80000),
    ("Система обліку обладнання", 95000),
    ("Мобільний застосунок для співробітників", 150000),
    ("Аналітика продуктивності", 110000),
    ("Внутрішній чат", 70000),
    ("Автоматизація документообігу", 130000),
    ("Інтеграція з CRM", 160000),
]

EDUCATIONS = ["спеціальна", "середня", "вища"]

def run_sql_file(cur, path: str):
    with open(path, "r", encoding="utf-8") as f:
        cur.execute(f.read())

def seed_data(cur):
    # 1) departments
    cur.executemany(
        "INSERT INTO departments(name, phone, room_number) VALUES (%s,%s,%s)",
        DEPARTMENTS
    )

    # 2) positions
    cur.executemany(
        "INSERT INTO positions(title, salary_uah, bonus_percent) VALUES (%s,%s,%s)",
        POSITIONS
    )

    # 3) projects (8 шт)
    today = date.today()
    project_rows = []
    for i, (name, budget) in enumerate(PROJECTS):
        due = today + timedelta(days=30 * (i + 1))
        project_rows.append((name, due, budget))
    cur.executemany(
        "INSERT INTO projects(name, due_date, budget_uah) VALUES (%s,%s,%s)",
        project_rows
    )

    # Отримаємо id відділів/посад/проєктів
    cur.execute("SELECT department_id, name FROM departments")
    dept_map = {name: did for did, name in cur.fetchall()}

    cur.execute("SELECT position_id, title FROM positions")
    pos_map = {title: pid for pid, title in cur.fetchall()}

    cur.execute("SELECT project_id FROM projects ORDER BY project_id")
    project_ids = [r[0] for r in cur.fetchall()]

    # 4) project_assignments (зв'яжемо проєкти з відділами)
    # зробимо так, щоб кожен відділ мав кілька проєктів
    assignments = []
    dept_ids = list(dept_map.values())
    for i, pid in enumerate(project_ids):
        dept_id = dept_ids[i % len(dept_ids)]
        start = today - timedelta(days=10 * (i + 1))
        assignments.append((pid, dept_id, start))
    cur.executemany(
        "INSERT INTO project_assignments(project_id, department_id, start_date) VALUES (%s,%s,%s)",
        assignments
    )

    # 5) employees (17 працівників)
    # Розподілимо по відділах і посадах
    employees = []
    dept_cycle = dept_ids * 10
    pos_titles = ["інженер", "редактор", "програміст", "старший програміст"]

    for i in range(17):
        last_name = fake.last_name()
        first_name = fake.first_name()
        middle_name = fake.middle_name()
        address = fake.address().replace("\n", ", ")

        # телефон строго під маску +380-XX-XXX-XX-XX
        phone = f"+380-{fake.random_int(10,99):02d}-{fake.random_int(100,999):03d}-{fake.random_int(10,99):02d}-{fake.random_int(10,99):02d}"

        education = fake.random_element(EDUCATIONS)
        department_id = dept_cycle[i]

        # зробимо логічно: програмування/ІТ -> частіше програмісти; дизайн -> редактор/інженер
        if department_id == dept_map["дизайну"]:
            position_title = fake.random_element(["редактор", "інженер"])
        else:
            position_title = fake.random_element(["програміст", "старший програміст", "інженер"])

        position_id = pos_map[position_title]

        employees.append((
            last_name, first_name, middle_name, address, phone,
            education, department_id, position_id
        ))

    cur.executemany(
        """INSERT INTO employees(
               last_name, first_name, middle_name, address, phone,
               education, department_id, position_id
           )
           VALUES (%s,%s,%s,%s,%s,%s,%s,%s)""",
        employees
    )

def main():
    conn = get_conn()
    conn.autocommit = False
    try:
        with conn.cursor() as cur:
            # 1) schema
            run_sql_file(cur, "app/sql/schema.sql")
            # 2) seed
            seed_data(cur)

        conn.commit()
        print(" БД ініціалізовано: таблиці створені та заповнені даними.")
    except Exception as e:
        conn.rollback()
        print(" Помилка ініціалізації БД:", e)
        raise
    finally:
        conn.close()

if __name__ == "__main__":
    main()