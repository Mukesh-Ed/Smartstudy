# 🎓 Student Study Planner

An AI-powered, interactive study scheduling and productivity application built with **Python** and **Streamlit**. The app features a premium dark-themed layout using **glassmorphic design aesthetics**, custom visualizations, and integrated productivity tools like a Pomodoro focus timer.

Designed as an educational project, the codebase demonstrates core software engineering fundamentals, specifically utilizing **Lists**, **Dictionaries**, and **Functions** to solve the problem of effective time allocation.

---

## 📝 Problem Statement
Students often struggle to allocate study time effectively. Without structure, they tend to cram or neglect weak subjects. This application resolves that by dynamically calculating a balanced schedule that prioritizes weak areas while maintaining active review for stronger subjects.

---

## ✨ Features

* **📂 Interactive Setup & Planner**:
  - Add your subjects and tag your current proficiency level (**Weak**, **Medium**, or **Strong**).
  - Use a dynamic slider to specify your **total weekly target study hours**.
  - Dynamic weight multipliers automatically prioritize study time for weaker areas.
* **📅 Personalized Weekly Schedule**:
  - Generates a clean study grid showing morning, afternoon, and evening slots.
  - Color-coded study block indicators show active study periods and review blocks.
  - **CSV Export**: Exporter to download your weekly plan instantly for offline tracking.
* **✅ Weekly Progress Tracker**:
  - Interactive checklists to mark slots as completed.
  - Real-time gauge metrics showing **Total Sessions**, **Completed Sessions**, and **Overall Completion Progress**.
* **⏱️ Focus Pomodoro Timer**:
  - Embedded client-side Pomodoro timer running in the browser (doesn't trigger server-side Streamlit reloads).
  - Presets for **25-min Study**, **5-min Short Break**, and **15-min Long Break**.
  - Sound alarms and alerts when focus sessions are complete.
* **📊 Analytics Dashboard**:
  - Interactive Plotly bar chart displaying hours allocated per subject.
  - Donut chart representing time share across proficiency difficulty levels.
  - Metrics summaries for planned hours and weakest focus targets.
* **🧠 Programming Concepts Explorer**:
  - A built-in sidebar explaining how **Lists**, **Dictionaries**, and **Functions** are structured in the code to power the scheduling logic.

---

## 🎨 Design & Aesthetics
* **Glassmorphic Styling**: Translucent container borders (`backdrop-filter: blur()`) creating depth.
* **Ambient Background**: Layered dark theme on top of an education-related workspace design banner.
* **Curated Color Badges**: Indigo, Amber, and Emerald tones indicating subject levels.
* **Responsive Visualizations**: Responsive, custom Plotly charts styled to match the dark theme background.

---

## ⚙️ Installation & Getting Started

### Prerequisites
* Python 3.8 or higher installed.

### Setup Instructions

1. **Clone the repository**:
   ```bash
   git clone https://github.com/your-username/student-study-planner.git
   cd student-study-planner
   ```

2. **Install Dependencies**:
   Install pandas, plotly, and streamlit using `requirements.txt`:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the Application**:
   Start the Streamlit development server locally:
   ```bash
   streamlit run app.py
   ```

4. **Access the App**:
   Open your browser and navigate to the address shown in the terminal (usually `http://localhost:8501`).

---

## 📂 Project Structure
```
├── assets/
│   └── education_banner.jpg  # Generated education-themed page background banner
├── app.py                     # Main application codebase (UI layout, logic, styling)
├── requirements.txt           # Python package dependencies
└── README.md                  # Project documentation (this file)
```

---

## 🧠 Core Code Concepts Demonstrated

### 1. Lists
* Used to define iteration structures such as `DAYS_OF_WEEK` and `TIME_SLOTS` to fill the calendar grid.
* Tracks dynamic state arrays for subject items.

### 2. Dictionaries
* Weight coefficient map: `{"Weak": 1.5, "Medium": 1.0, "Strong": 0.5}`.
* Map of study allocations and schedule details.
* Nested weekly schedule grid mapping: `{day: {slot: subject}}`.

### 3. Functions
* `calculate_hour_allocation()`: Dynamically calculates study hour distribution based on weighted proficiency.
* `generate_weekly_schedule()`: Fits remaining hours systematically into day-by-day blocks.
