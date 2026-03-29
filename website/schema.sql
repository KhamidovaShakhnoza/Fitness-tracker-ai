-- Create database
CREATE DATABASE IF NOT EXISTS fitness_tracker_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE fitness_tracker_db;

-- ---------- USERS TABLE ----------
CREATE TABLE IF NOT EXISTS users (
  id            INT AUTO_INCREMENT PRIMARY KEY,
  username      VARCHAR(50)  NOT NULL UNIQUE,
  email         VARCHAR(120) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role          VARCHAR(20)  NOT NULL DEFAULT 'user',
  created_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ---------- WORKOUTS TABLE ----------
CREATE TABLE IF NOT EXISTS workouts (
  id              INT AUTO_INCREMENT PRIMARY KEY,
  user_id         INT         NOT NULL,
  workout_date    DATE        NOT NULL,
  activity_type   VARCHAR(50) NOT NULL,
  duration_minutes INT        NOT NULL,
  calories        INT         NOT NULL,
  notes           TEXT,
  created_at      DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_workouts_user
    FOREIGN KEY (user_id) REFERENCES users(id)
    ON DELETE CASCADE
);
