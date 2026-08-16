-- Company HR Dataset: departments, employees, projects, employee_projects

CREATE TABLE departments (
    department_id INTEGER PRIMARY KEY,
    department_name VARCHAR NOT NULL,
    location VARCHAR NOT NULL
);

CREATE TABLE employees (
    employee_id INTEGER PRIMARY KEY,
    first_name VARCHAR NOT NULL,
    last_name VARCHAR NOT NULL,
    email VARCHAR UNIQUE NOT NULL,
    department_id INTEGER REFERENCES departments(department_id),
    salary DECIMAL(10, 2) NOT NULL,
    hire_date DATE NOT NULL,
    manager_id INTEGER
);

CREATE TABLE projects (
    project_id INTEGER PRIMARY KEY,
    project_name VARCHAR NOT NULL,
    budget DECIMAL(12, 2) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE
);

CREATE TABLE employee_projects (
    employee_id INTEGER REFERENCES employees(employee_id),
    project_id INTEGER REFERENCES projects(project_id),
    hours_worked DECIMAL(6, 2) DEFAULT 0.0,
    PRIMARY KEY (employee_id, project_id)
);

-- Seed Data
INSERT INTO departments VALUES
(1, 'Engineering', 'San Francisco'),
(2, 'Marketing', 'New York'),
(3, 'Sales', 'Chicago'),
(4, 'Human Resources', 'Austin'),
(5, 'Finance', 'New York');

INSERT INTO employees VALUES
(101, 'Alex', 'Rivera', 'alex.rivera@corp.com', 1, 95000.00, '2021-03-15', NULL),
(102, 'Priya', 'Sharma', 'priya.sharma@corp.com', 1, 115000.00, '2020-06-01', 101),
(103, 'Marcus', 'Chen', 'marcus.chen@corp.com', 1, 88000.00, '2022-01-10', 101),
(104, 'Elena', 'Rostova', 'elena.rostova@corp.com', 2, 72000.00, '2021-09-20', NULL),
(105, 'Liam', 'OConnor', 'liam.oconnor@corp.com', 2, 68000.00, '2023-02-15', 104),
(106, 'Aisha', 'Khan', 'aisha.khan@corp.com', 3, 92000.00, '2019-11-05', NULL),
(107, 'Carlos', 'Mendoza', 'carlos.mendoza@corp.com', 3, 61000.00, '2022-08-18', 106),
(108, 'Sarah', 'Jenkins', 'sarah.jenkins@corp.com', 4, 75000.00, '2020-04-12', NULL),
(109, 'David', 'Kim', 'david.kim@corp.com', 5, 105000.00, '2018-07-22', NULL),
(110, 'Fatima', 'Al-Mansoor', 'fatima.mansoor@corp.com', 1, 125000.00, '2019-01-14', 101),
(111, 'Lucas', 'Silva', 'lucas.silva@corp.com', NULL, 55000.00, '2023-05-01', NULL);

INSERT INTO projects VALUES
(201, 'Cloud Migration', 250000.00, '2022-01-01', '2022-12-31'),
(202, 'AI Recommender', 400000.00, '2022-06-01', '2023-08-30'),
(203, 'Brand Revamp', 120000.00, '2023-01-15', '2023-06-30'),
(204, 'Global Payroll Overhaul', 180000.00, '2023-03-01', NULL);

INSERT INTO employee_projects VALUES
(101, 201, 140.0),
(102, 201, 210.5),
(102, 202, 320.0),
(103, 202, 185.0),
(104, 203, 160.0),
(105, 203, 190.0),
(108, 204, 110.0),
(109, 204, 95.0),
(110, 202, 280.0);
