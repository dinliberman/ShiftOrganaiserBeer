from models import Employee, Role, Shift

# מאגר העובדים של הבר
EMPLOYEES_DB = [
    # המולטי-טאלנט
    Employee(name="מיקיטה", allowed_roles=[Role.WAITER, Role.BARTENDER]),

    # אחמש"ים
    Employee(name="דין", allowed_roles=[Role.MANAGER]),
    Employee(name="דולב", allowed_roles=[Role.MANAGER]),
    Employee(name="שובל", allowed_roles=[Role.MANAGER]),
    Employee(name="אילון", allowed_roles=[Role.MANAGER]),

    # ברמנים
    Employee(name="אלן", allowed_roles=[Role.BARTENDER]),
    Employee(name="אורי", allowed_roles=[Role.BARTENDER]),
    Employee(name="דניאל", allowed_roles=[Role.BARTENDER]),

    # מלצרים
    Employee(name="דריה", allowed_roles=[Role.WAITER]),
    Employee(name="עילאי", allowed_roles=[Role.WAITER]),
    Employee(name="טובה", allowed_roles=[Role.WAITER]),
    Employee(name="אוראל", allowed_roles=[Role.WAITER]),
    Employee(name="מיה", allowed_roles=[Role.WAITER]),

    # מארחות
    Employee(name="אמילי", allowed_roles=[Role.HOSTESS]),
    Employee(name="הדר", allowed_roles=[Role.HOSTESS]),
    Employee(name="ליאור", allowed_roles=[Role.HOSTESS]),
    Employee(name="ים", allowed_roles=[Role.HOSTESS]),
]

# תבניות משמרת לכל השבוע
WEEK_SHIFTS = [
    # --- אמצע שבוע (משמרת מתגלגלת) ---
    Shift(id="sun_full", name="ראשון", day="Sunday", shift_type="Full",
          required_roles={Role.MANAGER: 1, Role.BARTENDER: 2, Role.WAITER: 3, Role.HOSTESS: 1}),
    Shift(id="mon_full", name="שני", day="Monday", shift_type="Full",
          required_roles={Role.MANAGER: 1, Role.BARTENDER: 2, Role.WAITER: 3, Role.HOSTESS: 1}),
    Shift(id="tue_full", name="שלישי", day="Tuesday", shift_type="Full",
          required_roles={Role.MANAGER: 1, Role.BARTENDER: 2, Role.WAITER: 3, Role.HOSTESS: 1}),
    Shift(id="wed_full", name="רביעי", day="Wednesday", shift_type="Full",
          required_roles={Role.MANAGER: 1, Role.BARTENDER: 2, Role.WAITER: 3, Role.HOSTESS: 1}),
    Shift(id="thu_full", name="חמישי", day="Thursday", shift_type="Full",
          required_roles={Role.MANAGER: 1, Role.BARTENDER: 2, Role.WAITER: 3, Role.HOSTESS: 1}),

    # --- סוף שבוע (מפוצל בוקר וערב) ---
    Shift(id="fri_morn", name="שישי - בוקר", day="Friday", shift_type="Morning",
          required_roles={Role.MANAGER: 1, Role.BARTENDER: 1, Role.WAITER: 2, Role.HOSTESS: 1}),
    Shift(id="fri_eve", name="שישי - ערב (פיק)", day="Friday", shift_type="Evening",
          required_roles={Role.MANAGER: 1, Role.BARTENDER: 2, Role.WAITER: 4, Role.HOSTESS: 2}),

    Shift(id="sat_morn", name="שבת - בוקר", day="Saturday", shift_type="Morning",
          required_roles={Role.MANAGER: 1, Role.BARTENDER: 1, Role.WAITER: 2, Role.HOSTESS: 1}),
    Shift(id="sat_eve", name="שבת - ערב", day="Saturday", shift_type="Evening",
          required_roles={Role.MANAGER: 1, Role.BARTENDER: 2, Role.WAITER: 3, Role.HOSTESS: 1})
]