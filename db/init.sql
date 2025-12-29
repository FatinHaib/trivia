-- ===============================
-- Requests (already exists)
-- ===============================
CREATE TABLE IF NOT EXISTS requests_status (
    id SERIAL PRIMARY KEY,
    status VARCHAR(20) NOT NULL CHECK (status IN ('in_progress', 'done')),
    result TEXT
);

-- ===============================
-- Telegram users
-- ===============================
CREATE TABLE IF NOT EXISTS telegram_users (
    id SERIAL PRIMARY KEY,
    telegram_user_id BIGINT UNIQUE NOT NULL,
    username VARCHAR(255),
    first_name VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ===============================
-- Trivia games
-- ===============================
CREATE TABLE IF NOT EXISTS games (
    id SERIAL PRIMARY KEY,
    telegram_user_id BIGINT NOT NULL,
    score INTEGER DEFAULT 0,
    total_questions INTEGER NOT NULL,
    current_question INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    finished BOOLEAN DEFAULT FALSE,

    CONSTRAINT fk_user
        FOREIGN KEY (telegram_user_id)
        REFERENCES telegram_users (telegram_user_id)
        ON DELETE CASCADE
);

-- ===============================
-- User answers (optional but recommended)
-- ===============================
CREATE TABLE IF NOT EXISTS answers (
    id SERIAL PRIMARY KEY,
    game_id INTEGER NOT NULL,
    question_text TEXT NOT NULL,
    selected_answer TEXT NOT NULL,
    correct_answer TEXT NOT NULL,
    is_correct BOOLEAN NOT NULL,
    answered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_game
        FOREIGN KEY (game_id)
        REFERENCES games (id)
        ON DELETE CASCADE
);
