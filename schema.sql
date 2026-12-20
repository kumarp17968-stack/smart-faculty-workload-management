CREATE DATABASE IF NOT EXISTS smart_faculty CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE smart_faculty;

CREATE TABLE IF NOT EXISTS faculty (
  id INT AUTO_INCREMENT PRIMARY KEY,
  faculty_code VARCHAR(30) NOT NULL UNIQUE,
  name VARCHAR(120) NOT NULL,
  department VARCHAR(100) NOT NULL,
  email VARCHAR(160),
  max_periods_per_week INT NOT NULL DEFAULT 18,
  active TINYINT(1) NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS subjects (
  id INT AUTO_INCREMENT PRIMARY KEY,
  subject_code VARCHAR(30) NOT NULL UNIQUE,
  name VARCHAR(140) NOT NULL,
  department VARCHAR(100) NOT NULL,
  semester INT NOT NULL,
  weekly_periods INT NOT NULL DEFAULT 3,
  deadline DATE NULL
);

CREATE TABLE IF NOT EXISTS faculty_subjects (
  faculty_id INT NOT NULL,
  subject_id INT NOT NULL,
  PRIMARY KEY (faculty_id, subject_id),
  FOREIGN KEY (faculty_id) REFERENCES faculty(id) ON DELETE CASCADE,
  FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS syllabus_topics (
  id INT AUTO_INCREMENT PRIMARY KEY,
  subject_id INT NOT NULL,
  unit_no INT NOT NULL,
  topic_name VARCHAR(220) NOT NULL,
  estimated_periods INT NOT NULL DEFAULT 1,
  completed_periods INT NOT NULL DEFAULT 0,
  FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS faculty_availability (
  id INT AUTO_INCREMENT PRIMARY KEY,
  faculty_id INT NOT NULL,
  day_name ENUM('Monday','Tuesday','Wednesday','Thursday','Friday','Saturday') NOT NULL,
  period_no INT NOT NULL,
  is_available TINYINT(1) NOT NULL DEFAULT 1,
  UNIQUE KEY uq_faculty_slot (faculty_id, day_name, period_no),
  FOREIGN KEY (faculty_id) REFERENCES faculty(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS timetable_slots (
  id INT AUTO_INCREMENT PRIMARY KEY,
  day_name ENUM('Monday','Tuesday','Wednesday','Thursday','Friday','Saturday') NOT NULL,
  period_no INT NOT NULL,
  subject_id INT NOT NULL,
  faculty_id INT NOT NULL,
  class_name VARCHAR(60) NOT NULL DEFAULT 'CSE',
  room_name VARCHAR(60) NOT NULL DEFAULT 'Room 1',
  FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE CASCADE,
  FOREIGN KEY (faculty_id) REFERENCES faculty(id) ON DELETE CASCADE,
  UNIQUE KEY uq_faculty_timetable (faculty_id, day_name, period_no),
  UNIQUE KEY uq_class_timetable (class_name, day_name, period_no)
);
