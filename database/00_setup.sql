-- Creates the project database and a login the Python app will use.
CREATE DATABASE EduQualityDB;
GO

CREATE LOGIN edu_app WITH PASSWORD = 'EduQuality#2026';
GO

USE EduQualityDB;
GO

CREATE USER edu_app FOR LOGIN edu_app;
ALTER ROLE db_owner ADD MEMBER edu_app;   -- full rights on this DB only (fine for a local project)
GO