# SyncStream — Async Data Ingestion Service

SyncStream is a backend service built with FastAPI that ingests data from an external API, validates and normalizes it, stores it in MongoDB, and exposes query endpoints with pagination, filtering, and sorting.

The system is designed to handle repeated sync operations safely using idempotent database updates and indexed queries.

## Architecture

External API
- Validation & Normalization (Pydantic)
- Idempotent Upsert (MongoDB)
- Indexed Storage
- Query APIs

## Tech Stack

- FastAPI
- MongoDB (Motor — async driver)
- Pydantic
- httpx
- Python logging
- Uvicorn

## Features

Data Synchronization

- Asynchronous data fetching from external API
- Schema validation and normalization
- Idempotent upsert operations to avoid duplicate records
- Bulk database writes for efficiency
- Unique indexing on key fields

Query API

- Pagination (page, limit)
- Filtering by fields (e.g., user_id)
- Sorting (sort_by, order)
- Total pages calculation for client-side navigation
- Index optimization for faster queries