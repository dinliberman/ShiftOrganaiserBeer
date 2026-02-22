from ortools.sat.python import cp_model
from models import Role


class SmartShiftSolver:
    def __init__(self, employees, shifts):
        self.employees = employees
        self.shifts = shifts
        self.model = cp_model.CpModel()
        self.assignments = {}

    def build_model(self):
        # 1. הגדרת משתני החלטה (Decision Variables)
        # לכל משמרת, תפקיד ועובד - המערכת יוצרת משתנה בוליאני (0 או 1)
        for shift in self.shifts:
            for role in shift.required_roles.keys():
                for emp in self.employees:
                    # אנחנו יוצרים משתנה רק אם העובד בכלל מוסמך לתפקיד הזה
                    if role in emp.allowed_roles:
                        var_name = f'shift_{shift.id}_role_{role.value}_emp_{emp.name}'
                        self.assignments[(shift.id, role, emp.name)] = self.model.NewBoolVar(var_name)

        self._add_hard_constraints()

    def _add_hard_constraints(self):
        # אילוץ קשיח 1: כיסוי מלא של התקנים (חייבים בדיוק את כמות העובדים שמוגדרת למשמרת)
        for shift in self.shifts:
            for role, required_count in shift.required_roles.items():
                role_vars = []
                for emp in self.employees:
                    if role in emp.allowed_roles:
                        role_vars.append(self.assignments[(shift.id, role, emp.name)])

                # סכום העובדים ששובצו לתפקיד הזה חייב להיות שווה לתקן הנדרש
                self.model.Add(sum(role_vars) == required_count)

        # אילוץ קשיח 2: עובד לא יכול לעשות שני תפקידים במקביל באותה משמרת
        # (למשל, מיקיטה לא יכול להיות גם מלצר וגם ברמן באותה שבת בבוקר)
        for shift in self.shifts:
            for emp in self.employees:
                emp_shift_vars = []
                for role in shift.required_roles.keys():
                    if role in emp.allowed_roles:
                        emp_shift_vars.append(self.assignments[(shift.id, role, emp.name)])

                if emp_shift_vars:
                    self.model.Add(sum(emp_shift_vars) <= 1)

    def solve(self):
        solver = cp_model.CpSolver()
        # מגבלת זמן לחישוב (כדי שהמחשב לא ייתקע לנצח אם אין פתרון)
        solver.parameters.max_time_in_seconds = 10.0

        print("מריץ אלגוריתם שיבוץ...")
        status = solver.Solve(self.model)

        if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
            print("✅ נמצא סידור עבודה חוקי!\n")
            self._print_schedule(solver)
        else:
            print("❌ לא נמצא שיבוץ העונה על כל האילוצים (חסרים עובדים או שיש התנגשויות).")

    def _print_schedule(self, solver):
        for shift in self.shifts:
            print(f"=== {shift.name} ({shift.day}) ===")
            for role in shift.required_roles.keys():
                assigned_emps = []
                for emp in self.employees:
                    if role in emp.allowed_roles:
                        if solver.Value(self.assignments[(shift.id, role, emp.name)]) == 1:
                            assigned_emps.append(emp.name)
                print(f"  {role.value}: {', '.join(assigned_emps)}")
            print("-" * 30)