-- Схема: Відділ кадрів (5 таблиць)
-- PostgreSQL

DROP TABLE IF EXISTS project_assignments CASCADE;
DROP TABLE IF EXISTS employees CASCADE;
DROP TABLE IF EXISTS projects CASCADE;
DROP TABLE IF EXISTS positions CASCADE;
DROP TABLE IF EXISTS departments CASCADE;

-- Відділи
CREATE TABLE departments (
  department_id   SERIAL PRIMARY KEY,
  name            VARCHAR(80) NOT NULL UNIQUE,
  phone           VARCHAR(20) NOT NULL,
  room_number     INT NOT NULL,
  CONSTRAINT chk_dept_phone
    CHECK (phone ~ '^\+380-\d{2}-\d{3}-\d{2}-\d{2}$'),
  CONSTRAINT chk_room_range
    CHECK (room_number BETWEEN 701 AND 710)
);

-- Посади
CREATE TABLE positions (
  position_id     SERIAL PRIMARY KEY,
  title           VARCHAR(60) NOT NULL UNIQUE,
  salary_uah      NUMERIC(10,2) NOT NULL,
  bonus_percent   NUMERIC(5,2) NOT NULL DEFAULT 0,
  CONSTRAINT chk_salary_positive CHECK (salary_uah > 0),
  CONSTRAINT chk_bonus_percent CHECK (bonus_percent >= 0 AND bonus_percent <= 100)
);

-- Проекти
CREATE TABLE projects (
  project_id      SERIAL PRIMARY KEY,
  name            VARCHAR(120) NOT NULL UNIQUE,
  due_date        DATE NOT NULL,
  budget_uah      NUMERIC(14,2) NOT NULL,
  CONSTRAINT chk_budget_positive CHECK (budget_uah > 0)
);

-- Співробітники
-- Освіта: спеціальна, середня, вища
CREATE TABLE employees (
  employee_id     SERIAL PRIMARY KEY,
  last_name       VARCHAR(60) NOT NULL,
  first_name      VARCHAR(60) NOT NULL,
  middle_name     VARCHAR(60),
  address         VARCHAR(200) NOT NULL,
  phone           VARCHAR(20) NOT NULL,
  education       VARCHAR(20) NOT NULL,
  department_id   INT NOT NULL REFERENCES departments(department_id)
                  ON UPDATE CASCADE ON DELETE RESTRICT,
  position_id     INT NOT NULL REFERENCES positions(position_id)
                  ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT chk_emp_phone
    CHECK (phone ~ '^\+380-\d{2}-\d{3}-\d{2}-\d{2}$'),
  CONSTRAINT chk_education
    CHECK (education IN ('спеціальна','середня','вища'))
);

-- Виконання проектів
CREATE TABLE project_assignments (
  assignment_id   SERIAL PRIMARY KEY,
  project_id      INT NOT NULL REFERENCES projects(project_id)
                  ON UPDATE CASCADE ON DELETE CASCADE,
  department_id   INT NOT NULL REFERENCES departments(department_id)
                  ON UPDATE CASCADE ON DELETE RESTRICT,
  start_date      DATE NOT NULL DEFAULT CURRENT_DATE,
  CONSTRAINT uq_project_department UNIQUE(project_id, department_id),
  CONSTRAINT chk_start_not_future CHECK (start_date <= CURRENT_DATE + INTERVAL '365 days')
);