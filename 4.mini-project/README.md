# 📚 Vocabulary Flashcard Builder | Generative AI

An AI-powered vocabulary learning application built using **Python, Streamlit, Groq API, and Pandas**. The application transforms a simple vocabulary word list into interactive flashcards, contextual example sentences, synonyms, antonyms, and revision quizzes.

Designed to help students preparing for aptitude examinations, placement tests, and verbal ability assessments improve their English vocabulary effectively.

https://motnovanexus462.streamlit.app/
---

## 🎯 Project Objective

The main objective of this project is to simplify vocabulary learning through Generative AI.

Users can upload a CSV file containing English vocabulary words and their meanings. The application generates personalized learning materials while ensuring that AI-generated examples remain consistent with the meanings provided in the dataset.

---

## ✨ Key Features

- **📂 CSV Upload:** Upload and preview vocabulary datasets.
- **🃏 Interactive Flashcards:** Generate flip-style flashcards displaying words and their meanings.
- **✍️ Example Sentences:** Generate two contextual example sentences for every selected word.
- **🔄 Synonyms & Antonyms:** Generate synonyms and antonyms in structured JSON format.
- **📝 Revision Quiz:** Create fill-in-the-blank quizzes to test vocabulary knowledge.
- **📊 Learning Progress Tracker:** Mark words as learned and monitor learning progress.
- **🎚️ Difficulty Filtering:** Filter unlearned vocabulary by Basic, Intermediate, and Advanced levels.
- **📥 CSV Download:** Download the updated vocabulary dataset with learning progress.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Interactive web application |
| Groq API | Generative AI integration |
| Pandas | Dataset processing and analysis |
| CSV | Vocabulary dataset storage |

---

## 📁 Project Structure

```text
Vocabulary-Flashcard-Builder/
│
├── app.py
├── requirements.txt
├── README.md
├── .env.example
├── test-log.md
│
├── data/
│   └── word_list.csv
│
└── prompts/
    ├── example_sentences.txt
    ├── synonyms_antonyms.txt
    └── quiz_generation.txt
```

---

## 📊 Dataset Description

The application uses a CSV dataset named `word_list.csv` containing at least 60 vocabulary records.

| Column | Description |
|---|---|
| word | English vocabulary word |
| part_of_speech | Noun, Verb, Adjective, etc. |
| meaning | Short dictionary-based meaning |
| level | Basic / Intermediate / Advanced |
| learned | Yes / No |

**Dataset Source:** Synthetic or publicly available vocabulary data (e.g., Kaggle).

---

## ⚙️ AI Workflow

The application follows a structured AI-powered learning workflow:

1. **Dataset Upload:** Users upload a vocabulary CSV file.
2. **Data Validation:** Pandas validates the required columns and processes the dataset.
3. **Word Selection:** Users select vocabulary words based on difficulty level and learning status.
4. **AI Processing:** Selected vocabulary information is sent to the Groq API.
5. **Content Generation:** The AI generates contextual example sentences, synonyms, antonyms, and fill-in-the-blank questions.
6. **Meaning Verification:** The meaning used by the AI is compared against the original CSV meaning to identify mismatches.
7. **Interactive Learning:** Generated content is displayed through flashcards and revision quizzes.
8. **Progress Tracking:** Users mark words as learned and download the updated CSV file.

---

## 🧠 Generative AI Implementation

The Groq API is used to generate vocabulary learning content.

### AI Prompt Design

**1. Example Sentence Generation**

Generate exactly two example sentences using the given vocabulary word. Both sentences must follow the meaning supplied in the CSV dataset. Return the meaning used by the AI for verification.

**2. Synonyms and Antonyms**

Generate relevant synonyms and antonyms for the given word and return the result in valid JSON format.

**3. Quiz Generation**

Create fill-in-the-blank questions from the selected vocabulary words. Ensure that each question has the correct answer based on the supplied meaning.

### Critical AI Rule

AI-generated example sentences must use the exact intended meaning provided in the uploaded dataset, rather than another possible meaning of the word.

---

## 🔐 Environment Setup

The Groq API key is stored securely using environment variables.

Create a `.env` file in the project directory:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Alternatively, configure the key through Streamlit secrets:

```toml
GROQ_API_KEY = "your_groq_api_key_here"
```

**Important:** Never upload your actual API key or `.env` file to GitHub.

---

## 🚀 Installation and Execution

### Step 1: Clone the Repository

```bash
git clone https://github.com/your-username/your-repository-name.git
```

### Step 2: Navigate to the Project

```bash
cd your-repository-name
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure the Groq API Key

Add your Groq API key to the `.env` file or Streamlit secrets.

### Step 5: Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

---

## 🧪 Testing and Validation

The application is tested using at least 10 test inputs to evaluate functionality and reliability.

Testing includes:

- Valid CSV file upload.
- Empty CSV file handling.
- Missing required columns.
- Words with multiple meanings (e.g., Bank).
- Misspelled vocabulary words.
- Example sentence meaning consistency.
- Synonym and antonym generation.
- Quiz answer correctness.
- Learning progress updates.
- Updated CSV download.

Test results and observations are maintained in `test-log.md`.

---

## 🛡️ Responsible AI Practices

- Validate AI-generated content against the original vocabulary meaning.
- Verify synonyms against a trusted dictionary for 10 words.
- Avoid offensive or inappropriate example sentences.
- Do not upload personal or confidential information.
- Handle API errors and invalid AI responses with clear user messages.
- Keep API credentials secure.

---

## 📈 Future Enhancements

- User login and personalized learning profiles.
- Daily vocabulary challenges.
- Vocabulary learning statistics and visual analytics.
- Spaced repetition for better memory retention.
- Text-to-speech pronunciation support.
- Multiple language
