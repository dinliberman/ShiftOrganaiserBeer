from data import EMPLOYEES_DB, WEEK_SHIFTS
from solver import SmartShiftSolver


def main():
    print("🚀 BarPilot Shift Organizer - מתחיל פעולה\n")

    # אתחול המנוע עם הנתונים שלנו
    scheduler = SmartShiftSolver(employees=EMPLOYEES_DB, shifts=WEEK_SHIFTS)

    # בניית המודל המתמטי
    scheduler.build_model()

    # הרצה ופתרון
    scheduler.solve()


if __name__ == "__main__":
    main()