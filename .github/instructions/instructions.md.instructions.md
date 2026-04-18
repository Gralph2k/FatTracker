# Project instructions

This is a beginner-friendly Python project for a Telegram bot.

## Project goal
Build a simple Telegram bot for personal fitness tracking:
- track meals
- track sleep
- track workouts
- later add calorie summaries and simple coaching tips

## Tech stack
- Python 3.11+
- aiogram
- python-dotenv
- SQLite in early stages
- local development on Windows with VS Code
- use polling, not webhook, in early development

## Coding style
- Write simple and readable code for a beginner
- Prefer small functions
- Add short comments only when they help understanding
- Explain non-obvious Python syntax
- Avoid overly clever abstractions
- Avoid complex design patterns unless explicitly requested

## Architecture rules
- Start with a minimal structure
- Keep Telegram handlers simple
- Separate bot handlers from storage logic when possible
- Do not introduce Docker, FastAPI, PostgreSQL, Redis, or Celery unless explicitly requested
- Do not introduce photo calorie recognition unless explicitly requested

## Response preferences
When suggesting code:
- explain what each file does
- explain where to put the code
- prefer one small step at a time
- if changing multiple files, list them clearly
- include run commands for Windows PowerShell when relevant

## Python preferences
- use async/await only where required by aiogram
- explain try/except blocks
- use .env for secrets
- do not hardcode Telegram tokens
- prefer beginner-friendly examples over production-grade complexity

## Current stage
Current goal is to build:
1. /start
2. /help
3. /sleep command
Then later add /meal and /workout.