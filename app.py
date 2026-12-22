import streamlit as st
import pandas as pd
import json
import base64
from pathlib import Path
from dataclasses import dataclass

# ۱. تنظیمات صفحه
st.set_page_config(
    page_title="تقویم هوشمند برنامه‌ریزی",
    page_icon="🌸",
    layout="wide",
    initial_sidebar_state="expanded"
)

# تابعی برای خواندن امن فایل‌های عکس محلی
def load_img_b64(rel_path: str) -> str:
    p = Path(rel_path)
    if p.exists():
        return f"data:image/png;base64,{base64.b64encode(p.read_bytes()).decode()}"
    return ""

img_banner = load_img_b64("assets/banner_flower.png")
img_sidebar = load_img_b64("assets/sidebar_foliage.png")
img_empty = load_img_b64("assets/flower_single.png")

# ۲. استایل‌های مدرن و ارگانیک
st.markdown("""
<style>
    @import url('https://cdn.jsdelivr.net/gh/rastikerdar/shabnam-font@v5.6.1/dist/font-face.css');

    html, body, .stMarkdown, .stText, p, span, h1, h2, h3, h4, label {
        font-family: 'Shabnam', 'Vazirmatn', -apple-system, sans-serif !important;
        direction: rtl;
        text-align: right;
    }

    .stApp { background: #F3ECCE !important; color: #2F382B; }

    /* سایدبار زیتونی و ساختار عمودی منظم */
    section[data-testid="stSidebar"] {
        background-color: #6A653E !important;
        border-left: 1px solid #555030 !important;
    }
    section[data-testid="stSidebar"] h1, section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3, section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] label, section[data-testid="stSidebar"] span {
        color: #F8F5EE !important;
    }
    section[data-testid="stSidebar"] hr { border-color: rgba(248,245,238,.18) !important; margin: 12px 0 !important; }
    
    section[data-testid="stSidebar"] div[data-baseweb="slider"] div[role="slider"] {
        background-color: #D8A48F !important; border: 2px solid #FFFFFF !important;
    }
    section[data-testid="stSidebar"] div[data-baseweb="slider"] > div > div:first-child {
        background-color: #BA7770 !important;
    }

    /* فیلدهای ورودی کرم عاجی */
    .stTextInput input, .stNumberInput input, .stSelectbox [data-baseweb="select"] {
        background-color: #FAF4E6 !important;
        border: 1.5px solid #D1C5AD !important;
        border-radius: 12px !important;
        color: #363F30 !important;
        font-weight: 500 !important;
    }
    .stTextInput input:focus, .stNumberInput input:focus,
    .stSelectbox [data-baseweb="select"]:focus-within {
        border-color: #BA7770 !important;
        box-shadow: 0 0 0 2px rgba(186,119,112,.2) !important;
    }

    div[data-testid="stExpander"] {
        background-color: #FAF5E8 !important;
        border: 1px solid #D8CCB3 !important;
        border-radius: 16px !important;
        box-shadow: 0 4px 14px rgba(74,86,66,.05) !important;
    }

    /* دکمه‌ها */
    div.stButton > button {
        background: linear-gradient(135deg, #BA7770 0%, #A4635C 100%) !important;
        color: #FFFFFF !important; border-radius: 12px !important;
        padding: 10px 24px !important; border: none !important;
        font-weight: 600 !important;
        box-shadow: 0 4px 12px rgba(186,119,112,.25) !important;
        transition: all 0.2s ease;
    }
    div.stButton > button:hover {
        background: linear-gradient(135deg, #C7837C 0%, #B56E67 100%) !important;
        transform: translateY(-1px);
    }

    /* سربرگ */
    .top-crest {
        display: flex;
        justify-content: center;
        margin-bottom: -15px;
        filter: drop-shadow(0 4px 8px rgba(60,70,50,.08));
    }
    .top-crest img {
        max-width: 480px;
        width: 100%;
        height: auto;
    }

    .top-banner {
        background: linear-gradient(rgba(50,60,45,.75), rgba(50,60,45,.75)),
                    url('https://images.unsplash.com/photo-1563245372-f21724e3856d?w=1400&auto=format&fit=crop&q=80') center/cover;
        border-radius: 20px; padding: 24px 34px; color: #FFFDF9;
        margin-bottom: 22px; box-shadow: 0 8px 22px rgba(50,60,45,.12);
        display: flex; justify-content: space-between; align-items: center;
    }

    /* کارت‌های روزانه */
    .day-card {
        background: #FAF5E8; border-radius: 16px; overflow: hidden;
        border: 1px solid #D3C6AD; box-shadow: 0 4px 14px rgba(60,70,50,.06);
        display: flex; flex-direction: column; min-height: 290px;
    }
    .day-card-header {
        background-color: #6A653E; color: #F8F5EF; padding: 10px 14px;
        font-size: .92rem; font-weight: 700;
        display: flex; justify-content: space-between; align-items: center;
    }
    .day-card-body { padding: 12px; background-color: #FAF6EB; flex-grow: 1; }

    /* تسک‌ها */
    .task-badge-rose  { background-color:#F8ECE8; border-right:4px solid #BA7770; color:#4C2621;
                        border-radius:10px; padding:8px 10px; margin-bottom:8px; }
    .task-badge-olive { background-color:#ECEFE5; border-right:4px solid #6A653E; color:#2F3827;
                        border-radius:10px; padding:8px 10px; margin-bottom:8px; }
    .task-badge-gold  { background-color:#F5EEDD; border-right:4px solid #C49F52; color:#4F3C16;
                        border-radius:10px; padding:8px 10px; margin-bottom:8px; }
    .badge-title { font-weight:700; font-size:.88rem; margin-bottom:3px; }
    .badge-sub   { font-size:.78rem; opacity:.85; }

    .empty-day { text-align:center; padding:20px 0 10px; color:#8F896C; font-size:.85rem; }
    .empty-day img { max-width:70px; opacity:0.8; margin-bottom:6px; display:inline-block; }

    .cap-bar { background: #E4DCC5; border-radius: 6px; height: 6px; margin: 10px 0 2px; overflow: hidden; }
    .cap-bar-fill { height: 100%; border-radius: 6px; transition: width .3s; }

    .stat-card {
        background:#FAF5E8; border:1px solid #D8CCB3; border-radius:16px;
        padding:14px 18px; text-align:center;
    }
    .stat-value { font-size:1.5rem; font-weight:700; color:#6A653E; }
    .stat-label { font-size:.8rem; color:#8F896C; }
</style>
""", unsafe_allow_html=True)

# ۳. مدل داده
@dataclass
class Task:
    id: int
    title: str
    duration_hours: float
    deadline_day: int
    difficulty: str
    theme: str

# ۴. الگوریتم زمان‌بندی (EDD)
def schedule_tasks_edd(tasks, daily_capacities):
    sorted_tasks = sorted(tasks, key=lambda t: (t.deadline_day, t.duration_hours))
    schedule = {day: [] for day in daily_capacities}
    remaining = daily_capacities.copy()
    unallocated = []

    for task in sorted_tasks:
        placed = False
        for day in sorted(schedule):
            if day <= task.deadline_day and remaining[day] >= task.duration_hours:
                schedule[day].append(task)
                remaining[day] -= task.duration_hours
                placed = True
                break
        if not placed:
            for day in sorted(schedule):
                if remaining[day] >= task.duration_hours:
                    schedule[day].append(task)
                    remaining[day] -= task.duration_hours
                    placed = True
                    break
        if not placed:
            unallocated.append(task)

    return schedule, remaining, unallocated

day_names = ["شنبه", "یکشنبه", "دوشنبه", "سه‌شنبه", "چهارشنبه"]

if "tasks" not in st.session_state:
    st.session_state.tasks = [
        Task(1, "پیاده‌سازی عملگرهای الگوریتم ژنتیک", 2.5, 2, "تمرکز بالا", "rose"),
        Task(2, "تحلیل قیدهای ظرفیت زمانی روزانه", 1.5, 1, "متوسط", "olive"),
        Task(3, "توازن واریانس بار کاری هفتگی", 2.0, 3, "سنگین", "gold"),
        Task(4, "ارزیابی تجربی و زمان‌بندی تست", 1.0, 4, "سبک", "olive"),
    ]

# ---------- سایدبار ----------
with st.sidebar:
    st.markdown("### 🌿 تقویم هوشمند")
    st.write("برنامه‌ریزی هوشمند، زندگی آرام‌تر")
    st.markdown("---")
    st.markdown("### ⏱ ظرفیت زمانی روزانه")

    capacities = {
        i: st.slider(f"ساعت آزاد {day}", 0.0, 10.0, 4.0, 0.5, key=f"cap_{i}")
        for i, day in enumerate(day_names, start=1)
    }

    st.markdown("---")
    if img_sidebar:
        st.markdown(f"""
        <div style="text-align: center; padding: 5px 0;">
            <img src="{img_sidebar}" style="max-width: 140px; width: 100%; opacity: 0.95;">
        </div>
        """, unsafe_allow_html=True)
    st.caption("<div style='text-align:center;'>هر روز، قدمی به سوی آرامش 🌸</div>", unsafe_allow_html=True)

# ---------- سربرگ با تصویر تاج گل ----------
if img_banner:
    st.markdown(f"""
    <div class="top-crest">
        <img src="{img_banner}" alt="peony banner">
    </div>
    """, unsafe_allow_html=True)

st.markdown("""
<div class="top-banner">
    <div>
        <h2 style="margin:0; font-size:1.8rem; font-weight:700;">تقویم هوشمند برنامه‌ریزی</h2>
        <p style="margin:6px 0 0 0; opacity:.95; font-size:.95rem;">
            توزیع بار کاری و زمان‌بندی پویا با الهام از طبیعت و رنگ‌های ارگانیک</p>
    </div>
    <div style="background:rgba(255,255,255,.2); border-radius:12px; padding:8px 16px;">
        <span style="font-size:.9rem;">🌸 هفته فعال جاری</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ---------- فرم افزودن ----------
with st.expander("🌸 افزودن فعالیت جدید به تقویم", expanded=False):
    with st.form("form_add_task", clear_on_submit=True):
        c1, c2, c3 = st.columns([3, 2, 2])
        title = c1.text_input("عنوان کار", placeholder="مثلاً: مطالعه مقاله یا کدنویسی ماژول")
        duration = c2.number_input("مدت تخمینی (ساعت)", 0.5, 8.0, 1.5, 0.5)
        deadline = c3.selectbox("موعد نهایی", options=[1, 2, 3, 4, 5],
                                format_func=lambda x: f"تا پایان {day_names[x-1]}")

        d1, d2 = st.columns(2)
        difficulty = d1.selectbox("اولویت و فشار کار", ["سبک (روزمرّه)", "متوسط", "سنگین (تمرکز عمیق)"])
        style_label = d2.selectbox("نشانگر رنگی کارت",
                                   ["رز پودری (فوری و اولویت‌دار)", "سبز زیتونی (روتین و متمرکز)", "خاکی طلایی (بلندمدت)"])
        style_map = {"رز پودری (فوری و اولویت‌دار)": "rose",
                     "سبز زیتونی (روتین و متمرکز)": "olive",
                     "خاکی طلایی (بلندمدت)": "gold"}

        if st.form_submit_button("افزودن به برنامه"):
            if title.strip():
                new_id = (max((t.id for t in st.session_state.tasks), default=0) + 1)
                st.session_state.tasks.append(
                    Task(new_id, title.strip(), duration, deadline, difficulty, style_map[style_label])
                )
                st.toast(f"«{title.strip()}» اضافه شد ✅", icon="🌸")
                st.rerun()

# زمان‌بندی
schedule, rem_caps, unallocated = schedule_tasks_edd(st.session_state.tasks, capacities)

# کارت‌های آمار
total_hours = sum(t.duration_hours for t in st.session_state.tasks)
total_cap = sum(capacities.values())
free_hours = sum(rem_caps.values())

m1, m2, m3, m4 = st.columns(4)
m1.markdown(f"<div class='stat-card'><div class='stat-value'>{len(st.session_state.tasks)}</div><div class='stat-label'>فعالیت ثبت‌شده</div></div>", unsafe_allow_html=True)
m2.markdown(f"<div class='stat-card'><div class='stat-value'>{total_hours:g}</div><div class='stat-label'>ساعت کار کل</div></div>", unsafe_allow_html=True)
m3.markdown(f"<div class='stat-card'><div class='stat-value'>{total_cap:g}h</div><div class='stat-label'>ظرفیت هفتگی</div></div>", unsafe_allow_html=True)
m4.markdown(f"<div class='stat-card'><div class='stat-value'>{free_hours:g}h</div><div class='stat-label'>ساعت آزاد مانده</div></div>", unsafe_allow_html=True)

st.markdown("<div style='margin-bottom: 12px;'></div>", unsafe_allow_html=True)

# تقویم ۵ روزه
cal_cols = st.columns(5)
for i, col in enumerate(cal_cols, start=1):
    day_tasks = schedule[i]
    used_h = capacities[i] - rem_caps[i]
    total_cap_d = capacities[i]
    load_ratio = (used_h / total_cap_d) if total_cap_d > 0 else 0
    tag_color = "#BA7770" if load_ratio > 0.85 else "#6A653E"
    bar_color = "#BA7770" if load_ratio > 0.85 else ("#C49F52" if load_ratio > 0.6 else "#6A653E")

    badges = ""
    if day_tasks:
        for t in day_tasks:
            badges += f"""
            <div class="task-badge-{t.theme}">
                <div class="badge-title">{t.title}</div>
                <div class="badge-sub">⏳ {t.duration_hours:g} ساعت • {t.difficulty}</div>
            </div>"""
    else:
        empty_img_tag = f'<img src="{img_empty}"><br>' if img_empty else ""
        badges = f"""<div class="empty-day">{empty_img_tag}🌸 روز آزاد و استراحت</div>"""

    card_html = f"""
    <div class="day-card">
        <div class="day-card-header">
            <span>{day_names[i-1]}</span>
            <span style="background:{tag_color}; font-size:.75rem; padding:2px 8px; border-radius:8px;">
                {used_h:g}/{total_cap_d:g}h</span>
        </div>
        <div class="day-card-body">
            {badges}
            <div class="cap-bar">
                <div class="cap-bar-fill" style="width:{min(load_ratio*100, 100):.0f}%; background:{bar_color};"></div>
            </div>
        </div>
    </div>"""

    with col:
        st.markdown(card_html, unsafe_allow_html=True)