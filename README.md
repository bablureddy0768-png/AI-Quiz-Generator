# ⚡ AI Quiz Generator — Ultimate Edition

> Generate intelligent, gamified quizzes on **any topic** or from a **PDF document** using Groq's free Llama 3.3 AI — in seconds.

---

## ✨ Features

| Feature | Details |
|---|---|
| 🧠 AI-Powered | Llama 3.3 70B via Groq (free & fast) |
| 📄 PDF Upload | Extract and quiz from your own study material |
| 🎮 Gamification | Streaks, scoring, lifelines (50/50, Hint, Skip) |
| ⏱️ Speed Mode | Per-question countdown timer |
| 🗣️ Voice Readout | Web Speech API reads questions aloud |
| 🏆 Trophy Room | Local leaderboard with podium & rankings |
| 📥 Export PDF | Download full results report as PDF |
| 🌌 3D Background | Interactive Three.js particle scene |
| 🎯 3–10 Questions | Choose quiz length (3 / 5 / 8 / 10) |
| ⌨️ Keyboard Friendly | A/B/C/D to answer, Enter/Arrow keys to navigate |

---

## 🖥️ Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Vanilla HTML5 / CSS3 / JavaScript |
| 3D Visuals | Three.js |
| Confetti | canvas-confetti |
| Backend | Python 3.11 + FastAPI |
| AI Model | Llama 3.3 70B (via Groq API) |
| PDF Parsing | pypdf |
| PDF Export | ReportLab |

---

## 🚀 Quick Start

### 1. Clone the repo
```bash
git clone https://github.com/your-username/ai-quiz-generator.git
cd ai-quiz-generator
```

### 2. Set up the backend
```bash
cd backend
pip install -r requirements.txt
```

### 3. Add your Groq API key
Create a `.env` file inside the `backend/` folder:
```
GROQ_API_KEY=your_groq_api_key_here
```
Get a free key at: [console.groq.com](https://console.groq.com)

### 4. Start the backend
```bash
uvicorn main:app --reload
```
or double-click `start_backend.bat` on Windows.

### 5. Open the frontend
Open `frontend/index.html` directly in your browser — no server needed.

---

## 📁 Project Structure

```
ai-quiz-generator/
├── backend/
│   ├── main.py            # FastAPI routes
│   ├── quiz_ai.py         # Groq AI + fallback quiz logic
│   ├── generate_pdf.py    # PDF report generator
│   ├── requirements.txt   # Python dependencies
│   └── .env               # Your API key (not committed)
├── frontend/
│   └── index.html         # Full single-page app
└── README.md
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/generate-quiz` | Generate quiz from a topic |
| POST | `/generate-quiz-from-pdf` | Generate quiz from uploaded PDF |
| POST | `/export-pdf` | Download quiz results as PDF |

---

## 🧠 How It Works

1. User enters a topic or uploads a PDF
2. Frontend sends request to FastAPI backend
3. Backend crafts an optimized AI prompt and calls Groq
4. Groq returns structured JSON quiz questions
5. Frontend renders the interactive quiz with scoring and animations
6. On completion, results are saved to localStorage leaderboard and can be exported as PDF

---

## 📸 Screenshots

> *(Add screenshots or a screen recording GIF here to make your repo stand out!)*

---

## 📄 License

MIT — free to use, modify, and share.
