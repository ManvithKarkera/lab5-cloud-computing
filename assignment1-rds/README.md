# Lab 5 - Assignment 1: RDS PostgreSQL Deployment

## Overview
Deployed AWS RDS PostgreSQL and connected it to the existing Lab 4 EC2 application (Orchard Core CMS), replacing the local PostgreSQL instance used in Lab 4.

## Architecture
- **EC2 Instance:** t3.micro, Ubuntu 22.04, running Orchard Core CMS 3.0.1 on .NET 10
- **RDS Instance:** `lab5-orchardcore-db`, PostgreSQL, Free Tier (db.t3.micro), 20 GiB storage
- **Connectivity:** RDS is NOT publicly accessible; inbound traffic on port 5432 is restricted to the EC2 instance's Security Group only (no 0.0.0.0/0)
- **Reverse Proxy:** Nginx on port 80, forwarding to Kestrel on 127.0.0.1:5000

## Database Deployment Steps
1. Created RDS PostgreSQL instance (Standard create, Free Tier template)
2. Set Public access = No
3. Created dedicated security group (`lab5-rds-sg`) restricted to EC2's Security Group ID only
4. Created initial database `lab5_orchard_rds`
5. Migrated Lab 4's local PostgreSQL data via `pg_dump` / `psql` restore into RDS
6. Updated Orchard Core's `appsettings.json` connection string to point to the RDS endpoint

## Connection String (redacted)
See `appsettings.sample.json` in this folder. Format:
Host=<rds-endpoint>;Port=5432;Database=lab5_orchard_rds;Username=orchardadmin;Password=<REDACTED>

## CRUD Demonstration
All CRUD operations were performed through the running Orchard Core web application (not directly via SQL), proving the EC2 app works correctly against RDS:
- **Create:** Published new "Recipe" content item
- **Read:** Verified item appears in Content Items list and public view
- **Update:** Edited and republished the item
- **Delete:** Removed the item and confirmed it no longer appears

## Security
- RDS security group inbound rule: port 5432, source = EC2 Security Group ID only
- No public accessibility on the RDS instance
- Master credentials stored only in the application's local config file, not committed to source control

## Evidence
See accompanying screenshots / PDF report for:
- RDS "Available" status
- Security group configuration
- CRUD operation results
- App running post-migration
