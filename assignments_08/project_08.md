# Week 8 Project

## Part A: Supabase Setup

I successfully created my python200 project in Supabase and set up both the weather_raw and weather_enriched tables. I saved my credentials in my .env file and added it to .gitignore to prevent them from being committed.

# Week 8 Project

## Part A: Supabase Setup

I successfully created my python200 project in Supabase and set up both the weather_raw and weather_enriched tables. I saved my credentials in my .env file and added it to .gitignore to prevent them from being committed.

## Part B: Cloud Cost Analysis

### Scenario A - Lightweight Compute

- EC2 t3.micro: $1.66/month
- Total: $1.66/month

### Scenario B - Heavy Analytics Workload

- EC2 p3.2xlarge: $2,233.80/month
- RDS db.m5.large: $132.24/month
- S3 Standard (1 TB): $23.55/month
- Total: $2,389.59/month

Both scenarios use US East (N. Virginia). For RDS, I selected PostgreSQL, Single-AZ deployment, On-Demand pricing, and 20 GB of SSD storage.

I was surprised by how inexpensive the lightweight instance was compared to the heavy analytics workload. The GPU alone accounted for most of the cost. This shows that GPU instances should only be used when the workload requires that much computing power and should be shut down when they are no longer needed.

## Video

Video link: https://youtu.be/5bGq4jfN4nE

