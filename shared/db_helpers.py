from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import Optional

from shared.models import TelegramUser, Game, Answer


def get_or_create_telegram_user(
    db: Session,
    telegram_id: int,
    username: Optional[str] = None,
    first_name: Optional[str] = None,
) -> TelegramUser:
    """
    Fetch existing Telegram user or create a new one.
    """

    user = (
        db.query(TelegramUser)
        .filter(TelegramUser.telegram_id == telegram_id)
        .one_or_none()
    )

    if user:
        return user

    user = TelegramUser(
        telegram_id=telegram_id,
        username=username,
        first_name=first_name,
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


def create_game(
    db: Session,
    user: TelegramUser,
    quiz_json: dict,
) -> Game:
    """
    Create a new trivia game for a user.
    """

    game = Game(
        user=user,
        quiz_json=quiz_json,
        status="in_progress",
        score=0,
        current_question_index=0,
    )

    db.add(game)
    db.commit()
    db.refresh(game)

    return game


def get_active_game(
    db: Session,
    user: TelegramUser,
) -> Optional[Game]:
    """
    Return the active game for a user, if exists.
    """

    return (
        db.query(Game)
        .filter(
            Game.telegram_user_id == user.id,
            Game.status == "in_progress",
        )
        .order_by(Game.created_at.desc())
        .first()
    )


def save_answer(
    db: Session,
    game: Game,
    question_index: int,
    chosen_answer: str,
    is_correct: bool,
) -> Answer:
    """
    Save an answer for a specific question.
    Prevents duplicate answers using DB constraint.
    """

    answer = Answer(
        game=game,
        question_index=question_index,
        chosen_answer=chosen_answer,
        is_correct=is_correct,
    )

    db.add(answer)

    if is_correct:
        game.score += 1

    game.current_question_index += 1

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise

    db.refresh(game)

    return answer
