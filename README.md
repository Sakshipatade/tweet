# Tweet API

A RESTful social media API built using FastAPI and PostgreSQL. It allows users to create accounts, authenticate, publish posts, and manage comments.

## Tech Stack
- Python
- FastAPI
- SQLAlchemy
- PostgreSQL
- Alembic
- Pydantic
- Bearer Token Authentication

## Features
- User registration and login
- Password hashing
- Token-based authentication with session management
- Create, read, update, and delete posts
- Add, view, update, and delete comments
- User profile management
- Database relationships and foreign key constraints
- Database migrations using Alembic

## Run Locally

1. Clone the repository:
   ```bash
   git clone https://github.com/Sakshipatade/tweet.git
   cd tweet
   ```

2. Install dependencies:
   ```bash
   uv sync
   ```

3. Configure your `.env` file:
   ```env
   DATABASE_URL=postgresql://username:password@localhost:5432/tweet_db
   ```

4. Run the application:
   ```bash
   uv run fastapi dev src/tweet/main.py
   ```

## API Documentation

Once the server is running:

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

