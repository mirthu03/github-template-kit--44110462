import streamlit as st
import pandas as pd
import os
import io
import json
import hashlib
from datetime import date
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

# Spelling validation is optional at startup so the app can still open
# if the package has not yet been installed.
try:
    from spellchecker import SpellChecker
    spell_checker = SpellChecker()
except ImportError:
    spell_checker = None


def get_spelling_suggestion(word):
    """Return a likely correction, or None when no issue is detected."""
    if spell_checker is None:
        return None

    cleaned_word = str(word).strip().lower()

    # This check is intended for single vocabulary words.
    if not cleaned_word or not cleaned_word.isalpha():
        return None

    if spell_checker.known([cleaned_word]):
        return None

    suggestion = spell_checker.correction(cleaned_word)

    if suggestion and suggestion.lower() != cleaned_word:
        return suggestion

    return None


# ==================================================
# PAGE SETTINGS
# ==================================================

st.set_page_config(
    page_title="MotNova Nexus",
    page_icon="🧠",
    layout="wide"
)


# ==================================================
# GROQ AI CONNECTION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env", override=True)

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    st.error("Groq API key not found. Check your .env file.")
    st.stop()

client = Groq(api_key=api_key)

st.success("✅ Groq AI connected successfully!")


# ==================================================
# AI FUNCTION 1: EXAMPLE SENTENCES
# ==================================================


def generate_examples(word, meaning):
    prompt = f"""
You are a careful English vocabulary teacher helping students
learn English correctly.

Target word: {word}
Exact required meaning: {meaning}

Your task:
Generate exactly 2 natural and simple example sentences.

IMPORTANT RULES:
1. Use the target word in both sentences.
2. Both sentences MUST demonstrate the exact required meaning.
3. Never use a different meaning of the target word.
4. Do not create sentences that are ambiguous.
5. Make each sentence grammatically correct.
6. Use simple English suitable for students.
7. Do not use offensive, harmful, or inappropriate content.
8. Do not change or rewrite the required meaning.
9. Make the two sentences different from each other.
10. If the meaning is unclear, do not guess.

Return valid JSON only in this format:

{{
    "meaning_used": "{meaning}",
    "examples": [
        "First example sentence",
        "Second example sentence"
    ]
}}

Do not include explanations or Markdown.
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2
    )

    return response.choices[0].message.content

# ==================================================
# AI FUNCTION 2: SYNONYMS AND ANTONYMS
# ==================================================

def generate_synonyms_antonyms(word, meaning):
    prompt = f"""
You are an expert English vocabulary teacher.

Word: {word}
Meaning: {meaning}

Generate:
- 3 synonyms (similar words)
- 3 antonyms (opposite words)

Rules:
1. Consider only the given meaning.
2. Choose simple and relevant words.
3. Do not invent incorrect opposites.
4. Return valid JSON only.

Format:
{{
    "synonyms": ["word1", "word2", "word3"],
    "antonyms": ["word1", "word2", "word3"]
}}
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3
    )

    return response.choices[0].message.content


# ==================================================
# AI FUNCTION 3: FILL-IN-THE-BLANK QUIZ
# ==================================================

def generate_quiz_question(word, meaning):
    prompt = f"""
You are an English vocabulary teacher creating a beginner-friendly quiz.

Target word: {word}
Required meaning: {meaning}

Create exactly one fill-in-the-blank question that tests the target word
using ONLY the required meaning above.

Rules:
1. Write one natural, simple sentence and replace the target word with ____ .
2. Provide exactly four different answer options.
3. Include the target word exactly once in the options.
4. The correct_answer must exactly match the target word.
5. The other three options must be different words.
6. Do not reveal the answer in the question.
7. Return valid JSON only, with no Markdown fences or extra text.

Required JSON format:
{{
  "question": "The ____ helped the lost child find the way.",
  "options": ["guide", "...", "...", "..."],
  "correct_answer": "{word}",
  "explanation": "A short explanation based on this meaning: {meaning}"
}}
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3
    )

    return response.choices[0].message.content


# ==================================================
# DATA SETTINGS
# ==================================================

DATA_PATH = BASE_DIR / "data" / "word_list.csv"
DATA_PATH.parent.mkdir(parents=True, exist_ok=True)

required_columns = [
    "word",
    "part_of_speech",
    "meaning",
    "level"
]


# ==================================================
# WEBSITE HEADER
# ==================================================

st.title("🧠 MotNova Nexus")
st.subheader("Connect Words. Expand Worlds.")
st.write("Your AI-powered vocabulary learning companion.")
st.divider()


# ==================================================
# CSV UPLOAD AND MAIN APPLICATION
# ==================================================

st.header("📂 Upload Your Vocabulary")

uploaded_file = st.file_uploader(
    "Choose your vocabulary CSV file",
    type=["csv"]
)

try:
    if uploaded_file is not None:
        file_bytes = uploaded_file.getvalue()
        file_signature = hashlib.md5(file_bytes).hexdigest()

        if (
            st.session_state.get("file_signature") != file_signature
            or "vocabulary_df" not in st.session_state
        ):
            df = pd.read_csv(io.BytesIO(file_bytes))

            if not set(required_columns).issubset(df.columns):
                st.error("Missing required columns in CSV.")
                st.stop()

            if "learned" not in df.columns:
                df["learned"] = "No"

            if "learned_date" not in df.columns:
                df["learned_date"] = ""

            st.session_state["vocabulary_df"] = df
            st.session_state["file_signature"] = file_signature

    elif "vocabulary_df" not in st.session_state:
        if DATA_PATH.exists():
            df = pd.read_csv(DATA_PATH)

            if not set(required_columns).issubset(df.columns):
                st.error("Your word_list.csv has missing columns.")
                st.stop()

            if "learned" not in df.columns:
                df["learned"] = "No"

            if "learned_date" not in df.columns:
                df["learned_date"] = ""

            st.session_state["vocabulary_df"] = df

        else:
            st.info("Please upload your word_list.csv file.")
            st.stop()

    # ==================================================
    # LOAD DATAFRAME
    # ==================================================

    df = st.session_state["vocabulary_df"]

    if df.empty:
        st.warning("Your vocabulary dataset is empty.")
        st.stop()

    # Make sure the columns required for progress tracking exist.
    if "learned" not in df.columns:
        df["learned"] = "No"

    if "learned_date" not in df.columns:
        df["learned_date"] = ""

    # Keep the updated columns in Streamlit session state.
    st.session_state["vocabulary_df"] = df

    st.success("Vocabulary loaded successfully!")

    # ==================================================
    # LEARNING DASHBOARD
    # ==================================================

    total_words = len(df)

    learned_words = (
        df["learned"]
        .astype(str)
        .str.strip()
        .str.lower()
        .eq("yes")
        .sum()
    )

    remaining_words = total_words - learned_words

    st.divider()
    st.header("📊 Learning Dashboard")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Words", total_words)
    col2.metric("Learned Words", int(learned_words))
    col3.metric("Remaining Words", int(remaining_words))

    progress = learned_words / total_words if total_words else 0

    st.write("Your Learning Progress")
    st.progress(float(progress))
    st.write(f"{progress * 100:.1f}% completed")

    # ==================================================
    # DAILY LEARNING GOAL
    # ==================================================

    st.divider()
    st.header("🎯 Daily Learning Goal")

    daily_goal = st.selectbox(
        "Choose your daily target",
        [5, 10, 15],
        key="daily_goal"
    )

    today = date.today().isoformat()

    learned_today_mask = (
        df["learned"].astype(str).str.strip().str.lower().eq("yes")
        & df["learned_date"].astype(str).str.strip().eq(today)
    )

    learned_today = int(learned_today_mask.sum())

    st.metric("Words Learned Today", learned_today)

    daily_progress = min(learned_today / daily_goal, 1.0)

    st.write(f"Today's Target: {daily_goal} words")
    st.progress(float(daily_progress))

    st.write(
        f"{min(learned_today, daily_goal)} / {daily_goal} words completed"
    )

    if learned_today >= daily_goal:
        st.success("🎉 Congratulations! You completed today's goal!")
    else:
        st.info(
            f"You need {daily_goal - learned_today} more words "
            "to complete today's goal."
        )

    # ==================================================
    # EXPLORE VOCABULARY
    # ==================================================

    st.divider()
    st.header("📖 Explore Vocabulary")

   

    # Initialize flashcard state before applying the difficulty filter.
    if "card_index" not in st.session_state:
        st.session_state.card_index = 0
    if "show_meaning" not in st.session_state:
        st.session_state.show_meaning = False

    # ==================================================
    # DIFFICULTY LEVEL FILTER
    # ==================================================

    level_options = {
        "All Levels": None,
        "A1 - Beginner": "A1",
        "A2 - Elementary": "A2",
        "B1 - Intermediate": "B1",
        "B2 - Upper Intermediate": "B2"
    }

    selected_level = st.selectbox(
        "Choose Difficulty Level",
        list(level_options.keys()),
        key="difficulty_level"
    )

    selected_code = level_options[selected_level]

    # Reset the flashcard position when the selected level changes.
    if st.session_state.get("previous_level") != selected_level:
        st.session_state.card_index = 0
        st.session_state.show_meaning = False
        st.session_state.previous_level = selected_level

    filtered_df = df.copy()

    if selected_code is not None:
        normalized_levels = (
            filtered_df["level"]
            .astype(str)
            .str.strip()
            .str.upper()
        )
        filtered_df = filtered_df[
            normalized_levels == selected_code
        ].copy()

    # ==================================================
    # VOCABULARY FLASHCARDS
    # ==================================================

    st.divider()
    st.header("🃏 Vocabulary Flashcards")

    if len(filtered_df) > 0:
        if "card_index" not in st.session_state:
            st.session_state.card_index = 0

        if "show_meaning" not in st.session_state:
            st.session_state.show_meaning = False

        st.session_state.card_index %= len(filtered_df)

        card = filtered_df.iloc[st.session_state.card_index]

        st.subheader(f"Word: {card['word']}")
        st.write(f"Part of Speech: {card['part_of_speech']}")
        st.write(f"Difficulty: {card['level']}")

        # ==============================================
        # REVEAL MEANING
        # ==============================================

        if st.button("👀 Reveal Meaning", key="reveal_meaning"):
            st.session_state.show_meaning = True

        if st.session_state.show_meaning:
            st.info(card["meaning"])

            # ==========================================
            # AI EXAMPLES
            # ==========================================

            example_key = f"ai_examples_{card.name}"

            if st.button(
                "✨ Generate AI Examples",
                key=f"generate_examples_{card.name}"
            ):
                vocabulary_word = str(card["word"]).strip()

                if spell_checker is None:
                    st.error(
                        "Spelling checker is not installed. "
                        "Run: py -m pip install pyspellchecker"
                    )
                else:
                    spelling_suggestion = get_spelling_suggestion(vocabulary_word)

                    if spelling_suggestion:
                        st.warning(
                            f"Possible spelling mistake: **{vocabulary_word}**. "
                            f"Did you mean **{spelling_suggestion}**?"
                        )
                        st.info(
                            "Please correct the word in your CSV and upload "
                            "the corrected file before generating examples."
                        )
                    else:
                        with st.spinner("Generating example sentences..."):
                            try:
                                result = generate_examples(
                                    vocabulary_word,
                                    str(card["meaning"])
                                )

                                ai_data = json.loads(result)

                                if not isinstance(ai_data.get("examples"), list):
                                    raise ValueError(
                                        "AI response has no valid examples list."
                                    )

                                if len(ai_data["examples"]) != 2:
                                    raise ValueError(
                                        "AI must return exactly two example sentences."
                                    )

                                st.session_state[example_key] = ai_data

                            except Exception as e:
                                st.error(f"Groq error: {e}")

            # ==========================================
            # DISPLAY AI EXAMPLES
            # ==========================================

            if example_key in st.session_state:
                ai_data = st.session_state[example_key]

                st.subheader("🤖 AI Generated Examples")

                meaning_used = ai_data.get("meaning_used", "")

                if (
                    meaning_used.strip().lower()
                    != str(card["meaning"]).strip().lower()
                ):
                    st.warning(
                        "AI meaning differs from CSV meaning. Please review."
                    )

                examples = ai_data.get("examples", [])

                for i, sentence in enumerate(examples, 1):
                    st.write(f"**Example {i}:** {sentence}")

            # ==========================================
            # AI SYNONYMS AND ANTONYMS
            # ==========================================

            relation_key = f"word_relations_{card.name}"

            if st.button(
                "📚 Generate Synonyms & Antonyms",
                key=f"generate_relations_{card.name}"
            ):
                with st.spinner("Finding related words..."):
                    try:
                        result = generate_synonyms_antonyms(
                            str(card["word"]),
                            str(card["meaning"])
                        )

                        relation_data = json.loads(result)

                        if not isinstance(
                            relation_data.get("synonyms"), list
                        ):
                            raise ValueError(
                                "AI response has no valid synonyms list."
                            )

                        if not isinstance(
                            relation_data.get("antonyms"), list
                        ):
                            raise ValueError(
                                "AI response has no valid antonyms list."
                            )

                        st.session_state[relation_key] = relation_data

                    except Exception as e:
                        st.error(f"Groq error: {e}")

            # ==========================================
            # DISPLAY SYNONYMS AND ANTONYMS
            # ==========================================

            if relation_key in st.session_state:
                relation_data = st.session_state[relation_key]

                st.subheader("🔗 Synonyms")

                for word in relation_data.get("synonyms", []):
                    st.write(f"• {word}")

                st.subheader("↔️ Antonyms")

                for word in relation_data.get("antonyms", []):
                    st.write(f"• {word}")

            # ==========================================
            # MARK AS LEARNED
            # ==========================================

            if str(card["learned"]).strip().lower() == "yes":
                st.success("Already learned! ✅")

            else:
                if st.button(
                    "✅ Mark as Learned",
                    key=f"learned_{card.name}"
                ):
                    df.loc[card.name, "learned"] = "Yes"
                    df.loc[card.name, "learned_date"] = date.today().isoformat()

                    try:
                        df.to_csv(DATA_PATH, index=False)

                        st.session_state["vocabulary_df"] = df.copy()
                        st.session_state.show_meaning = False

                        st.success("Word marked as learned!")
                        st.rerun()

                    except PermissionError:
                        st.error(
                            "Cannot save CSV. Close word_list.csv "
                            "in Excel and try again."
                        )

        # ==============================================
        # PREVIOUS AND NEXT BUTTONS
        # ==============================================

        col1, col2 = st.columns(2)

        with col1:
            if st.button("⬅ Previous", key="previous_card"):
                st.session_state.card_index = (
                    st.session_state.card_index - 1
                ) % len(filtered_df)

                st.session_state.show_meaning = False
                st.rerun()

        with col2:
            if st.button("Next ➡", key="next_card"):
                st.session_state.card_index = (
                    st.session_state.card_index + 1
                ) % len(filtered_df)

                st.session_state.show_meaning = False
                st.rerun()

    else:
        st.warning("No vocabulary words available for this selection.")

    # ==================================================
    # FILL-IN-THE-BLANK QUIZ
    # ==================================================

    st.divider()
    st.header("🧩 Fill-in-the-Blank Quiz")
    st.write(
        "Test your vocabulary knowledge with an AI-generated sentence. "
        "Choose the correct word to complete the sentence."
    )

    if "quiz_score" not in st.session_state:
        st.session_state.quiz_score = 0
    if "quiz_attempts" not in st.session_state:
        st.session_state.quiz_attempts = 0
    if "quiz_data" not in st.session_state:
        st.session_state.quiz_data = None
    if "quiz_answered" not in st.session_state:
        st.session_state.quiz_answered = False

    score_col, attempts_col = st.columns(2)
    score_col.metric("Quiz Score", st.session_state.quiz_score)
    attempts_col.metric("Questions Answered", st.session_state.quiz_attempts)

    quiz_button_col1, quiz_button_col2 = st.columns(2)

    with quiz_button_col1:
        if st.button("🎲 Generate Quiz Question", key="generate_quiz_question"):
            with st.spinner("Groq AI is preparing your question..."):
                try:
                    if filtered_df.empty:
                        st.warning("No words are available for this difficulty level.")
                        st.stop()

                    quiz_word_row = filtered_df.sample(n=1).iloc[0]
                    quiz_word = str(quiz_word_row["word"]).strip()
                    quiz_meaning = str(quiz_word_row["meaning"]).strip()

                    raw_quiz = generate_quiz_question(quiz_word, quiz_meaning)
                    quiz_data = json.loads(raw_quiz)

                    question = str(quiz_data.get("question", "")).strip()
                    options = quiz_data.get("options", [])
                    correct_answer = str(
                        quiz_data.get("correct_answer", "")
                    ).strip()
                    explanation = str(
                        quiz_data.get("explanation", quiz_meaning)
                    ).strip()

                    if not question or "____" not in question:
                        raise ValueError(
                            "The AI question must contain a ____ blank. Please generate another question."
                        )
                    if not isinstance(options, list) or len(options) != 4:
                        raise ValueError(
                            "The AI must provide exactly four answer options."
                        )
                    options = [str(option).strip() for option in options]
                    if len(set(option.lower() for option in options)) != 4:
                        raise ValueError("The answer options must be different.")
                    if correct_answer.lower() != quiz_word.lower():
                        raise ValueError(
                            "The AI returned an unexpected correct answer. Please generate another question."
                        )
                    if not any(
                        option.lower() == correct_answer.lower()
                        for option in options
                    ):
                        raise ValueError(
                            "The correct answer is missing from the options."
                        )

                    quiz_data["question"] = question
                    quiz_data["options"] = options
                    quiz_data["correct_answer"] = correct_answer
                    quiz_data["explanation"] = explanation
                    st.session_state.quiz_data = quiz_data
                    st.session_state.quiz_answered = False

                except json.JSONDecodeError:
                    st.error(
                        "Groq returned an invalid quiz format. Please generate another question."
                    )
                except Exception as e:
                    st.error(f"Unable to generate quiz question: {e}")

    with quiz_button_col2:
        if st.button("🔄 Reset Quiz Score", key="reset_quiz_score"):
            st.session_state.quiz_score = 0
            st.session_state.quiz_attempts = 0
            st.session_state.quiz_data = None
            st.session_state.quiz_answered = False
            st.rerun()

    if st.session_state.quiz_data is not None:
        quiz_data = st.session_state.quiz_data
        st.subheader("Complete the sentence:")
        st.info(quiz_data["question"])

        if not st.session_state.quiz_answered:
            question_key = hashlib.md5(
                quiz_data["question"].encode("utf-8")
            ).hexdigest()

            selected_answer = st.radio(
                "Choose the correct word:",
                quiz_data["options"],
                key=f"quiz_option_{question_key}"
            )

            if st.button("✅ Submit Answer", key=f"submit_quiz_{question_key}"):
                st.session_state.quiz_attempts += 1
                if selected_answer.strip().lower() == quiz_data[
                    "correct_answer"
                ].strip().lower():
                    st.session_state.quiz_score += 1
                    st.session_state.quiz_feedback = "correct"
                else:
                    st.session_state.quiz_feedback = "incorrect"
                st.session_state.quiz_answered = True
                st.rerun()

        else:
            if st.session_state.get("quiz_feedback") == "correct":
                st.success("🎉 Correct answer! Well done.")
            else:
                st.error(
                    "Not quite. The correct answer is: "
                    f"**{quiz_data['correct_answer']}**"
                )

            st.write(f"**Why?** {quiz_data['explanation']}")
            st.caption(
                f"Your score: {st.session_state.quiz_score} / "
                f"{st.session_state.quiz_attempts}"
            )
            st.info("Select **Generate Quiz Question** to try another word.")

    # ==================================================
    # DOWNLOAD UPDATED VOCABULARY CSV
    # ==================================================

    st.divider()
    st.header("⬇️ Download Your Updated Vocabulary")

    # Always create the download from the latest dataframe in session state.
    latest_df = st.session_state.get("vocabulary_df", df).copy()
    csv_data = latest_df.to_csv(index=False).encode("utf-8-sig")

    st.download_button(
        label="📥 Download Updated CSV",
        data=csv_data,
        file_name="word_list_updated.csv",
        mime="text/csv",
        help="Download your vocabulary list, including learned status and dates."
    )

except Exception as e:
    st.error(f"Unable to process vocabulary: {e}")
