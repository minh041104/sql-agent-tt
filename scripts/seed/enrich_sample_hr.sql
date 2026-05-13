-- Enrich the sample HR / project-tracking database for NL-to-SQL testing.
-- Safe to run multiple times: departments/employees are upserted, projects are
-- inserted by name when missing, and assignments are upserted by employee/project.
--
-- Example:
--   psql -h localhost -p 5433 -U postgres -d sql_agents -f scripts/seed/enrich_sample_hr.sql

BEGIN;

WITH rows(name, location, budget) AS (
  VALUES
    ('Data',             'Ho Chi Minh City', 1200000.00),
    ('Marketing',        'Hanoi',             720000.00),
    ('Customer Success', 'Da Nang',           680000.00),
    ('Finance',          'Ho Chi Minh City',  520000.00),
    ('People',           'Hanoi',             360000.00),
    ('Product',          'Singapore',        1100000.00)
)
INSERT INTO departments (name, location, budget)
SELECT name, location, budget
FROM rows
ON CONFLICT (name) DO UPDATE
SET location = EXCLUDED.location,
    budget = EXCLUDED.budget;

WITH rows(full_name, email, department_name, hire_date, salary, is_active) AS (
  VALUES
    ('Nhi Phan',       'nhi.phan@example.com',       'Data',             '2019-02-18'::date, 4700.00, TRUE),
    ('Quang Nguyen',   'quang.nguyen@example.com',   'Marketing',        '2020-05-11'::date, 4100.00, TRUE),
    ('Sara Tran',      'sara.tran@example.com',      'Customer Success', '2018-10-08'::date, 4300.00, TRUE),
    ('Tuan Vo',        'tuan.vo@example.com',        'Finance',          '2017-09-04'::date, 4600.00, TRUE),
    ('Linh Dang',      'linh.dang@example.com',      'People',           '2021-01-06'::date, 3900.00, TRUE),
    ('Omar Le',        'omar.le@example.com',        'Product',          '2019-12-02'::date, 4800.00, TRUE)
)
INSERT INTO employees (full_name, email, department_id, manager_id, hire_date, salary, is_active)
SELECT rows.full_name, rows.email, d.id, NULL, rows.hire_date, rows.salary, rows.is_active
FROM rows
JOIN departments d ON d.name = rows.department_name
ON CONFLICT (email) DO UPDATE
SET full_name = EXCLUDED.full_name,
    department_id = EXCLUDED.department_id,
    manager_id = EXCLUDED.manager_id,
    hire_date = EXCLUDED.hire_date,
    salary = EXCLUDED.salary,
    is_active = EXCLUDED.is_active;

WITH rows(full_name, email, department_name, manager_email, hire_date, salary, is_active) AS (
  VALUES
    ('Minh Pham',       'minh.pham@example.com',       'Engineering',      'alice@example.com',              '2021-04-12'::date, 3100.00, TRUE),
    ('Lan Nguyen',      'lan.nguyen@example.com',      'Engineering',      'alice@example.com',              '2022-06-27'::date, 2950.00, TRUE),
    ('Khoa Do',         'khoa.do@example.com',         'Engineering',      'alice@example.com',              '2023-03-09'::date, 2850.00, TRUE),
    ('Vy Ho',           'vy.ho@example.com',           'Engineering',      'alice@example.com',              '2024-08-19'::date, 2500.00, TRUE),
    ('Mai Truong',      'mai.truong@example.com',      'Data',             'nhi.phan@example.com',           '2020-08-14'::date, 3400.00, TRUE),
    ('Hieu Dang',       'hieu.dang@example.com',       'Data',             'nhi.phan@example.com',           '2021-11-22'::date, 3300.00, TRUE),
    ('Thanh Bui',       'thanh.bui@example.com',       'Data',             'nhi.phan@example.com',           '2023-01-16'::date, 2900.00, TRUE),
    ('An Le',           'an.le@example.com',           'Data',             'nhi.phan@example.com',           '2024-04-03'::date, 2600.00, TRUE),
    ('Tina Vu',         'tina.vu@example.com',         'Design',           'david@example.com',              '2021-09-20'::date, 3100.00, TRUE),
    ('Noah Pham',       'noah.pham@example.com',       'Design',           'david@example.com',              '2022-12-05'::date, 2700.00, TRUE),
    ('Ivy Tran',        'ivy.tran@example.com',        'Product',          'omar.le@example.com',            '2020-07-07'::date, 3600.00, TRUE),
    ('Leo Nguyen',      'leo.nguyen@example.com',      'Product',          'omar.le@example.com',            '2022-10-13'::date, 3150.00, TRUE),
    ('Mia Phan',        'mia.phan@example.com',        'Product',          'omar.le@example.com',            '2023-09-21'::date, 2900.00, TRUE),
    ('Nam Hoang',       'nam.hoang@example.com',       'Sales',            'frank@example.com',              '2020-02-24'::date, 3200.00, TRUE),
    ('Oanh Vo',         'oanh.vo@example.com',         'Sales',            'frank@example.com',              '2021-12-01'::date, 3000.00, TRUE),
    ('Peter Dang',      'peter.dang@example.com',      'Sales',            'frank@example.com',              '2023-05-15'::date, 2600.00, TRUE),
    ('Rita Le',         'rita.le@example.com',         'Customer Success', 'sara.tran@example.com',          '2020-11-09'::date, 3050.00, TRUE),
    ('Son Nguyen',      'son.nguyen@example.com',      'Customer Success', 'sara.tran@example.com',          '2022-04-18'::date, 2800.00, TRUE),
    ('Uma Bui',         'uma.bui@example.com',         'Customer Success', 'sara.tran@example.com',          '2024-01-29'::date, 2450.00, TRUE),
    ('Victor Pham',     'victor.pham@example.com',     'Operations',       'hoa@example.com',                '2019-05-30'::date, 3300.00, TRUE),
    ('Wendy Tran',      'wendy.tran@example.com',      'Operations',       'hoa@example.com',                '2021-08-17'::date, 2850.00, TRUE),
    ('Xuan Le',         'xuan.le@example.com',         'Operations',       'hoa@example.com',                '2023-07-12'::date, 2500.00, TRUE),
    ('Yen Do',          'yen.do@example.com',          'Finance',          'tuan.vo@example.com',            '2020-03-10'::date, 3350.00, TRUE),
    ('Zack Nguyen',     'zack.nguyen@example.com',     'Finance',          'tuan.vo@example.com',            '2022-02-22'::date, 3000.00, TRUE),
    ('Ha Pham',         'ha.pham@example.com',         'People',           'linh.dang@example.com',          '2021-06-08'::date, 2750.00, TRUE),
    ('Quan Tran',       'quan.tran@example.com',       'People',           'linh.dang@example.com',          '2023-11-01'::date, 2400.00, TRUE),
    ('Grace Nguyen',    'grace.nguyen@example.com',    'Marketing',        'quang.nguyen@example.com',       '2021-05-04'::date, 2950.00, TRUE),
    ('Henry Le',        'henry.le@example.com',        'Marketing',        'quang.nguyen@example.com',       '2022-08-29'::date, 2700.00, TRUE),
    ('Kim Vo',          'kim.vo@example.com',          'Marketing',        'quang.nguyen@example.com',       '2024-02-12'::date, 2350.00, TRUE),
    ('Lara Bui',        'lara.bui@example.com',        'Product',          'omar.le@example.com',            '2022-03-14'::date, 3050.00, FALSE)
)
INSERT INTO employees (full_name, email, department_id, manager_id, hire_date, salary, is_active)
SELECT rows.full_name, rows.email, d.id, m.id, rows.hire_date, rows.salary, rows.is_active
FROM rows
JOIN departments d ON d.name = rows.department_name
LEFT JOIN employees m ON m.email = rows.manager_email
ON CONFLICT (email) DO UPDATE
SET full_name = EXCLUDED.full_name,
    department_id = EXCLUDED.department_id,
    manager_id = EXCLUDED.manager_id,
    hire_date = EXCLUDED.hire_date,
    salary = EXCLUDED.salary,
    is_active = EXCLUDED.is_active;

WITH rows(name, department_name, start_date, end_date, status) AS (
  VALUES
    ('Data Warehouse Modernization', 'Data',             '2023-02-01'::date, '2024-06-30'::date, 'completed'),
    ('Executive KPI Hub',            'Data',             '2024-07-01'::date, NULL::date,         'active'),
    ('Churn Prediction Pilot',       'Data',             '2025-01-15'::date, NULL::date,         'active'),
    ('Revenue Forecasting',          'Finance',          '2025-03-01'::date, NULL::date,         'planning'),
    ('Payroll Automation',           'People',           '2024-10-01'::date, NULL::date,         'active'),
    ('Hiring Pipeline Analytics',    'People',           '2023-09-01'::date, '2024-05-31'::date, 'completed'),
    ('Customer Health Score',        'Customer Success', '2024-06-10'::date, NULL::date,         'active'),
    ('Support SLA Tracker',          'Customer Success', '2023-11-01'::date, '2024-04-15'::date, 'completed'),
    ('Campaign Attribution Model',   'Marketing',        '2024-08-15'::date, NULL::date,         'active'),
    ('Brand Awareness Survey',       'Marketing',        '2024-02-01'::date, '2024-08-30'::date, 'completed'),
    ('Product Usage Telemetry',      'Product',          '2024-04-22'::date, NULL::date,         'active'),
    ('Feature Adoption Dashboard',   'Product',          '2025-02-01'::date, NULL::date,         'planning'),
    ('Security Hardening Sprint',    'Engineering',      '2025-01-06'::date, NULL::date,         'active'),
    ('API Observability',            'Engineering',      '2024-06-01'::date, '2024-12-15'::date, 'completed'),
    ('Cloud Cost Optimization',      'Operations',       '2024-09-01'::date, NULL::date,         'active'),
    ('Vendor Contract Review',       'Finance',          '2024-05-01'::date, NULL::date,         'active'),
    ('Quarterly Sales Enablement',   'Sales',            '2024-01-10'::date, '2024-03-31'::date, 'completed'),
    ('Partner Portal Refresh',       'Sales',            '2024-11-01'::date, NULL::date,         'active'),
    ('Design System Tokens',         'Design',           '2024-09-16'::date, NULL::date,         'active'),
    ('Checkout Experimentation',     'Product',          '2024-12-02'::date, NULL::date,         'active')
)
INSERT INTO projects (name, department_id, start_date, end_date, status)
SELECT rows.name, d.id, rows.start_date, rows.end_date, rows.status
FROM rows
JOIN departments d ON d.name = rows.department_name
WHERE NOT EXISTS (
  SELECT 1 FROM projects p WHERE p.name = rows.name
);

WITH rows(email, project_name, role, allocation_pct, assigned_on) AS (
  VALUES
    ('nhi.phan@example.com',      'Data Warehouse Modernization', 'Data Lead',             60, '2023-02-01'::date),
    ('mai.truong@example.com',    'Data Warehouse Modernization', 'Analytics Engineer',    90, '2023-02-06'::date),
    ('hieu.dang@example.com',     'Data Warehouse Modernization', 'Data Engineer',         80, '2023-02-06'::date),
    ('thanh.bui@example.com',     'Data Warehouse Modernization', 'BI Developer',          70, '2023-05-01'::date),
    ('nhi.phan@example.com',      'Executive KPI Hub',            'Data Lead',             40, '2024-07-01'::date),
    ('mai.truong@example.com',    'Executive KPI Hub',            'Analytics Engineer',    80, '2024-07-02'::date),
    ('an.le@example.com',         'Executive KPI Hub',            'BI Analyst',            80, '2024-07-08'::date),
    ('tuan.vo@example.com',       'Executive KPI Hub',            'Finance Sponsor',       25, '2024-07-15'::date),
    ('nhi.phan@example.com',      'Churn Prediction Pilot',       'Data Lead',             35, '2025-01-15'::date),
    ('hieu.dang@example.com',     'Churn Prediction Pilot',       'ML Engineer',           80, '2025-01-20'::date),
    ('rita.le@example.com',       'Churn Prediction Pilot',       'CS Analyst',            55, '2025-01-20'::date),
    ('sara.tran@example.com',     'Customer Health Score',        'CS Lead',               50, '2024-06-10'::date),
    ('rita.le@example.com',       'Customer Health Score',        'Customer Analyst',      85, '2024-06-12'::date),
    ('son.nguyen@example.com',    'Customer Health Score',        'Customer Success Rep',  75, '2024-06-13'::date),
    ('uma.bui@example.com',       'Customer Health Score',        'Support Analyst',       65, '2024-07-01'::date),
    ('sara.tran@example.com',     'Support SLA Tracker',          'CS Lead',               35, '2023-11-01'::date),
    ('son.nguyen@example.com',    'Support SLA Tracker',          'Support Analyst',       90, '2023-11-03'::date),
    ('quang.nguyen@example.com',  'Campaign Attribution Model',   'Marketing Lead',        45, '2024-08-15'::date),
    ('grace.nguyen@example.com',  'Campaign Attribution Model',   'Campaign Analyst',      85, '2024-08-16'::date),
    ('henry.le@example.com',      'Campaign Attribution Model',   'Growth Analyst',        70, '2024-08-20'::date),
    ('kim.vo@example.com',        'Campaign Attribution Model',   'Marketing Coordinator', 55, '2024-09-01'::date),
    ('quang.nguyen@example.com',  'Brand Awareness Survey',       'Marketing Lead',        30, '2024-02-01'::date),
    ('grace.nguyen@example.com',  'Brand Awareness Survey',       'Research Analyst',      80, '2024-02-05'::date),
    ('david@example.com',         'Design System Tokens',         'Design Sponsor',        40, '2024-09-16'::date),
    ('tina.vu@example.com',       'Design System Tokens',         'Design Lead',           95, '2024-09-16'::date),
    ('noah.pham@example.com',     'Design System Tokens',         'UI Designer',           85, '2024-09-18'::date),
    ('omar.le@example.com',       'Product Usage Telemetry',      'Product Lead',          50, '2024-04-22'::date),
    ('ivy.tran@example.com',      'Product Usage Telemetry',      'Product Manager',       85, '2024-04-23'::date),
    ('leo.nguyen@example.com',    'Product Usage Telemetry',      'Product Analyst',       75, '2024-04-24'::date),
    ('minh.pham@example.com',     'Product Usage Telemetry',      'Backend Engineer',      60, '2024-05-01'::date),
    ('omar.le@example.com',       'Feature Adoption Dashboard',   'Product Lead',          35, '2025-02-01'::date),
    ('mia.phan@example.com',      'Feature Adoption Dashboard',   'Product Analyst',       80, '2025-02-03'::date),
    ('an.le@example.com',         'Feature Adoption Dashboard',   'BI Analyst',            60, '2025-02-05'::date),
    ('omar.le@example.com',       'Checkout Experimentation',     'Product Lead',          40, '2024-12-02'::date),
    ('ivy.tran@example.com',      'Checkout Experimentation',     'Product Manager',       70, '2024-12-03'::date),
    ('lan.nguyen@example.com',    'Checkout Experimentation',     'Frontend Engineer',     75, '2024-12-05'::date),
    ('alice@example.com',         'Security Hardening Sprint',    'Engineering Sponsor',   25, '2025-01-06'::date),
    ('minh.pham@example.com',     'Security Hardening Sprint',    'Backend Engineer',      80, '2025-01-06'::date),
    ('khoa.do@example.com',       'Security Hardening Sprint',    'Platform Engineer',     80, '2025-01-08'::date),
    ('vy.ho@example.com',         'Security Hardening Sprint',    'QA Engineer',           65, '2025-01-10'::date),
    ('alice@example.com',         'API Observability',            'Engineering Sponsor',   20, '2024-06-01'::date),
    ('bao@example.com',           'API Observability',            'Backend Engineer',      70, '2024-06-03'::date),
    ('lan.nguyen@example.com',    'API Observability',            'Frontend Engineer',     55, '2024-06-07'::date),
    ('hoa@example.com',           'Cloud Cost Optimization',      'Ops Sponsor',           30, '2024-09-01'::date),
    ('victor.pham@example.com',   'Cloud Cost Optimization',      'Ops Engineer',          90, '2024-09-02'::date),
    ('wendy.tran@example.com',    'Cloud Cost Optimization',      'FinOps Analyst',        75, '2024-09-04'::date),
    ('xuan.le@example.com',       'Cloud Cost Optimization',      'Ops Analyst',           70, '2024-10-01'::date),
    ('tuan.vo@example.com',       'Vendor Contract Review',       'Finance Lead',          40, '2024-05-01'::date),
    ('yen.do@example.com',        'Vendor Contract Review',       'Finance Analyst',       90, '2024-05-02'::date),
    ('zack.nguyen@example.com',   'Vendor Contract Review',       'Procurement Analyst',   75, '2024-05-06'::date),
    ('tuan.vo@example.com',       'Revenue Forecasting',          'Finance Sponsor',       30, '2025-03-01'::date),
    ('yen.do@example.com',        'Revenue Forecasting',          'Finance Analyst',       75, '2025-03-03'::date),
    ('mai.truong@example.com',    'Revenue Forecasting',          'Analytics Engineer',    55, '2025-03-05'::date),
    ('linh.dang@example.com',     'Payroll Automation',           'People Lead',           45, '2024-10-01'::date),
    ('ha.pham@example.com',       'Payroll Automation',           'People Ops',            80, '2024-10-02'::date),
    ('zack.nguyen@example.com',   'Payroll Automation',           'Finance Analyst',       45, '2024-10-04'::date),
    ('linh.dang@example.com',     'Hiring Pipeline Analytics',    'People Lead',           35, '2023-09-01'::date),
    ('quan.tran@example.com',     'Hiring Pipeline Analytics',    'Recruiting Ops',        85, '2023-09-05'::date),
    ('frank@example.com',         'Quarterly Sales Enablement',   'Sales Sponsor',         30, '2024-01-10'::date),
    ('nam.hoang@example.com',     'Quarterly Sales Enablement',   'Sales Enablement',      80, '2024-01-11'::date),
    ('oanh.vo@example.com',       'Quarterly Sales Enablement',   'Sales Rep',             65, '2024-01-12'::date),
    ('frank@example.com',         'Partner Portal Refresh',       'Sales Sponsor',         35, '2024-11-01'::date),
    ('peter.dang@example.com',    'Partner Portal Refresh',       'Partner Manager',       85, '2024-11-04'::date),
    ('minh.pham@example.com',     'Partner Portal Refresh',       'Backend Engineer',      45, '2024-11-08'::date)
)
INSERT INTO assignments (employee_id, project_id, role, allocation_pct, assigned_on)
SELECT e.id, p.id, rows.role, rows.allocation_pct, rows.assigned_on
FROM rows
JOIN employees e ON e.email = rows.email
JOIN projects p ON p.name = rows.project_name
ON CONFLICT (employee_id, project_id) DO UPDATE
SET role = EXCLUDED.role,
    allocation_pct = EXCLUDED.allocation_pct,
    assigned_on = EXCLUDED.assigned_on;

ANALYZE departments;
ANALYZE employees;
ANALYZE projects;
ANALYZE assignments;

COMMIT;
