-- =============================================================================
-- Microsoft Fabric & Databricks Delta Lakehouse DDL
-- Generated: 2026-10-23 23:08:01 IST
-- =============================================================================

-- 1. Create Schema / Database
CREATE DATABASE IF NOT EXISTS career_analytics;
USE career_analytics;

-- 2. Fact Applications
CREATE TABLE IF NOT EXISTS fact_applications
USING DELTA
LOCATION '/home/upc/every_thing_claude/powerbi_data/delta_lakehouse/fact_applications';

-- 3. Fact Cold Emails
CREATE TABLE IF NOT EXISTS fact_cold_emails
USING DELTA
LOCATION '/home/upc/every_thing_claude/powerbi_data/delta_lakehouse/fact_cold_emails';

-- 4. Dim Jobs
CREATE TABLE IF NOT EXISTS dim_jobs
USING DELTA
LOCATION '/home/upc/every_thing_claude/powerbi_data/delta_lakehouse/dim_jobs';

-- 5. Dim Contacts
CREATE TABLE IF NOT EXISTS dim_contacts
USING DELTA
LOCATION '/home/upc/every_thing_claude/powerbi_data/delta_lakehouse/dim_contacts';

-- 6. Dim Date
CREATE TABLE IF NOT EXISTS dim_date
USING DELTA
LOCATION '/home/upc/every_thing_claude/powerbi_data/delta_lakehouse/dim_date';
