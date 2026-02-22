import streamlit as st
import pandas as pd
from ortools.sat.python import cp_model
from enum import Enum
from dataclasses import dataclass
from typing import List, Dict
import os
import json

# --- חובה להיות הפקודה הראשונה של Streamlit ---
st.set_page_config(page_title="Beer Garden | Shift Manager", page_icon="🍺", layout="wide")

# --- קובץ שמירת הנתונים ---
AVAILABILITY_FILE = "availability.json"


# --- 1. מודלים (Models) ---
class Role(Enum):
    WAITER = "מלצר"
    BARTENDER = "ברמן"
    MANAGER = "אחמש"
    HOSTESS = "מארחת"


@dataclass
class Employee:
    name: str
    allowed_roles: List[Role]


@dataclass
class Shift:
    id: str
    name: str
    day: str
    shift_type: str
    required_roles: Dict[Role, int]


# --- 2. נתונים (Data) ---
EMPLOYEES_DB = [
    Employee(name="מיקיטה", allowed_roles=[Role.WAITER, Role.BARTENDER]),
    Employee(name="דין", allowed_roles=[Role.MANAGER]),
    Employee(name="דולב", allowed_roles=[Role.MANAGER]),
    Employee(name="שובל", allowed_roles=[Role.MANAGER]),
    Employee(name="אילון", allowed_roles=[Role.MANAGER]),
    Employee(name="אלן", allowed_roles=[Role.BARTENDER]),
    Employee(name="אורי", allowed_roles=[Role.BARTENDER]),
    Employee(name="דניאל", allowed_roles=[Role.BARTENDER]),
    Employee(name="דריה", allowed_roles=[Role.WAITER]),
    Employee(name="עילאי", allowed_roles=[Role.WAITER]),
    Employee(name="טובה", allowed_roles=[Role.WAITER]),
    Employee(name="אוראל", allowed_roles=[Role.WAITER]),
    Employee(name="מיה", allowed_roles=[Role.WAITER]),
    Employee(name="אמילי", allowed_roles=[Role.HOSTESS]),
    Employee(name="הדר", allowed_roles=[Role.HOSTESS]),
    Employee(name="ליאור", allowed_roles=[Role.HOSTESS]),
    Employee(name="ים", allowed_roles=[Role.HOSTESS]),
]

WEEK_SHIFTS = [
    Shift(id="sun_full", name="ראשון", day="Sunday", shift_type="Evening",
          required_roles={Role.MANAGER: 1, Role.BARTENDER: 2, Role.WAITER: 3, Role.HOSTESS: 1}),
    Shift(id="mon_full", name="שני", day="Monday", shift_type="Evening",
          required_roles={Role.MANAGER: 1, Role.BARTENDER: 2, Role.WAITER: 3, Role.HOSTESS: 1}),
    Shift(id="tue_full", name="שלישי", day="Tuesday", shift_type="Evening",
          required_roles={Role.MANAGER: 1, Role.BARTENDER: 2, Role.WAITER: 3, Role.HOSTESS: 1}),
    Shift(id="wed_full", name="רביעי", day="Wednesday", shift_type="Evening",
          required_roles={Role.MANAGER: 1, Role.BARTENDER: 2, Role.WAITER: 3, Role.HOSTESS: 1}),
    Shift(id="thu_full", name="חמישי", day="Thursday", shift_type="Evening",
          required_roles={Role.MANAGER: 1, Role.BARTENDER: 2, Role.WAITER: 3, Role.HOSTESS: 1}),
    Shift(id="fri_morn", name="שישי בוקר", day="Friday", shift_type="Morning",
          required_roles={Role.MANAGER: 1, Role.BARTENDER: 1, Role.WAITER: 2, Role.HOSTESS: 1}),
    Shift(id="fri_eve", name="שישי ערב", day="Friday", shift_type="Evening",
          required_roles={Role.MANAGER: 1, Role.BARTENDER: 2, Role.WAITER: 4, Role.HOSTESS: 2}),
    Shift(id="sat_morn", name="שבת בוקר", day="Saturday", shift_type="Morning",
          required_roles={Role.MANAGER: 1, Role.BARTENDER: 1, Role.WAITER: 2, Role.HOSTESS: 1}),
    Shift(id="sat_eve", name="שבת ערב", day="Saturday", shift_type="Evening",
          required_roles={Role.MANAGER: 1, Role.BARTENDER: 2, Role.WAITER: 3, Role.HOSTESS: 1})
]


# --- 3. מנוע השיבוץ - Slot-Based Architecture ---
class SmartShiftSolver:
    def __init__(self, employees, shifts, employee_availability=None):
        self.employees = employees
        self.shifts = shifts
        self.employee_availability = employee_availability if employee_availability else {}
        self.model = cp_model.CpModel()
        self.assignments = {}

    def build_model(self):
        for shift in self.shifts:
            for role, required_count in shift.required_roles.items():
                for slot_idx in range(required_count):
                    for emp in self.employees:
                        if role in emp.allowed_roles:
                            var_name = f'shift_{shift.id}_role_{role.value}_slot_{slot_idx}_emp_{emp.name}'
                            self.assignments[(shift.id, role, slot_idx, emp.name)] = self.model.NewBoolVar(var_name)

        # חוק 1: כל משבצת חייבת להיות מאוישת על ידי בדיוק עובד אחד
        for shift in self.shifts:
            for role, required_count in shift.required_roles.items():
                for slot_idx in range(required_count):
                    slot_vars = [self.assignments[(shift.id, role, slot_idx, emp.name)]
                                 for emp in self.employees if role in emp.allowed_roles]
                    self.model.AddExactlyOne(slot_vars)

        # חוק 2: הגבלות תפקיד ומשבצות בתוך אותה משמרת
        for shift in self.shifts:
            for emp in self.employees:
                emp_roles_vars = []
                for role, required_count in shift.required_roles.items():
                    if role in emp.allowed_roles:
                        role_vars = [self.assignments[(shift.id, role, i, emp.name)] for i in range(required_count)]
                        emp_roles_vars.append(role_vars)

                if len(emp_roles_vars) > 1:
                    indicators = []
                    for r_vars in emp_roles_vars:
                        ind = self.model.NewBoolVar('')
                        self.model.Add(sum(r_vars) == 0).OnlyEnforceIf(ind.Not())
                        indicators.append(ind)
                    self.model.Add(sum(indicators) <= 1)

                for role, required_count in shift.required_roles.items():
                    if role in emp.allowed_roles:
                        role_vars = [self.assignments[(shift.id, role, i, emp.name)] for i in range(required_count)]
                        limit = 2 if role == Role.BARTENDER else 1
                        self.model.Add(sum(role_vars) <= limit)

        # חוק 4: מינימום משמרת 1 בשבוע לכל עובד
        for emp in self.employees:
            emp_vars = []
            for shift in self.shifts:
                for role, required_count in shift.required_roles.items():
                    if role in emp.allowed_roles:
                        for i in range(required_count):
                            emp_vars.append(self.assignments[(shift.id, role, i, emp.name)])
            if emp_vars:
                self.model.Add(sum(emp_vars) >= 1)

        # --- חוק 5 החדש: התחשבות בזמינות העובדים! ---
        for shift in self.shifts:
            for emp in self.employees:
                if emp.name in self.employee_availability:
                    if shift.name not in self.employee_availability[emp.name]:
                        for role, required_count in shift.required_roles.items():
                            if role in emp.allowed_roles:
                                for slot_idx in range(required_count):
                                    self.model.Add(self.assignments[(shift.id, role, slot_idx, emp.name)] == 0)

    def solve(self):
        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 10.0
        status = solver.Solve(self.model)

        if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
            morning_data, evening_data = self._generate_visual_tables(solver)
            return True, morning_data, evening_data
        return False, None, None

    def _generate_visual_tables(self, solver):
        row_labels = ["אחמ\"ש", "מלצר 1", "מלצר 2", "מלצר 3", "מלצר 4", "בר", "מארחות"]
        morning_shifts = [s for s in self.shifts if s.shift_type == "Morning"]
        evening_shifts = [s for s in self.shifts if s.shift_type == "Evening"]

        def build_table_data(shifts_subset):
            data = {"תפקיד": row_labels}
            for shift in shifts_subset:
                col = []
                assigned = {r: [] for r in Role}

                for role, req_count in shift.required_roles.items():
                    for i in range(req_count):
                        for emp in self.employees:
                            if role in emp.allowed_roles:
                                if solver.Value(self.assignments[(shift.id, role, i, emp.name)]) == 1:
                                    assigned[role].append(emp.name)
                                    break

                def get_unique(names):
                    seen = set()
                    res = []
                    for n in names:
                        if n not in seen:
                            res.append(n)
                            seen.add(n)
                    return res

                unique_managers = get_unique(assigned[Role.MANAGER])
                col.append(unique_managers[0] if unique_managers else "")

                waiters = assigned[Role.WAITER]
                for i in range(4):
                    col.append(waiters[i] if i < len(waiters) else "")

                unique_bartenders = get_unique(assigned[Role.BARTENDER])
                col.append(" + ".join(unique_bartenders) if unique_bartenders else "")

                unique_hostesses = get_unique(assigned[Role.HOSTESS])
                col.append(" + ".join(unique_hostesses) if unique_hostesses else "")

                data[shift.name] = col
            return data

        return build_table_data(morning_shifts), build_table_data(evening_shifts)


# --- 4. ממשק האתר - עיצוב צבעוני עם לוגו ---
image_path = "logo.png"
if os.path.exists(image_path):
    col1, col2, col3 = st.columns([1, 4, 1])
    with col2:
        st.image(image_path, use_container_width=True)

st.markdown("""
    <style>
    .main-title { font-size: 3rem; color: #FBB040; text-align: center; font-weight: 900; margin-top: -20px; }
    .sub-title { text-align: center; color: #A0A0A0; margin-bottom: 30px; }
    </style>
""", unsafe_allow_html=True)

st.markdown('<p class="main-title">🍺 BEER GARDEN</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-title">Smart Shift Organizer</p>', unsafe_allow_html=True)

tab1, tab2 = st.tabs(["📲 הגשת זמינות", "⚙️ פאנל ניהול"])

with tab1:
    st.subheader("הגשת אילוצים שבועית")
    col1, col2 = st.columns([1, 2])

    with col1:
        emp_names = sorted([emp.name for emp in EMPLOYEES_DB])
        selected_emp = st.selectbox("מי אתה?", emp_names)

    with col2:
        st.write("בחר את המשמרות שבהן אתה **פנוי** לעבוד השבוע:")
        shift_names = [shift.name for shift in WEEK_SHIFTS]

        current_selection = shift_names
        if os.path.exists(AVAILABILITY_FILE):
            with open(AVAILABILITY_FILE, "r", encoding="utf-8") as f:
                saved_data = json.load(f)
                if selected_emp in saved_data:
                    current_selection = saved_data[selected_emp]

        selected_shifts = st.multiselect(
            "משמרות זמינות:",
            options=shift_names,
            default=current_selection,
            placeholder="בחר משמרות מהרשימה..."
        )

    if st.button("שלח משמרות 📤"):
        data_to_save = {}
        if os.path.exists(AVAILABILITY_FILE):
            with open(AVAILABILITY_FILE, "r", encoding="utf-8") as f:
                data_to_save = json.load(f)

        data_to_save[selected_emp] = selected_shifts
        with open(AVAILABILITY_FILE, "w", encoding="utf-8") as f:
            json.dump(data_to_save, f, ensure_ascii=False, indent=4)

        st.success(f"הזמינות של {selected_emp} נשמרה במערכת! ({len(selected_shifts)} משמרות סומנו)")


def style_schedule(row):
    role = row['תפקיד']
    if 'אחמ"ש' in role:
        return ['background-color: #FFF2CC; color: black; font-weight: bold'] * len(row)
    elif 'מלצר' in role:
        return ['background-color: #DAE8FC; color: black'] * len(row)
    elif 'בר' in role:
        return ['background-color: #A9C4EB; color: black; font-weight: bold'] * len(row)
    elif 'מארחות' in role:
        return ['background-color: #F8CECC; color: black'] * len(row)
    return [''] * len(row)


with tab2:
    if st.button("ייצר סידור עבודה 🚀", type="primary"):
        with st.spinner("מחשב את השיבוץ תוך התחשבות באילוצי העובדים..."):

            avail_data = {}
            if os.path.exists(AVAILABILITY_FILE):
                with open(AVAILABILITY_FILE, "r", encoding="utf-8") as f:
                    avail_data = json.load(f)

            scheduler = SmartShiftSolver(employees=EMPLOYEES_DB, shifts=WEEK_SHIFTS, employee_availability=avail_data)
            scheduler.build_model()
            success, morning_data, evening_data = scheduler.solve()

            if success:
                st.success("✅ הסידור מוכן!")

                if morning_data:
                    st.subheader("☀️ משמרות בוקר")
                    df_morn = pd.DataFrame(morning_data)
                    styled_morn = df_morn.style.apply(style_schedule, axis=1)
                    st.dataframe(styled_morn, use_container_width=True, hide_index=True)

                if evening_data:
                    st.subheader("🌙 משמרות ערב (אמצ\"ש + סופ\"ש)")
                    cols_order = ["תפקיד", "ראשון", "שני", "שלישי", "רביעי", "חמישי", "שישי ערב", "שבת ערב"]
                    df_eve = pd.DataFrame(evening_data)[cols_order]
                    styled_eve = df_eve.style.apply(style_schedule, axis=1)
                    st.dataframe(styled_eve, use_container_width=True, hide_index=True)

            else:
                st.error("❌ אין פתרון: לפי אילוצי העובדים שהוגשו, חסרים עובדים לכסות את כל התקנים.")