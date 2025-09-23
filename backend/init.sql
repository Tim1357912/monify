"""Database initialization script"""
CREATE DATABASE family_finance;
CREATE USER finance_user WITH ENCRYPTED PASSWORD 'finance_password';
GRANT ALL PRIVILEGES ON DATABASE family_finance TO finance_user;

-- Grant additional permissions
GRANT ALL ON SCHEMA public TO finance_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO finance_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO finance_user;

-- Create extension for UUID generation
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";