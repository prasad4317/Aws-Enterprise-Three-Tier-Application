
CREATE DATABASE IF NOT EXISTS appdb;

USE appdb;

CREATE TABLE IF NOT EXISTS project_info (
    id INT AUTO_INCREMENT PRIMARY KEY,
    server_name VARCHAR(100),
    project_name VARCHAR(100),
    status VARCHAR(50)
);

INSERT INTO project_info (server_name, project_name, status)
VALUES (
    'ThreeTier-App-Server-A',
    'AWS Three-Tier Application',
    'Running'
);
