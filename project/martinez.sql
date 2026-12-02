-- Erick Martinez
-- Final Project

-- Creating a user table
CREATE TABLE users (
  id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(64) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  UNIQUE KEY uq_users_username (username)
);

CREATE TABLE IF NOT EXISTS franchise_selections (
  id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  franchise_id VARCHAR(3) NOT NULL,
  FOREIGN KEY (user_id) REFERENCES users (id)
);


