# Lab 5 - Assignment 2: DynamoDB CRUD API

## Overview
Since Lab 4 used a SQL database (PostgreSQL), this assignment implements the opposite database type: AWS DynamoDB (NoSQL). A lightweight FastAPI application was built and deployed on the same EC2 instance to demonstrate full CRUD operations against DynamoDB.

## Architecture
- **EC2 Instance:** Same instance as Lab 4/Assignment 1
- **DynamoDB Table:** `Lab5RecipesTable`
  - Partition Key: `recipe_id` (String)
  - Sort Key: `created_at` (String)
- **Application:** FastAPI (Python), running via Uvicorn as a systemd service (`dynamoapi.service`)
- **Reverse Proxy:** Nginx on port 8080, forwarding to Uvicorn on 127.0.0.1:8000
- **Access Control:** EC2 instance uses an attached IAM role (`EC2-DynamoDB-Lab5-Role`) for DynamoDB access — no hardcoded AWS access keys anywhere in the code or config

## API Endpoints
- `POST /recipes` — Create a new recipe
- `GET /recipes` — List all recipes
- `GET /recipes/{recipe_id}?created_at=...` — Get a single recipe
- `PUT /recipes/{recipe_id}?created_at=...` — Update a recipe
- `DELETE /recipes/{recipe_id}?created_at=...` — Delete a recipe

## Datatypes Demonstrated (5+ required)
Each recipe item includes:
| Field | DynamoDB Type |
|---|---|
| `name` | String (S) |
| `prep_time_minutes` | Number (N) |
| `is_vegetarian` | Boolean (BOOL) |
| `ingredients` | List (L) |
| `nutrition` | Map (M) |

## Security
- DynamoDB access is granted exclusively via the EC2 instance's IAM role
- No AWS access keys or secrets are hardcoded in `main.py` or any config file
- boto3 automatically uses the instance's IAM role credentials

## Deployment Steps
1. Created DynamoDB table with partition + sort key
2. Created IAM role with DynamoDB access, attached to EC2 instance
3. Built FastAPI CRUD app (`main.py`) using boto3
4. Ran as a systemd service (`dynamoapi.service`) for persistence
5. Configured Nginx (`nginx-dynamoapi.conf`) to reverse proxy port 8080 → 8000
6. Opened port 8080 in both the AWS Security Group and the host UFW firewall

## Base URL
`http://<ec2-public-ip>:8080`

## Evidence
See accompanying screenshots / PDF report for:
- DynamoDB table configuration
- IAM role attachment
- CRUD operation results (Create/Read/Update/Delete)
- Datatype proof (sample item JSON)
