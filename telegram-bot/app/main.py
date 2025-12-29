import os
import requests
import asyncio
import logging
import json
import random

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
log = logging.getLogger(__name__)

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
API_BASE_URL = os.getenv("API_BASE_URL", "http://api-server:8000")


# -------------------- Commands --------------------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    context.user_data["state"] = "WAITING_FOR_TOPIC"

    await update.message.reply_text(
        "👋 Hi!\n"
        "I generate trivia games 🎯\n\n"
        "What topic would you like a trivia about?"
    )


# -------------------- Trivia Flow --------------------
async def send_question(
    message,
    context: ContextTypes.DEFAULT_TYPE,
    quiz: dict,
    question_index: int,
):
    questions = quiz.get("questions", [])

    log.info(f"Sending question index: {question_index}")

    if question_index >= len(questions):
        score = context.user_data.get("score", 0)
        total = context.user_data.get("total_questions", len(questions))

        await message.reply_text(
            f"🏁 Trivia finished! 🎉\n\n"
            f"✅ Correct answers: {score} / {total}\n\n"
            "What topic would you like a trivia about?"
        )

        context.user_data.clear()
        context.user_data["state"] = "WAITING_FOR_TOPIC"
        return

    q = questions[question_index]

    options = q.get("wrong_answers", []) + [q["correct_answer"]]
    random.shuffle(options)

    keyboard = [
        [InlineKeyboardButton(opt, callback_data=f"{question_index}|{opt}")]
        for opt in options
    ]

    await message.reply_text(
        f"🧠 Question {question_index + 1}:\n\n{q['question']}",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


async def handle_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data
    question_index_str, chosen_answer = data.split("|", 1)
    question_index = int(question_index_str)

    quiz = context.user_data.get("quiz")
    if not quiz:
        await query.message.reply_text("❌ Game state lost.")
        return

    question = quiz["questions"][question_index]
    correct_answer = question["correct_answer"]

    if chosen_answer == correct_answer:
        context.user_data["score"] += 1   # ✅ ADD THIS
        await query.message.reply_text("✅ Correct!")
    else:
        await query.message.reply_text(
            f"❌ Wrong!\nCorrect answer: {correct_answer}"
        )

    await send_question(
        query.message,
        context,
        quiz,
        question_index + 1,
    )

# -------------------- API Integration --------------------
async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    state = context.user_data.get("state", "WAITING_FOR_TOPIC")

    log.info(f"Received text from user: {user_text}")

    # Step 1: Waiting for topic
    if state == "WAITING_FOR_TOPIC":
        topic = user_text
        context.user_data["state"] = "GENERATING"

        await update.message.reply_text(
            f"⏳ Generating trivia about:\n"
            f"📌 {topic}\n\nPlease wait..."
        )

        try:
            response = requests.post(
                f"{API_BASE_URL}/generate_quiz",
                json={
                    "text": topic,
                    "num_questions": 5,
                },
                timeout=10,
            )
            response.raise_for_status()
        except Exception:
            log.exception("Failed to call API server")
            await update.message.reply_text(
                "❌ Failed to start trivia. Please try again."
            )
            context.user_data["state"] = "WAITING_FOR_TOPIC"
            return

        request_id = response.json().get("request_id")

        result = await wait_for_result(request_id)
        if not result:
            await update.message.reply_text(
                "❌ Trivia generation timed out."
            )
            context.user_data["state"] = "WAITING_FOR_TOPIC"
            return

        quiz_data = result.get("result")
        if not quiz_data:
            await update.message.reply_text("❌ Trivia result is empty.")
            context.user_data["state"] = "WAITING_FOR_TOPIC"
            return

        if isinstance(quiz_data, str):
            try:
                quiz = json.loads(quiz_data)
            except json.JSONDecodeError:
                await update.message.reply_text(
                    "❌ Failed to parse trivia result."
                )
                context.user_data["state"] = "WAITING_FOR_TOPIC"
                return
        elif isinstance(quiz_data, dict):
            quiz = quiz_data
        else:
            await update.message.reply_text(
                "❌ Invalid trivia result format."
            )
            context.user_data["state"] = "WAITING_FOR_TOPIC"
            return

        context.user_data["quiz"] = quiz
        context.user_data["score"] = 0
        context.user_data["total_questions"] = len(quiz.get("questions", []))
        context.user_data["state"] = "IN_GAME"

        # ✅ CORRECT CALL
        await send_question(update.message, context, quiz, 0)
        return


async def wait_for_result(request_id: int) -> dict | None:
    max_attempts = 10
    delay_seconds = 3

    for attempt in range(max_attempts):
        try:
            response = requests.get(
                f"{API_BASE_URL}/result/{request_id}",
                timeout=5,
            )
            response.raise_for_status()
            data = response.json()

            log.info(
                f"[POLL {attempt + 1}/{max_attempts}] "
                f"Request {request_id} status: {data.get('status')}"
            )

        except requests.HTTPError as e:
            log.exception(
                f"HTTP error while polling request {request_id}"
            )
            return None
        except Exception:
            log.exception(
                f"Unexpected error while polling request {request_id}"
            )
            return None

        if data.get("status") == "done":
            log.info(
                f"Trivia generation completed for request {request_id}"
            )
            return data

        await asyncio.sleep(delay_seconds)

    log.warning(
        f"Polling timed out for request {request_id}"
    )
    return None


# -------------------- App --------------------

def main():
    if not TELEGRAM_BOT_TOKEN:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is not set")

    log.info("Starting Telegram bot...")

    app = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    app.add_handler(CallbackQueryHandler(handle_answer))

    log.info("Bot is polling...")
    app.run_polling()


if __name__ == "__main__":
    main()
