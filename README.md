# 🎮 AI-Powered Trivia Telegram Bot

An end-to-end AI-powered trivia game built with Python and a microservices architecture.
Users send text to a Telegram bot, receive AI-generated trivia questions, answer them via inline buttons, and get real-time scoring.

---

## 🚀 Features
- AI-generated trivia questions using OpenAI
- Interactive Telegram Bot with inline keyboards
- Asynchronous processing using Kafka
- Per-user game state and scoring
- Persistent storage with PostgreSQL
- Fully containerized with Docker & Docker Compose

---

## 🧱 Architecture Overview

- **Telegram Bot** – Handles user interaction
- **API Server (FastAPI)** – Receives requests and manages game state
- **Logic Worker** – Consumes Kafka messages and generates trivia using OpenAI
- **Kafka + Zookeeper** – Async message queue
- **PostgreSQL** – Persistent storage

---

## 🛠 Tech Stack
- Python
- FastAPI
- Telegram Bot API
- OpenAI API
- Apache Kafka
- PostgreSQL
- Docker & Docker Compose

---

## ⚙️ Environment Setup

Create a `.env` file based on the example:

```bash
cp .env.example .env
