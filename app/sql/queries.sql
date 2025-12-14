-- 1) Всі робітники з окладом > 2000, сортування прізвищ
SELECT e.employee_id,
       e.last_name,
       e.first_name,
       d.name AS department,
       p.title AS position,
       p.salary_uah
FROM employees e
JOIN departments d ON d.department_id = e.department_id
JOIN positions p ON p.position_id = e.position_id
WHERE p.salary_uah > 2000
ORDER BY e.last_name ASC;

-- 2) Середня зарплатня в кожному відділі (оклад + премія)
SELECT d.name AS department,
       ROUND(AVG(p.salary_uah + p.salary_uah * p.bonus_percent / 100), 2) AS avg_total_salary
FROM employees e
JOIN departments d ON d.department_id = e.department_id
JOIN positions p ON p.position_id = e.position_id
GROUP BY d.name
ORDER BY d.name;

-- 3) Всі проекти, які виконуються в обраному відділі (параметр: назва відділу)
-- Параметр: :dept_name (в Python буде %s)
SELECT d.name AS department,
       pr.project_id,
       pr.name AS project,
       pr.due_date,
       pr.budget_uah,
       pa.start_date
FROM project_assignments pa
JOIN departments d ON d.department_id = pa.department_id
JOIN projects pr ON pr.project_id = pa.project_id
WHERE d.name = %s
ORDER BY pr.due_date;

-- 4) Кількість працівників у кожному відділі
SELECT d.name AS department,
       COUNT(*) AS employees_count
FROM employees e
JOIN departments d ON d.department_id = e.department_id
GROUP BY d.name
ORDER BY d.name;

-- 5) Розмір премії для кожного співробітника (обчислювальне поле)
SELECT e.employee_id,
       e.last_name,
       e.first_name,
       d.name AS department,
       p.title AS position,
       p.salary_uah,
       p.bonus_percent,
       ROUND(p.salary_uah * p.bonus_percent / 100, 2) AS bonus_uah,
       ROUND(p.salary_uah + p.salary_uah * p.bonus_percent / 100, 2) AS total_salary_uah
FROM employees e
JOIN departments d ON d.department_id = e.department_id
JOIN positions p ON p.position_id = e.position_id
ORDER BY e.last_name;

-- 6) Кількість робітників із спеціальна/середня/вища освітою у кожному відділі (перехресний запит)
SELECT d.name AS department,
       COUNT(*) FILTER (WHERE e.education = 'спеціальна') AS special,
       COUNT(*) FILTER (WHERE e.education = 'середня')     AS secondary,
       COUNT(*) FILTER (WHERE e.education = 'вища')        AS higher
FROM employees e
JOIN departments d ON d.department_id = e.department_id
GROUP BY d.name
ORDER BY d.name;