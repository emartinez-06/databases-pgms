-- Erick Martinez
-- Final Project

-- Creating a user table
CREATE TABLE users (
  id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(64) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  UNIQUE KEY uq_users_username (username)
);


