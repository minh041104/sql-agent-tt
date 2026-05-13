-- Generic sample schema: a tiny HR / project-tracking database.
-- Intentionally domain-agnostic so it can be reused for NL-to-SQL testing.
-- Run against an empty database:
--   psql -h localhost -p 5433 -U postgres -d sql_agents -f scripts/seed/sample_hr.sql

DROP TABLE IF EXISTS assignments CASCADE;
DROP TABLE IF EXISTS projects CASCADE;
DROP TABLE IF EXISTS employees CASCADE;
DROP TABLE IF EXISTS departments CASCADE;

CREATE TABLE departments (
    id          SERIAL PRIMARY KEY,
    name        VARCHAR(100) NOT NULL UNIQUE,
    location    VARCHAR(100) NOT NULL,
    budget      NUMERIC(12, 2) NOT NULL DEFAULT 0
);

CREATE TABLE employees (
    id              SERIAL PRIMARY KEY,
    full_name       VARCHAR(150) NOT NULL,
    email           VARCHAR(200) NOT NULL UNIQUE,
    department_id   INTEGER NOT NULL REFERENCES departments(id),
    manager_id      INTEGER REFERENCES employees(id),
    hire_date       DATE NOT NULL,
    salary          NUMERIC(10, 2) NOT NULL,
    is_active       BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE projects (
    id              SERIAL PRIMARY KEY,
    name            VARCHAR(200) NOT NULL,
    department_id   INTEGER NOT NULL REFERENCES departments(id),
    start_date      DATE NOT NULL,
    end_date        DATE,
    status          VARCHAR(30) NOT NULL CHECK (status IN ('planning', 'active', 'completed', 'cancelled'))
);

CREATE TABLE assignments (
    id              SERIAL PRIMARY KEY,
    employee_id     INTEGER NOT NULL REFERENCES employees(id),
    project_id      INTEGER NOT NULL REFERENCES projects(id),
    role            VARCHAR(50) NOT NULL,
    allocation_pct  INTEGER NOT NULL CHECK (allocation_pct BETWEEN 0 AND 100),
    assigned_on     DATE NOT NULL,
    UNIQUE (employee_id, project_id)
);

-- ---------------------------------------------------------------------------
-- Seed data
-- ---------------------------------------------------------------------------

INSERT INTO departments (name, location, budget) VALUES
    ('Engineering', 'Ho Chi Minh City', 1500000),
    ('Design',      'Hanoi',            600000),
    ('Sales',       'Da Nang',          800000),
    ('Operations',  'Ho Chi Minh City', 400000);

INSERT INTO employees (full_name, email, department_id, manager_id, hire_date, salary, is_active) VALUES
    ('Alice Nguyen',   'alice@example.com',   1, NULL, '2020-03-15', 4200.00, TRUE),
    ('Bao Tran',       'bao@example.com',     1, 1,    '2021-07-01', 2800.00, TRUE),
    ('Chi Le',         'chi@example.com',     1, 1,    '2022-01-20', 2600.00, TRUE),
    ('David Pham',     'david@example.com',   2, NULL, '2019-11-02', 3900.00, TRUE),
    ('Emily Vu',       'emily@example.com',   2, 4,    '2023-04-10', 2400.00, TRUE),
    ('Frank Hoang',    'frank@example.com',   3, NULL, '2018-06-25', 4500.00, TRUE),
    ('Giang Do',       'giang@example.com',   3, 6,    '2022-09-12', 2500.00, TRUE),
    ('Hoa Ly',         'hoa@example.com',     4, NULL, '2020-08-30', 3600.00, TRUE),
    ('Ian Bui',        'ian@example.com',     4, 8,    '2023-10-05', 2200.00, TRUE),
    ('Julia Mai',      'julia@example.com',   1, 1,    '2024-02-14', 2700.00, FALSE);

INSERT INTO projects (name, department_id, start_date, end_date, status) VALUES
    ('Payments API v2',        1, '2024-01-10', NULL,         'active'),
    ('Mobile Redesign',        2, '2024-03-01', '2024-09-30', 'completed'),
    ('Enterprise Onboarding',  3, '2024-05-15', NULL,         'active'),
    ('Internal Ops Dashboard', 4, '2024-07-20', NULL,         'planning'),
    ('Legacy Migration',       1, '2023-09-01', '2024-04-30', 'completed');

INSERT INTO assignments (employee_id, project_id, role, allocation_pct, assigned_on) VALUES
    (1, 1, 'Tech Lead',    60, '2024-01-10'),
    (2, 1, 'Backend',     100, '2024-01-15'),
    (3, 1, 'Backend',      80, '2024-01-20'),
    (1, 5, 'Tech Lead',    40, '2023-09-01'),
    (3, 5, 'Backend',      20, '2023-10-05'),
    (4, 2, 'Design Lead', 100, '2024-03-01'),
    (5, 2, 'Designer',    100, '2024-03-05'),
    (6, 3, 'Account Lead', 80, '2024-05-15'),
    (7, 3, 'Sales Rep',   100, '2024-05-20'),
    (8, 4, 'Ops Lead',    100, '2024-07-20'),
    (9, 4, 'Analyst',     100, '2024-07-25');

ANALYZE departments;
ANALYZE employees;
ANALYZE projects;
ANALYZE assignments;
