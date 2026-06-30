import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import base64
import json
from datetime import datetime

# Set page config
st.set_page_config(
    page_title="SmartStudy | AI-Powered Student Study Planner",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ----------------------------------------------------
# 1. BASE64 IMAGE LOADER & CSS INJECTION FOR THEME
# ----------------------------------------------------
def get_base64_of_bin_file(bin_file):
    try:
        with open(bin_file, 'rb') as f:
            data = f.read()
        return base64.b64encode(data).decode()
    except FileNotFoundError:
        return ""

# Get the base64 string of our banner image
banner_base64 = get_base64_of_bin_file("assets/education_banner.jpg")

# Inject Custom CSS for premium glassmorphism layout, background, and dark styling
css_style = f"""
<style>
/* Background Image with Dark Tint Overlay */
.stApp {{
    background-image: linear-gradient(rgba(10, 12, 28, 0.88), rgba(10, 12, 28, 0.93)), url("data:image/jpg;base64,{banner_base64}");
    background-size: cover;
    background-position: center;
    background-attachment: fixed;
    color: #f3f4f6;
    font-family: 'Outfit', 'Inter', sans-serif;
}}

/* Sidebar Custom Styling */
section[data-testid="stSidebar"] {{
    background-color: rgba(13, 17, 35, 0.9) !important;
    border-right: 1px solid rgba(99, 102, 241, 0.2);
    backdrop-filter: blur(12px);
}}

/* Glassmorphic Container Cards - Targeting Streamlit's border wrappers */
div[data-testid="stVerticalBlockBorderWrapper"] {{
    background: rgba(25, 30, 60, 0.45) !important;
    border-radius: 16px !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    padding: 24px !important;
    margin-bottom: 24px !important;
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3) !important;
    backdrop-filter: blur(10px) !important;
    -webkit-backdrop-filter: blur(10px) !important;
}}

.glass-card-header {{
    background: linear-gradient(90deg, rgba(99, 102, 241, 0.2), rgba(168, 85, 247, 0.2));
    border-radius: 12px;
    padding: 12px 18px;
    margin-bottom: 20px;
    border-left: 5px solid #6366f1;
}}

.glass-card-header h4 {{
    margin: 0 !important;
    color: #ffffff !important;
    font-weight: 600;
}}

/* Headers and Titles styling */
.custom-title {{
    font-size: 2.8rem;
    font-weight: 800;
    background: linear-gradient(135deg, #a5b4fc 10%, #c084fc 50%, #818cf8 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 5px;
    text-shadow: 0px 4px 20px rgba(99, 102, 241, 0.25);
}}

.custom-subtitle {{
    font-size: 1.1rem;
    color: #9ca3af;
    margin-bottom: 30px;
}}

/* Styled Badges */
.badge {{
    display: inline-block;
    padding: 4px 10px;
    border-radius: 9999px;
    font-size: 0.75rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}}
.badge-weak {{ background-color: rgba(239, 68, 68, 0.2); color: #f87171; border: 1px solid rgba(239, 68, 68, 0.4); }}
.badge-medium {{ background-color: rgba(245, 158, 11, 0.2); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.4); }}
.badge-strong {{ background-color: rgba(16, 185, 129, 0.2); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.4); }}

/* Inputs & UI adjustments */
div[data-baseweb="select"] {{
    background-color: rgba(17, 24, 39, 0.6) !important;
}}
div[role="presentation"] {{
    background-color: transparent !important;
}}

/* Tab Styling */
.stTabs [data-baseweb="tab-list"] {{
    gap: 12px;
    background-color: rgba(15, 23, 42, 0.4);
    padding: 8px;
    border-radius: 12px;
    border: 1px solid rgba(255, 255, 255, 0.05);
}}
.stTabs [data-baseweb="tab"] {{
    height: 48px;
    padding: 0px 24px;
    border-radius: 8px;
    font-weight: 600;
    color: #9ca3af;
    background-color: transparent;
    transition: all 0.3s ease;
}}
.stTabs [data-baseweb="tab"]:hover {{
    color: #e0e7ff;
    background-color: rgba(255, 255, 255, 0.05);
}}
.stTabs [aria-selected="true"] {{
    color: #ffffff !important;
    background-color: #6366f1 !important;
    box-shadow: 0 4px 14px 0 rgba(99, 102, 241, 0.4);
}}

/* Custom Scrollbar */
::-webkit-scrollbar {{
    width: 8px;
    height: 8px;
}}
::-webkit-scrollbar-track {{
    background: rgba(15, 23, 42, 0.3);
}}
::-webkit-scrollbar-thumb {{
    background: rgba(99, 102, 241, 0.4);
    border-radius: 4px;
}}
::-webkit-scrollbar-thumb:hover {{
    background: rgba(99, 102, 241, 0.6);
}}
</style>
"""
st.markdown(css_style, unsafe_allow_html=True)

# ----------------------------------------------------
# 2. SESSION STATE INITIALIZATION
# ----------------------------------------------------
if "subjects" not in st.session_state:
    st.session_state.subjects = [
        {"name": "Mathematics", "proficiency": "Weak"},
        {"name": "Physics", "proficiency": "Medium"},
        {"name": "Computer Science", "proficiency": "Strong"},
        {"name": "Literature", "proficiency": "Medium"}
    ]
if "total_hours" not in st.session_state:
    st.session_state.total_hours = 20
if "completed_sessions" not in st.session_state:
    st.session_state.completed_sessions = {}

DAYS_OF_WEEK = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
TIME_SLOTS = ["Morning (09:00 - 11:00)", "Afternoon (14:00 - 16:00)", "Evening (19:00 - 21:00)"]

# ----------------------------------------------------
# 3. CORE SCHEDULING LOGIC (Lists, Dictionaries, Functions)
# ----------------------------------------------------
def calculate_hour_allocation(subjects, total_hours):
    """
    Function: Allocates study hours using a dictionary of weights based on proficiency.
    Concepts Covered: Dictionaries, Lists, Functions.
    """
    weights = {
        "Weak": 1.5,
        "Medium": 1.0,
        "Strong": 0.5
    }
    
    total_weight = 0.0
    for sub in subjects:
        prof = sub.get("proficiency", "Medium")
        total_weight += weights.get(prof, 1.0)
        
    if total_weight == 0:
        return {}
        
    allocation = {}
    for sub in subjects:
        name = sub["name"]
        prof = sub["proficiency"]
        weight = weights.get(prof, 1.0)
        allocated = round((weight / total_weight) * total_hours, 1)
        allocation[name] = allocated
        
    return allocation

def generate_weekly_schedule(allocated_hours, days, slots):
    """
    Function: Distributes allocated study hours evenly across all days by cycling,
              ensuring that study slots are spread out rather than packed into the first few days.
              Pads blocks to fill all slots, ensuring zero free time.
    Concepts Covered: Nested Dictionaries, Lists, Functions.
    """
    # Initialize schedule with "Free Time"
    schedule = {day: {slot: "Free Time" for slot in slots} for day in days}
    
    # Create a list of study blocks (each representing 2 hours of study)
    study_blocks = []
    
    # Sort subjects by allocated hours descending to schedule heavier subjects first
    sorted_allocations = sorted(allocated_hours.items(), key=lambda x: x[1], reverse=True)
    
    # Fill study_blocks list
    for sub, hours in sorted_allocations:
        num_blocks = int(hours // 2)
        for _ in range(num_blocks):
            study_blocks.append(sub)
        
        # Handle fractional remainders
        remainder = hours % 2
        if remainder >= 1.0:
            study_blocks.append(f"{sub} (Review)")
            
    # Pad the blocks if the count is less than the total available slots (21)
    total_slots = len(days) * len(slots)
    if sorted_allocations:
        while len(study_blocks) < total_slots:
            for sub, _ in sorted_allocations:
                study_blocks.append(sub)
                if len(study_blocks) >= total_slots:
                    break
                    
    if not study_blocks:
        return schedule
        
    # Assign blocks in a round-robin fashion across days, slot-by-slot.
    # We order the slot sequence as Morning -> Evening -> Afternoon.
    # This spaces out study sessions across the day if a day receives multiple blocks!
    slot_sequence = [slots[0], slots[2], slots[1]]  # Morning, Evening, Afternoon
    
    block_index = 0
    
    for slot in slot_sequence:
        for day in days:
            if block_index < total_slots and block_index < len(study_blocks):
                schedule[day][slot] = study_blocks[block_index]
                block_index += 1
            else:
                break
        if block_index >= total_slots:
            break
            
    return schedule

# Force total target hours to 42 to completely fill all 21 slots (7 days * 3 slots) with zero free time
st.session_state.total_hours = 42

# Calculate allocations & schedules
allocated_hours = calculate_hour_allocation(st.session_state.subjects, st.session_state.total_hours)
weekly_schedule = generate_weekly_schedule(allocated_hours, DAYS_OF_WEEK, TIME_SLOTS)


# ----------------------------------------------------
# 5. MAIN HEADER SECTION
# ----------------------------------------------------
st.markdown('<h1 class="custom-title">Student Study Planner</h1>', unsafe_allow_html=True)
st.markdown('<p class="custom-subtitle">Maximize your productivity by distributing your study hours based on subject difficulty.</p>', unsafe_allow_html=True)

# Tabs Navigation
tab_planner, tab_schedule, tab_tracker, tab_timer, tab_dashboard = st.tabs([
    "📂 Setup & Planner", 
    "📅 Weekly Schedule", 
    "✅ Progress Tracker", 
    "⏱️ Study Focus Timer", 
    "📊 Analytics Dashboard"
])

# ----------------------------------------------------
# TAB 1: SETUP & PLANNER
# ----------------------------------------------------
with tab_planner:
    with st.container(border=True):
        st.markdown('<div class="glass-card-header"><h4>Configure Subjects & Target Study Hours</h4></div>', unsafe_allow_html=True)
        
        col_input, col_list = st.columns([1, 1.2], gap="large")
        
        with col_input:
            st.markdown("##### 🚀 1. Adjust Planner Inputs")
            
            st.info("ℹ️ **Full Immersive Schedule Active**: Your study schedule is set to a full 42-hour weekly study block (all 21 slots allocated across Monday-Sunday) with zero free time.")
            st.session_state.total_hours = 42
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            st.markdown("##### ➕ 2. Add New Subject")
            with st.form("add_subject_form", clear_on_submit=True):
                new_sub_name = st.text_input("Subject Name:", placeholder="e.g. Chemistry, History...")
                new_sub_prof = st.selectbox("Your current proficiency:", ["Weak", "Medium", "Strong"])
                submit_btn = st.form_submit_button("Add to List")
                
                if submit_btn:
                    if new_sub_name.strip() == "":
                        st.error("Please enter a valid subject name!")
                    elif any(s["name"].lower() == new_sub_name.strip().lower() for s in st.session_state.subjects):
                        st.warning(f"'{new_sub_name}' is already in your subject list!")
                    else:
                        st.session_state.subjects.append({"name": new_sub_name.strip(), "proficiency": new_sub_prof})
                        st.success(f"Added {new_sub_name} successfully!")
                        st.rerun()

        with col_list:
            st.markdown("##### 📚 3. Current Subject List")
            
            if len(st.session_state.subjects) == 0:
                st.info("No subjects added yet. Add some subjects on the left to start planning!")
            else:
                for idx, sub in enumerate(st.session_state.subjects):
                    sub_col_name, sub_col_badge, sub_col_del = st.columns([2, 1, 0.5])
                    
                    badge_class = "badge-medium"
                    if sub["proficiency"] == "Weak":
                        badge_class = "badge-weak"
                    elif sub["proficiency"] == "Strong":
                        badge_class = "badge-strong"
                        
                    sub_col_name.markdown(f"<div style='padding-top:5px; font-weight: 500;'>{sub['name']}</div>", unsafe_allow_html=True)
                    sub_col_badge.markdown(f"<span class='badge {badge_class}'>{sub['proficiency']}</span>", unsafe_allow_html=True)
                    
                    if sub_col_del.button("🗑️", key=f"del_{idx}"):
                        deleted_name = st.session_state.subjects.pop(idx)
                        st.success(f"Removed {deleted_name['name']}")
                        st.rerun()
                
                st.markdown("""
                <div style="background-color: rgba(99,102,241,0.08); border-radius: 8px; padding: 12px; margin-top:20px; font-size: 0.9rem; border: 1px solid rgba(99,102,241,0.15);">
                    <strong>💡 Study Allocation Hint:</strong> Weaker subjects will be automatically allocated more study hours than Strong subjects to help you address your weak areas effectively!
                </div>
                """, unsafe_allow_html=True)

# ----------------------------------------------------
# TAB 2: GENERATED WEEKLY SCHEDULE
# ----------------------------------------------------
with tab_schedule:
    with st.container(border=True):
        st.markdown('<div class="glass-card-header"><h4>Your Personalized Study Schedule</h4></div>', unsafe_allow_html=True)
        
        if len(st.session_state.subjects) == 0:
            st.warning("Please add subjects in the Setup tab first to generate your schedule!")
        else:
            sched_rows = []
            for day in DAYS_OF_WEEK:
                row_data = {"Day": day}
                for slot in TIME_SLOTS:
                    row_data[slot] = weekly_schedule[day][slot]
                sched_rows.append(row_data)
            
            df_schedule = pd.DataFrame(sched_rows)
            
            st.markdown("##### 📅 Weekly Plan Grid")
            
            # Create a visually pleasing HTML table
            table_html = """
            <table style="width:100%; border-collapse: collapse; margin-top: 15px; margin-bottom: 20px; text-align: left; background-color: rgba(20,24,48,0.5);">
                <thead>
                    <tr style="background-color: rgba(99, 102, 241, 0.4); border-bottom: 2px solid rgba(255,255,255,0.1);">
                        <th style="padding: 12px; font-weight: 600; color: #ffffff;">Day</th>
                        <th style="padding: 12px; font-weight: 600; color: #ffffff;">Morning (09:00 - 11:00)</th>
                        <th style="padding: 12px; font-weight: 600; color: #ffffff;">Afternoon (14:00 - 16:00)</th>
                        <th style="padding: 12px; font-weight: 600; color: #ffffff;">Evening (19:00 - 21:00)</th>
                    </tr>
                </thead>
                <tbody>
            """
            
            for idx, row in df_schedule.iterrows():
                table_html += """
                <tr style="border-bottom: 1px solid rgba(255,255,255,0.06);">
                """
                table_html += f'<td style="padding: 12px; font-weight: 600; color: #a5b4fc;">{row["Day"]}</td>'
                for slot in TIME_SLOTS:
                    val = row[slot]
                    color = "#34d399" if val != "Free Time" and "Review" not in val else ("#f87171" if "Review" in val else "#6b7280")
                    font_weight = "bold" if val != "Free Time" else "normal"
                    table_html += f'<td style="padding: 12px; color: {color}; font-weight: {font_weight};">{val}</td>'
                table_html += "</tr>"
                
            table_html += "</tbody></table>"
            
            # Using st.html to render table natively without markdown indentation side effects
            st.html(table_html)
            
            # Export Schedule Feature
            csv = df_schedule.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Download Schedule as CSV",
                data=csv,
                file_name="study_schedule.csv",
                mime="text/csv"
            )

# ----------------------------------------------------
# TAB 3: PROGRESS TRACKER
# ----------------------------------------------------
with tab_tracker:
    with st.container(border=True):
        st.markdown('<div class="glass-card-header"><h4>Interactive Progress Tracker</h4></div>', unsafe_allow_html=True)
        
        if len(st.session_state.subjects) == 0:
            st.warning("Please add subjects in the Setup tab first!")
        else:
            st.write("Mark your scheduled study sessions as completed. Watch your progress grow!")
            
            total_slots = len(DAYS_OF_WEEK) * len(TIME_SLOTS)
            study_slots = 0
            completed_count = 0
            
            for day in DAYS_OF_WEEK:
                for slot in TIME_SLOTS:
                    subject_at_slot = weekly_schedule[day][slot]
                    if subject_at_slot != "Free Time":
                        study_slots += 1
                        key = f"{day}-{slot}"
                        if st.session_state.completed_sessions.get(key, False):
                            completed_count += 1
            
            progress_percentage = round((completed_count / study_slots) * 100) if study_slots > 0 else 0
            
            col_m1, col_m2, col_m3 = st.columns(3)
            with col_m1:
                st.metric("Total Study Slots scheduled", f"{study_slots} sessions")
            with col_m2:
                st.metric("Sessions Completed", f"{completed_count} sessions")
            with col_m3:
                st.metric("Overall Progress", f"{progress_percentage}%")
                
            st.progress(progress_percentage / 100)
            st.markdown("<br>", unsafe_allow_html=True)
            
            st.markdown("##### 📅 Check Completed Study Sessions:")
            col_slots = st.columns(3)
            
            for slot_idx, slot in enumerate(TIME_SLOTS):
                with col_slots[slot_idx]:
                    st.markdown(f"<div style='background-color: rgba(99,102,241,0.1); border-radius: 8px; padding: 10px; font-weight: bold; text-align: center; border: 1px solid rgba(99,102,241,0.25); color: #ffffff;'>{slot}</div>", unsafe_allow_html=True)
                    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
                    
                    for day in DAYS_OF_WEEK:
                        subject = weekly_schedule[day][slot]
                        if subject != "Free Time":
                            key = f"{day}-{slot}"
                            is_completed = st.checkbox(
                                f"**{day}**: {subject}", 
                                value=st.session_state.completed_sessions.get(key, False),
                                key=f"check_{key}"
                            )
                            st.session_state.completed_sessions[key] = is_completed
                        else:
                            st.markdown(f"<div style='padding: 5px 10px; font-size: 0.9rem; color: #4b5563; font-style: italic;'>{day}: Free Time</div>", unsafe_allow_html=True)

# ----------------------------------------------------
# TAB 4: FOCUS POMODORO TIMER
# ----------------------------------------------------
with tab_timer:
    with st.container(border=True):
        st.markdown('<div class="glass-card-header"><h4>Integrated Pomodoro Study Timer</h4></div>', unsafe_allow_html=True)
        
        if len(st.session_state.subjects) == 0:
            st.warning("Please add subjects in the Setup tab first!")
        else:
            col_t1, col_t2 = st.columns([1, 1.2], gap="large")
            
            with col_t1:
                st.markdown("##### ⏱️ Focus Control")
                study_subject = st.selectbox(
                    "Select a subject to focus on:",
                    [sub["name"] for sub in st.session_state.subjects]
                )
                
                prof_level = "Medium"
                for s in st.session_state.subjects:
                    if s["name"] == study_subject:
                        prof_level = s["proficiency"]
                        
                tips = {
                    "Weak": "🔴 **Active Recall & Focus**: For weak subjects, focus heavily on explaining concepts in your own words, solving practice equations, or doing flashcards. Take breaks seriously!",
                    "Medium": "🟡 **Practice & Review**: For medium subjects, balance theory revision with active practice. Spend 15 minutes reviewing notes and 10 minutes testing yourself.",
                    "Strong": "🟢 **Spaced Repetition & Teaching**: For strong subjects, do quick summary sessions, or try to 'teach' the concept out loud. Keep review efficient."
                }
                st.info(tips[prof_level])
                
            with col_t2:
                pomodoro_html = """
                <div id="pomodoro-app" style="font-family: 'Inter', sans-serif; text-align: center; color: #fff; background: rgba(17, 24, 39, 0.7); border-radius: 12px; padding: 20px; border: 1px solid rgba(255,255,255,0.08); box-shadow: 0 4px 20px rgba(0,0,0,0.4);">
                    <h3 style="margin-top: 0; color: #a5b4fc;">Pomodoro Timer</h3>
                    
                    <div style="display: flex; justify-content: center; gap: 10px; margin-bottom: 20px;">
                        <button onclick="setTimer(25, 'Study')" style="background: #6366f1; border: none; padding: 8px 16px; border-radius: 6px; color: white; cursor: pointer; font-weight: 600;">25 Min Study</button>
                        <button onclick="setTimer(5, 'Short Break')" style="background: #10b981; border: none; padding: 8px 16px; border-radius: 6px; color: white; cursor: pointer; font-weight: 600;">5 Min Break</button>
                        <button onclick="setTimer(15, 'Long Break')" style="background: #3b82f6; border: none; padding: 8px 16px; border-radius: 6px; color: white; cursor: pointer; font-weight: 600;">15 Min Break</button>
                    </div>
                    
                    <div style="font-size: 4rem; font-weight: bold; margin: 20px 0; font-family: monospace; color: #c084fc; letter-spacing: 2px;" id="timer-display">25:00</div>
                    <div id="status-label" style="font-weight: 600; text-transform: uppercase; font-size: 0.9rem; color: #9ca3af; margin-bottom: 20px;">Focus Mode: Study</div>
                    
                    <div style="display: flex; justify-content: center; gap: 15px;">
                        <button onclick="startTimer()" id="start-btn" style="background: #4f46e5; border: none; padding: 10px 24px; border-radius: 8px; color: white; cursor: pointer; font-weight: 600; font-size: 1rem;">Start</button>
                        <button onclick="pauseTimer()" id="pause-btn" style="background: #f59e0b; border: none; padding: 10px 24px; border-radius: 8px; color: white; cursor: pointer; font-weight: 600; font-size: 1rem; display: none;">Pause</button>
                        <button onclick="resetTimer()" style="background: #ef4444; border: none; padding: 10px 24px; border-radius: 8px; color: white; cursor: pointer; font-weight: 600; font-size: 1rem;">Reset</button>
                    </div>
                    
                    <audio id="alarm-sound" src="https://assets.mixkit.co/active_storage/sfx/2869/2869-84.wav" preload="auto"></audio>
                </div>
                
                <script>
                    let timer;
                    let timeLeft = 25 * 60;
                    let originalTime = 25 * 60;
                    let isRunning = false;
                    let mode = 'Study';
                    
                    const timerDisplay = document.getElementById('timer-display');
                    const statusLabel = document.getElementById('status-label');
                    const startBtn = document.getElementById('start-btn');
                    const pauseBtn = document.getElementById('pause-btn');
                    const alarmSound = document.getElementById('alarm-sound');
                    
                    function updateDisplay() {
                        let minutes = Math.floor(timeLeft / 60);
                        let seconds = timeLeft % 60;
                        timerDisplay.textContent = 
                            (minutes < 10 ? '0' : '') + minutes + ':' + 
                            (seconds < 10 ? '0' : '') + seconds;
                    }
                    
                    function setTimer(minutes, modeName) {
                        clearInterval(timer);
                        isRunning = false;
                        mode = modeName;
                        timeLeft = minutes * 60;
                        originalTime = minutes * 60;
                        statusLabel.textContent = "Focus Mode: " + modeName;
                        statusLabel.style.color = modeName === 'Study' ? '#f87171' : '#34d399';
                        updateDisplay();
                        startBtn.style.display = 'inline-block';
                        pauseBtn.style.display = 'none';
                    }
                    
                    function startTimer() {
                        if (isRunning) return;
                        isRunning = true;
                        startBtn.style.display = 'none';
                        pauseBtn.style.display = 'inline-block';
                        
                        timer = setInterval(() => {
                            timeLeft--;
                            updateDisplay();
                            
                            if (timeLeft <= 0) {
                                clearInterval(timer);
                                isRunning = false;
                                alarmSound.play();
                                statusLabel.textContent = "Completed! Take a break.";
                                startBtn.style.display = 'inline-block';
                                pauseBtn.style.display = 'none';
                                alert(mode + " session complete!");
                            }
                        }, 1000);
                    }
                    
                    function pauseTimer() {
                        clearInterval(timer);
                        isRunning = false;
                        startBtn.style.display = 'inline-block';
                        pauseBtn.style.display = 'none';
                    }
                    
                    function resetTimer() {
                        clearInterval(timer);
                        isRunning = false;
                        timeLeft = originalTime;
                        updateDisplay();
                        statusLabel.textContent = "Focus Mode: " + mode;
                        startBtn.style.display = 'inline-block';
                        pauseBtn.style.display = 'none';
                    }
                </script>
                """
                components.html(pomodoro_html, height=340)

# ----------------------------------------------------
# TAB 5: ANALYTICS DASHBOARD
# ----------------------------------------------------
with tab_dashboard:
    with st.container(border=True):
        st.markdown('<div class="glass-card-header"><h4>Study Dashboard & Time Allocation Insights</h4></div>', unsafe_allow_html=True)
        
        if len(st.session_state.subjects) == 0:
            st.warning("Please add subjects in the Setup tab first!")
        else:
            df_hours = pd.DataFrame(list(allocated_hours.items()), columns=["Subject", "Allocated Hours"])
            
            prof_dict = {sub["name"]: sub["proficiency"] for sub in st.session_state.subjects}
            df_hours["Proficiency"] = df_hours["Subject"].map(prof_dict)
            
            color_discrete_map = {
                'Weak': '#f87171',
                'Medium': '#fbbf24',
                'Strong': '#34d399'
            }
            
            col_chart1, col_chart2 = st.columns(2)
            
            with col_chart1:
                st.markdown("##### 📊 Study Hours Allocation per Subject")
                fig_bar = px.bar(
                    df_hours,
                    x="Subject",
                    y="Allocated Hours",
                    color="Proficiency",
                    color_discrete_map=color_discrete_map,
                    text="Allocated Hours",
                    labels={"Allocated Hours": "Hours / Week"}
                )
                fig_bar.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font_color="#f3f4f6",
                    showlegend=True,
                    margin=dict(l=10, r=10, t=20, b=10)
                )
                fig_bar.update_yaxes(gridcolor="rgba(255,255,255,0.05)")
                st.plotly_chart(fig_bar, use_container_width=True)
                
            with col_chart2:
                st.markdown("##### 🥧 Time Allocation Share by Proficiency")
                df_grouped = df_hours.groupby("Proficiency")["Allocated Hours"].sum().reset_index()
                fig_pie = px.pie(
                    df_grouped,
                    values="Allocated Hours",
                    names="Proficiency",
                    color="Proficiency",
                    color_discrete_map=color_discrete_map,
                    hole=0.4
                )
                fig_pie.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font_color="#f3f4f6",
                    margin=dict(l=10, r=10, t=20, b=10)
                )
                st.plotly_chart(fig_pie, use_container_width=True)
                
            st.markdown("<hr style='border-color: rgba(255,255,255,0.05);'>", unsafe_allow_html=True)
            col_stat1, col_stat2, col_stat3 = st.columns(3)
            
            total_planned_hours = df_hours["Allocated Hours"].sum()
            avg_study_hours = round(df_hours["Allocated Hours"].mean(), 1)
            weakest_subject = df_hours[df_hours["Proficiency"] == "Weak"]["Subject"].tolist()
            
            with col_stat1:
                st.metric("Total Hours Planned", f"{total_planned_hours} Hrs")
            with col_stat2:
                st.metric("Average Hours / Subject", f"{avg_study_hours} Hrs")
            with col_stat3:
                weakest_str = ", ".join(weakest_subject) if weakest_subject else "None"
                st.metric("Weakest Areas to Target", weakest_str)
