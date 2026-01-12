/*
Quick Setup Script for Advanced E-Commerce DBMS Project

This script sets up the database by running all SQL scripts in order.
Run this script after creating the database.

Usage:
  psql -U postgres -d ecommerce_dbms -f setup_database.sql

For MySQL, run each script separately and adjust syntax.
*/

-- Run schema creation
\i sql_scripts/01_schema.sql

-- Insert sample data
\i sql_scripts/02_sample_data.sql

-- Add cursor examples
\i sql_scripts/03_cursors_examples.sql

-- Verify installation
SELECT 'Database setup completed successfully!' AS status;
SELECT COUNT(*) AS table_count FROM information_schema.tables WHERE table_schema = 'public';
SELECT COUNT(*) AS trigger_count FROM information_schema.triggers WHERE trigger_schema = 'public';
SELECT COUNT(*) AS function_count FROM information_schema.routines WHERE routine_schema = 'public' AND routine_type = 'FUNCTION';










