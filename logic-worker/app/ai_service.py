import logging
import os
import json
from typing import List, Dict, Any

from openai import OpenAI

log = logging.getLogger("ai_service")


class AIService:
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            log.warning(
                "OPENAI_API_KEY not set - AI service will return mock quiz instead."
            )
            self.client = None
        else:
            self.client = OpenAI(api_key=api_key)

    def _mock_quiz(self, user_text: str, num_questions: int) -> str:
        """
        Fallback quiz generation when OpenAI is not configured.

        Returns a simple mock quiz as a JSON string, so the system
        remains functional for development and testing.
        """
        questions: List[Dict[str, Any]] = []
        for i in range(1, num_questions + 1):
            questions.append(
                {
                    "question": f"Mock question {i} about your text.",
                    "correct_answer": "Correct answer",
                    "wrong_answers": [
                        "Wrong option 1",
                        "Wrong option 2",
                        "Wrong option 3",
                    ],
                }
            )
        return json.dumps({"questions": questions}, ensure_ascii=False)

    def generate_quiz(self, user_text: str, num_questions: int = 5) -> str:
        """
        Generate a trivia quiz based on the given text.

        Returns a JSON string with the structure:

        {
          "questions": [
            {
              "question": "string",
              "correct_answer": "string",
              "wrong_answers": ["string", "string", "string"]
            },
            ...
          ]
        }
        """
        if not self.client:
            return self._mock_quiz(user_text, num_questions)

        system_role = (
            "You are a trivia quiz generator. "
            "Given a text, you create multiple-choice questions (MCQs) "
            "that test understanding of the text."
        )

        user_message = f"""
        Create a trivia quiz in JSON format based on the following text.

        Text:
        \"\"\"{user_text}\"\"\"

        Requirements:
        - Create exactly {num_questions} questions.
        - Each question MUST have:
          - "question": the question text
          - "correct_answer": one correct answer
          - "wrong_answers": an array of exactly 3 plausible but incorrect answers
        - Return ONLY valid JSON with this structure:
        {{
          "questions": [
            {{
              "question": "string",
              "correct_answer": "string",
              "wrong_answers": ["string", "string", "string"]
            }},
            ...
          ]
        }}
        """

        try:
            response = self.client.chat.completions.create(
                model="gpt-4.1-mini",
                messages=[
                    {"role": "system", "content": system_role},
                    {"role": "user", "content": user_message},
                ],
                temperature=0.7,
                max_tokens=800,
            )

            result_text = response.choices[0].message.content
            log.info("AI quiz generated successfully")
            return result_text

        except Exception as e:
            log.error(f"Error calling OpenAI API: {e}")
            # In case of any error, fall back to a mock quiz
            return self._mock_quiz(user_text, num_questions)
