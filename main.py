"""
Student Management System
Week 6 Final Project - Complete Python Application
Uses Tkinter for GUI, JSON for data storage, OOP design
"""

import tkinter as tk
from tkinter import ttk, messagebox
import re
from datetime import datetime
from models.student import Student
from models.manager import StudentManager


# ─── Color Palette ───────────────────────────────────────────────
COLORS = {
    "bg_dark":      "#0F172A",
    "bg_panel":     "#1E293B",
    "bg_card":      "#273549",
    "accent":       "#6366F1",
    "accent_hover": "#818CF8",
    "success":      "#10B981",
    "warning":      "#F59E0B",
    "danger":       "#EF4444",
    "text_primary": "#F1F5F9",
    "text_muted":   "#94A3B8",
    "border":       "#334155",
    "highlight":    "#1D4ED8",
    "row_alt":      "#1A2535",
}

COURSES  = ["Computer Science","Information Technology","Software Engineering",
            "Data Science","Cybersecurity","Artificial Intelligence",
            "Business Administration","Electrical Engineering",
            "Mechanical Engineering","Mathematics"]
GRADES   = ["N/A","A+","A","A-","B+","B","B-","C+","C","C-","D","F"]
STATUSES = ["Active","Inactive","Graduated","Suspended"]


def validate_email(email):
    return re.match(r"^[\w\.-]+@[\w\.-]+\.\w{2,}$", email) is not None

def validate_phone(phone):
    return re.match(r"^\+?[\d\s\-]{7,15}$", phone) is not None


# ─── Scrollable Frame ────────────────────────────────────────────
class ScrollableFrame(tk.Frame):
    def __init__(self, parent, bg, **kwargs):
        super().__init__(parent, bg=bg, **kwargs)
        canvas = tk.Canvas(self, bg=bg, highlightthickness=0)
        sb = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        self.inner = tk.Frame(canvas, bg=bg)
        self.inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.inner, anchor="nw")
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(-1*(e.delta//120), "units"))


# ─── Student Detail Dialog ───────────────────────────────────────
class StudentDetailDialog(tk.Toplevel):
    def __init__(self, parent, student):
        super().__init__(parent)
        self.title(f"Profile — {student.name}")
        self.configure(bg=COLORS["bg_dark"])
        self.resizable(False, False)
        self.grab_set()
        self._build(student)
        self.update_idletasks()
        w, h = self.winfo_width(), self.winfo_height()
        x = (self.winfo_screenwidth()-w)//2
        y = (self.winfo_screenheight()-h)//2
        self.geometry(f"+{x}+{y}")

    def _row(self, p, label, value, row):
        tk.Label(p, text=label, bg=COLORS["bg_panel"], fg=COLORS["text_muted"],
                 font=("Segoe UI",10), width=18, anchor="w").grid(row=row, column=0, sticky="w", padx=(16,4), pady=5)
        tk.Label(p, text=value or "—", bg=COLORS["bg_panel"], fg=COLORS["text_primary"],
                 font=("Segoe UI",10,"bold"), anchor="w").grid(row=row, column=1, sticky="w", padx=(0,16), pady=5)

    def _sec(self, p, text, row):
        f = tk.Frame(p, bg=COLORS["bg_panel"])
        f.grid(row=row, column=0, columnspan=2, sticky="ew", padx=8, pady=(12,2))
        tk.Label(f, text=text, bg=COLORS["bg_panel"], fg=COLORS["accent"],
                 font=("Segoe UI",10,"bold")).pack(side="left")
        tk.Frame(f, bg=COLORS["border"], height=1).pack(side="left", fill="x", expand=True, padx=(8,0), pady=6)

    def _build(self, s):
        tk.Frame(self, bg=COLORS["accent"], height=6).pack(fill="x")
        top = tk.Frame(self, bg=COLORS["bg_dark"], pady=20)
        top.pack(fill="x")
        tk.Label(top, text=s.name[0].upper(), bg=COLORS["accent"], fg="white",
                 font=("Segoe UI",28,"bold"), width=3, height=1).pack()
        tk.Label(top, text=s.name, bg=COLORS["bg_dark"], fg=COLORS["text_primary"],
                 font=("Segoe UI",16,"bold")).pack(pady=(8,0))
        sc = {"Active":COLORS["success"],"Inactive":COLORS["warning"],
              "Graduated":COLORS["accent"],"Suspended":COLORS["danger"]}.get(s.status, COLORS["text_muted"])
        tk.Label(top, text=f"● {s.status}", bg=COLORS["bg_dark"], fg=sc, font=("Segoe UI",10)).pack()

        p = tk.Frame(self, bg=COLORS["bg_panel"], padx=10, pady=10)
        p.pack(fill="both", padx=20, pady=(0,16))
        self._sec(p, "Personal Information", 0)
        self._row(p, "UUID",            s.uuid,            1)
        self._row(p, "Student ID",      s.student_id,      2)
        self._row(p, "Date of Birth",   s.dob,             3)
        self._row(p, "Phone",           s.phone,           4)
        self._row(p, "Email",           s.email,           5)
        self._row(p, "Address",         s.address,         6)
        self._sec(p, "Academic Information", 7)
        self._row(p, "Course",          s.course,          8)
        self._row(p, "Enrolled",        s.enrollment_date, 9)
        self._row(p, "Grade",           s.grade,           10)

        tk.Button(self, text="Close", command=self.destroy,
                  bg=COLORS["accent"], fg="white", font=("Segoe UI",11,"bold"),
                  relief="flat", cursor="hand2", padx=30, pady=8).pack(pady=(0,16))


# ─── Student Form Dialog (popup) ────────────────────────────────
class StudentFormDialog(tk.Toplevel):
    def __init__(self, parent, manager, student=None, on_save=None):
        super().__init__(parent)
        self.manager  = manager
        self.student  = student
        self.on_save  = on_save
        self.title("Edit Student" if student else "Enroll New Student")
        self.configure(bg=COLORS["bg_dark"])
        self.resizable(False, False)
        self.grab_set()
        self._build()
        if student:
            self._populate(student)
        self.update_idletasks()
        w, h = self.winfo_width(), self.winfo_height()
        x = (self.winfo_screenwidth()-w)//2
        y = (self.winfo_screenheight()-h)//2
        self.geometry(f"+{x}+{y}")

    # ── helpers ──
    def _lbl(self, p, text, row, col, req=False):
        tk.Label(p, text=text+(" *" if req else ""), bg=COLORS["bg_panel"],
                 fg=COLORS["text_primary"] if req else COLORS["text_muted"],
                 font=("Segoe UI",10)).grid(row=row, column=col, sticky="w", padx=(16,8), pady=6)

    def _ent(self, p, row, col, ph=""):
        e = tk.Entry(p, bg=COLORS["bg_card"], fg=COLORS["text_primary"],
                     insertbackground=COLORS["text_primary"], relief="flat",
                     font=("Segoe UI",11), width=28, bd=0,
                     highlightthickness=1, highlightbackground=COLORS["border"],
                     highlightcolor=COLORS["accent"])
        e.grid(row=row, column=col, sticky="ew", padx=(0,16), pady=6, ipady=6)
        if ph:
            e.insert(0, ph); e.config(fg=COLORS["text_muted"])
            e.bind("<FocusIn>",  lambda ev, en=e, p=ph: (en.delete(0,"end"), en.config(fg=COLORS["text_primary"])) if en.get()==p else None)
            e.bind("<FocusOut>", lambda ev, en=e, p=ph: (en.insert(0,p), en.config(fg=COLORS["text_muted"])) if not en.get() else None)
        return e

    def _cmb(self, p, vals, row, col):
        cb = ttk.Combobox(p, values=vals, state="readonly", font=("Segoe UI",11), width=27)
        cb.grid(row=row, column=col, sticky="ew", padx=(0,16), pady=6, ipady=4)
        return cb

    def _sec(self, p, text, row):
        f = tk.Frame(p, bg=COLORS["bg_panel"])
        f.grid(row=row, column=0, columnspan=4, sticky="ew", padx=8, pady=(14,2))
        tk.Label(f, text=text, bg=COLORS["bg_panel"], fg=COLORS["accent"],
                 font=("Segoe UI",10,"bold")).pack(side="left")
        tk.Frame(f, bg=COLORS["border"], height=1).pack(side="left", fill="x", expand=True, padx=(8,0), pady=6)

    def _build(self):
        tk.Frame(self, bg=COLORS["accent"], height=6).pack(fill="x")
        icon = "✏️" if self.student else "🎓"
        tk.Label(self, text=f"{icon}  {'Edit Student' if self.student else 'Enroll New Student'}",
                 bg=COLORS["bg_dark"], fg=COLORS["text_primary"],
                 font=("Segoe UI",15,"bold")).pack(pady=16)

        p = tk.Frame(self, bg=COLORS["bg_panel"], padx=10, pady=10)
        p.pack(fill="both", expand=True, padx=20, pady=(0,10))
        p.columnconfigure(1, weight=1); p.columnconfigure(3, weight=1)

        self._sec(p, "👤  Personal Information", 0)
        self._lbl(p, "Full Name",     1, 0, req=True); self.e_name    = self._ent(p, 1, 1, "e.g. Ahmed Khan")
        self._lbl(p, "Date of Birth", 1, 2);            self.e_dob     = self._ent(p, 1, 3, "YYYY-MM-DD")
        self._lbl(p, "Phone",         2, 0, req=True); self.e_phone   = self._ent(p, 2, 1, "+92 300 0000000")
        self._lbl(p, "Email",         2, 2, req=True); self.e_email   = self._ent(p, 2, 3, "student@email.com")
        self._lbl(p, "Address",       3, 0);            self.e_address = self._ent(p, 3, 1, "City, Country")

        self._sec(p, "📚  Academic Information", 4)
        self._lbl(p, "Student ID",      5, 0, req=True); self.e_sid     = self._ent(p, 5, 1, "e.g. STU-2024-001")
        self._lbl(p, "Course",          5, 2, req=True); self.cb_course = self._cmb(p, COURSES, 5, 3); self.cb_course.set(COURSES[0])
        self._lbl(p, "Enrollment Date", 6, 0);            self.e_enroll  = self._ent(p, 6, 1, datetime.now().strftime("%Y-%m-%d"))
        self._lbl(p, "Grade",           6, 2);            self.cb_grade  = self._cmb(p, GRADES,  6, 3); self.cb_grade.set("N/A")
        self._lbl(p, "Status",          7, 0, req=True); self.cb_status = self._cmb(p, STATUSES,7, 1); self.cb_status.set("Active")

        tk.Label(p, text="* Required fields", bg=COLORS["bg_panel"],
                 fg=COLORS["text_muted"], font=("Segoe UI",9,"italic")).grid(
            row=8, column=0, columnspan=4, sticky="w", padx=16, pady=(8,0))

        bf = tk.Frame(self, bg=COLORS["bg_dark"], pady=14)
        bf.pack(fill="x", padx=20)
        tk.Button(bf, text="Cancel", command=self.destroy,
                  bg=COLORS["bg_card"], fg=COLORS["text_muted"], font=("Segoe UI",11),
                  relief="flat", cursor="hand2", padx=24, pady=8, bd=0).pack(side="left", padx=(0,8))
        lbl = "💾  Save Changes" if self.student else "✅  Enroll Student"
        tk.Button(bf, text=lbl, command=self._save,
                  bg=COLORS["accent"], fg="white", font=("Segoe UI",11,"bold"),
                  relief="flat", cursor="hand2", padx=24, pady=8, bd=0,
                  activebackground=COLORS["accent_hover"]).pack(side="left")

    def _gv(self, entry, ph=""):
        v = entry.get().strip()
        return "" if v == ph else v

    def _populate(self, s):
        def ss(e, v, ph):
            if v and v != ph:
                e.delete(0,"end"); e.insert(0,v); e.config(fg=COLORS["text_primary"])
        ss(self.e_name,    s.name,            "e.g. Ahmed Khan")
        ss(self.e_dob,     s.dob,             "YYYY-MM-DD")
        ss(self.e_phone,   s.phone,           "+92 300 0000000")
        ss(self.e_email,   s.email,           "student@email.com")
        ss(self.e_address, s.address,         "City, Country")
        ss(self.e_sid,     s.student_id,      "e.g. STU-2024-001")
        ss(self.e_enroll,  s.enrollment_date, datetime.now().strftime("%Y-%m-%d"))
        if s.course  in COURSES:  self.cb_course.set(s.course)
        if s.grade   in GRADES:   self.cb_grade.set(s.grade)
        if s.status  in STATUSES: self.cb_status.set(s.status)

    def _save(self):
        name    = self._gv(self.e_name,    "e.g. Ahmed Khan")
        dob     = self._gv(self.e_dob,     "YYYY-MM-DD")
        phone   = self._gv(self.e_phone,   "+92 300 0000000")
        email   = self._gv(self.e_email,   "student@email.com")
        address = self._gv(self.e_address, "City, Country")
        sid     = self._gv(self.e_sid,     "e.g. STU-2024-001")
        enroll  = self._gv(self.e_enroll,  datetime.now().strftime("%Y-%m-%d")) or datetime.now().strftime("%Y-%m-%d")
        course  = self.cb_course.get()
        grade   = self.cb_grade.get()
        status  = self.cb_status.get()

        errs = []
        if not name:   errs.append("• Full Name is required.")
        if not sid:    errs.append("• Student ID is required.")
        if not email:  errs.append("• Email is required.")
        elif not validate_email(email): errs.append("• Email format is invalid.")
        if not phone:  errs.append("• Phone is required.")
        elif not validate_phone(phone): errs.append("• Phone format is invalid.")
        if not course: errs.append("• Course is required.")
        if dob:
            try: datetime.strptime(dob, "%Y-%m-%d")
            except ValueError: errs.append("• Date of Birth must be YYYY-MM-DD.")
        try: datetime.strptime(enroll, "%Y-%m-%d")
        except ValueError: errs.append("• Enrollment Date must be YYYY-MM-DD.")
        if errs:
            messagebox.showerror("Validation Errors", "\n".join(errs), parent=self); return

        data = dict(name=name, student_id=sid, email=email, phone=phone, course=course,
                    enrollment_date=enroll, grade=grade, status=status, address=address, dob=dob)
        try:
            if self.student:
                self.manager.update_student(self.student.uuid, data)
                messagebox.showinfo("Updated", f"✅ {name}'s record updated.", parent=self)
            else:
                ns = Student(**data)
                self.manager.add_student(ns)
                messagebox.showinfo("Enrolled", f"🎓 {name} enrolled!\nUUID: {ns.uuid}", parent=self)
            if self.on_save: self.on_save()
            self.destroy()
        except ValueError as e:
            messagebox.showerror("Error", str(e), parent=self)


# ─── Main Application ────────────────────────────────────────────
class StudentManagementApp(tk.Tk):

    def __init__(self):
        super().__init__()
        self.manager = StudentManager()
        self.title("Student Management System")
        self.geometry("1200x700")
        self.minsize(900, 550)
        self.configure(bg=COLORS["bg_dark"])
        self._setup_styles()
        self._build_ui()
        self._refresh_table()
        self._update_stats()

    # ── Styles ──
    def _setup_styles(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure("Treeview", background=COLORS["bg_panel"], foreground=COLORS["text_primary"],
                    rowheight=36, fieldbackground=COLORS["bg_panel"], font=("Segoe UI",10), borderwidth=0)
        s.configure("Treeview.Heading", background=COLORS["bg_card"], foreground=COLORS["accent"],
                    font=("Segoe UI",10,"bold"), borderwidth=0, relief="flat")
        s.map("Treeview",
              background=[("selected", COLORS["highlight"])],
              foreground=[("selected","white")])
        s.map("Treeview.Heading", background=[("active", COLORS["border"])])
        s.configure("Vertical.TScrollbar", background=COLORS["bg_card"],
                    troughcolor=COLORS["bg_panel"], arrowcolor=COLORS["text_muted"])

    # ── UI Builder ──
    def _build_ui(self):
        # Sidebar
        sidebar = tk.Frame(self, bg=COLORS["bg_panel"], width=220)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        logo = tk.Frame(sidebar, bg=COLORS["accent"], height=70)
        logo.pack(fill="x"); logo.pack_propagate(False)
        tk.Label(logo, text="🎓 SMS", bg=COLORS["accent"], fg="white",
                 font=("Segoe UI",18,"bold")).place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(sidebar, text="Navigation", bg=COLORS["bg_panel"],
                 fg=COLORS["text_muted"], font=("Segoe UI",9,"bold")).pack(anchor="w", padx=16, pady=(20,6))

        self._nav_btn(sidebar, "🏠  Dashboard",       self._show_dashboard)
        self._nav_btn(sidebar, "👥  All Students",    self._show_students)
        self._nav_btn(sidebar, "📋  Student Records", self._show_student_records)
        self._nav_btn(sidebar, "➕  Enroll Student",  self._open_add)
        self._nav_btn(sidebar, "📊  Statistics",      self._show_stats)

        tk.Label(sidebar, text="Week 6 Final Project", bg=COLORS["bg_panel"],
                 fg=COLORS["text_muted"], font=("Segoe UI",8)).pack(side="bottom", pady=12)
        tk.Frame(sidebar, bg=COLORS["border"], height=1).pack(side="bottom", fill="x")

        # Main area
        self.main = tk.Frame(self, bg=COLORS["bg_dark"])
        self.main.pack(side="left", fill="both", expand=True)

        # Top bar
        topbar = tk.Frame(self.main, bg=COLORS["bg_panel"], height=56)
        topbar.pack(fill="x"); topbar.pack_propagate(False)
        self.page_title = tk.Label(topbar, text="Dashboard", bg=COLORS["bg_panel"],
                                   fg=COLORS["text_primary"], font=("Segoe UI",15,"bold"))
        self.page_title.pack(side="left", padx=24)

        sf = tk.Frame(topbar, bg=COLORS["bg_card"],
                      highlightbackground=COLORS["border"], highlightthickness=1)
        sf.pack(side="right", padx=16, pady=10)
        tk.Label(sf, text="🔍", bg=COLORS["bg_card"], fg=COLORS["text_muted"],
                 font=("Segoe UI",11)).pack(side="left", padx=(8,2))
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *_: self._do_search())
        se = tk.Entry(sf, textvariable=self.search_var, bg=COLORS["bg_card"],
                      fg=COLORS["text_primary"], insertbackground=COLORS["text_primary"],
                      font=("Segoe UI",11), relief="flat", width=22, bd=0)
        se.pack(side="left", padx=(2,10), pady=6)
        se.insert(0, "Search students..."); se.config(fg=COLORS["text_muted"])
        se.bind("<FocusIn>",  lambda e: (se.delete(0,"end"), se.config(fg=COLORS["text_primary"])))
        se.bind("<FocusOut>", lambda e: (se.insert(0,"Search students..."), se.config(fg=COLORS["text_muted"])) if not se.get() else None)

        # Stats strip
        self.stats_frame = tk.Frame(self.main, bg=COLORS["bg_dark"])
        self.stats_frame.pack(fill="x", padx=20, pady=(16,0))

        # Content area
        self.content = tk.Frame(self.main, bg=COLORS["bg_dark"])
        self.content.pack(fill="both", expand=True, padx=20, pady=12)

        self._build_table()
        self._build_action_bar()

    def _nav_btn(self, parent, text, cmd):
        b = tk.Button(parent, text=text, command=cmd, bg=COLORS["bg_panel"],
                      fg=COLORS["text_primary"], font=("Segoe UI",11), relief="flat",
                      cursor="hand2", anchor="w", padx=20, pady=10, bd=0,
                      activebackground=COLORS["bg_card"], activeforeground=COLORS["accent"])
        b.pack(fill="x", padx=8, pady=2)
        b.bind("<Enter>", lambda e: b.config(bg=COLORS["bg_card"],  fg=COLORS["accent"]))
        b.bind("<Leave>", lambda e: b.config(bg=COLORS["bg_panel"], fg=COLORS["text_primary"]))

    def _build_table(self):
        self.table_frame = tk.Frame(self.content, bg=COLORS["bg_panel"],
                                    highlightbackground=COLORS["border"], highlightthickness=1)
        self.table_frame.pack(fill="both", expand=True)
        cols = ("uuid","name","student_id","course","email","phone","enrollment_date","grade","status")
        hdrs = ("UUID","Full Name","Student ID","Course","Email","Phone","Enrolled","Grade","Status")
        self.tree = ttk.Treeview(self.table_frame, columns=cols, show="headings", selectmode="browse")
        for col, hdr, w in zip(cols, hdrs, (70,160,110,160,190,120,100,65,90)):
            self.tree.heading(col, text=hdr, command=lambda c=col: self._sort_by(c))
            self.tree.column(col, width=w, minwidth=60, anchor="w")
        vsb = ttk.Scrollbar(self.table_frame, orient="vertical",   command=self.tree.yview)
        hsb = ttk.Scrollbar(self.table_frame, orient="horizontal",  command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        vsb.pack(side="right", fill="y"); hsb.pack(side="bottom", fill="x")
        self.tree.pack(fill="both", expand=True)
        for tag, fg in [("active",COLORS["success"]),("inactive",COLORS["warning"]),
                         ("graduated",COLORS["accent"]),("suspended",COLORS["danger"])]:
            self.tree.tag_configure(tag, foreground=fg)
        self.tree.tag_configure("alt", background=COLORS["row_alt"])
        self.tree.bind("<Double-1>", lambda e: self._view_detail())
        self.tree.bind("<Delete>",   lambda e: self._delete_student())

    def _build_action_bar(self):
        bar = tk.Frame(self.main, bg=COLORS["bg_dark"])
        bar.pack(fill="x", padx=20, pady=(0,14))
        self._abtn(bar, "➕  Enroll",  self._open_add,       COLORS["accent"])
        self._abtn(bar, "✏️  Edit",    self._open_edit,      COLORS["warning"])
        self._abtn(bar, "👁  View",    self._view_detail,    COLORS["success"])
        self._abtn(bar, "🗑  Delete",  self._delete_student, COLORS["danger"])

        tk.Label(bar, text="Sort by:", bg=COLORS["bg_dark"],
                 fg=COLORS["text_muted"], font=("Segoe UI",10)).pack(side="left", padx=(20,6))
        self.sort_var = tk.StringVar(value="name")
        for lbl, val in [("Name","name"),("ID","student_id"),("Course","course"),
                          ("Date","enrollment_date"),("Grade","grade")]:
            tk.Radiobutton(bar, text=lbl, variable=self.sort_var, value=val,
                           bg=COLORS["bg_dark"], fg=COLORS["text_muted"],
                           selectcolor=COLORS["bg_dark"], activebackground=COLORS["bg_dark"],
                           activeforeground=COLORS["accent"], font=("Segoe UI",10),
                           cursor="hand2", command=self._apply_sort).pack(side="left", padx=4)
        self.record_count_label = tk.Label(bar, text="", bg=COLORS["bg_dark"],
                                           fg=COLORS["text_muted"], font=("Segoe UI",10))
        self.record_count_label.pack(side="right", padx=4)

    def _abtn(self, parent, text, cmd, color):
        b = tk.Button(parent, text=text, command=cmd, bg=color, fg="white",
                      font=("Segoe UI",10,"bold"), relief="flat", cursor="hand2",
                      padx=14, pady=7, bd=0, activeforeground="white")
        b.pack(side="left", padx=(0,6))
        b.bind("<Enter>", lambda e: b.config(bg=self._lighten(color)))
        b.bind("<Leave>", lambda e: b.config(bg=color))

    def _lighten(self, c):
        r,g,b = int(c[1:3],16), int(c[3:5],16), int(c[5:7],16)
        return f"#{min(255,r+30):02x}{min(255,g+30):02x}{min(255,b+30):02x}"

    # ── Stats ──
    def _update_stats(self):
        for w in self.stats_frame.winfo_children(): w.destroy()
        st = self.manager.get_stats()
        for label, value, icon, color in [
            ("Total Students", st["total"],    "🎓", COLORS["accent"]),
            ("Active",         st["active"],   "✅", COLORS["success"]),
            ("Inactive",       st["inactive"], "⏸", COLORS["warning"]),
            ("Graduated",      st["graduated"],"🏆", "#A78BFA"),
        ]:
            card = tk.Frame(self.stats_frame, bg=COLORS["bg_panel"],
                            highlightbackground=color, highlightthickness=2)
            card.pack(side="left", padx=(0,12), pady=4, ipadx=14, ipady=10)
            tk.Label(card, text=icon,        bg=COLORS["bg_panel"], fg=color, font=("Segoe UI",18)).pack()
            tk.Label(card, text=str(value),  bg=COLORS["bg_panel"], fg=color, font=("Segoe UI",20,"bold")).pack()
            tk.Label(card, text=label,       bg=COLORS["bg_panel"], fg=COLORS["text_muted"], font=("Segoe UI",9)).pack()

    # ── Table helpers ──
    def _refresh_table(self, students=None):
        self.tree.delete(*self.tree.get_children())
        if students is None: students = self.manager.get_all()
        for i, s in enumerate(students):
            self.tree.insert("", "end", iid=s.uuid,
                             tags=("alt" if i%2 else "", s.status.lower()),
                             values=(s.uuid,s.name,s.student_id,s.course,
                                     s.email,s.phone,s.enrollment_date,s.grade,s.status))
        n = len(students)
        self.record_count_label.config(text=f"{n} record{'s' if n!=1 else ''}")

    def _do_search(self):
        q = self.search_var.get()
        if q == "Search students...": q = ""
        self._refresh_table(self.manager.search(q))

    def _apply_sort(self):
        self.manager.sort_students(self.sort_var.get())
        self._refresh_table()

    def _sort_by(self, col):
        self.sort_var.set(col if col in ("name","student_id","course","enrollment_date","grade") else "name")
        self._apply_sort()

    def _get_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("No Selection", "Please select a student from the table first.")
            return None
        return self.manager.get_by_uuid(sel[0])

    # ── Dashboard actions ──
    def _open_add(self):
        StudentFormDialog(self, self.manager, on_save=self._on_data_change)

    def _open_edit(self):
        s = self._get_selected()
        if s: StudentFormDialog(self, self.manager, student=s, on_save=self._on_data_change)

    def _view_detail(self):
        s = self._get_selected()
        if s: StudentDetailDialog(self, s)

    def _delete_student(self):
        s = self._get_selected()
        if not s: return
        if messagebox.askyesno("Confirm Delete", f"⚠️ Delete '{s.name}'?\n\nThis cannot be undone.", icon="warning"):
            try:
                self.manager.delete_student(s.uuid)
                self._on_data_change()
                messagebox.showinfo("Deleted", f"'{s.name}' has been removed.")
            except ValueError as e:
                messagebox.showerror("Error", str(e))

    def _on_data_change(self):
        self._refresh_table()
        self._update_stats()
        if hasattr(self, "rec_tree"):
            self._rec_refresh()

    # ── Page switching ──
    def _hide_records_page(self):
        if hasattr(self, "records_page"): self.records_page.pack_forget()
        self.content.pack(fill="both", expand=True, padx=20, pady=12)

    def _show_dashboard(self):
        self.page_title.config(text="Dashboard")
        self._hide_records_page()
        self._on_data_change()

    def _show_students(self):
        self.page_title.config(text="All Students")
        self._hide_records_page()
        self._refresh_table()

    def _show_student_records(self):
        self.page_title.config(text="Student Records")
        self.content.pack_forget()
        if not hasattr(self, "records_page"):
            self._build_records_page()
        self.records_page.pack(fill="both", expand=True, padx=20, pady=12)
        self._records_show_tab("view")

    # ── Student Records page ──
    def _build_records_page(self):
        self.records_page = tk.Frame(self.main, bg=COLORS["bg_dark"])

        # Tab bar
        tab_bar = tk.Frame(self.records_page, bg=COLORS["bg_dark"])
        tab_bar.pack(fill="x", pady=(0,10))
        self._tab_btns   = {}
        self._tab_frames = {}

        for label, key in [("👁  View Records","view"),
                            ("➕  Add Student","add"),
                            ("✏️  Update Record","update")]:
            b = tk.Button(tab_bar, text=label,
                          command=lambda k=key: self._records_show_tab(k),
                          font=("Segoe UI",11,"bold"), relief="flat", cursor="hand2",
                          padx=18, pady=8, bd=0)
            b.pack(side="left", padx=(0,6))
            self._tab_btns[key] = b

        # ── VIEW tab ──────────────────────────────────────────────
        view_frame = tk.Frame(self.records_page, bg=COLORS["bg_dark"])
        self._tab_frames["view"] = view_frame

        tbl_wrap = tk.Frame(view_frame, bg=COLORS["bg_panel"],
                            highlightbackground=COLORS["border"], highlightthickness=1)
        tbl_wrap.pack(fill="both", expand=True)

        cols = ("uuid","name","student_id","course","email","phone","grade","status")
        hdrs = ("UUID","Full Name","Student ID","Course","Email","Phone","Grade","Status")
        self.rec_tree = ttk.Treeview(tbl_wrap, columns=cols, show="headings", selectmode="browse")
        for col, hdr, w in zip(cols, hdrs, (70,170,110,160,190,120,65,90)):
            self.rec_tree.heading(col, text=hdr)
            self.rec_tree.column(col, width=w, minwidth=60, anchor="w")
        for tag, fg in [("active",COLORS["success"]),("inactive",COLORS["warning"]),
                         ("graduated",COLORS["accent"]),("suspended",COLORS["danger"])]:
            self.rec_tree.tag_configure(tag, foreground=fg)
        self.rec_tree.tag_configure("alt", background=COLORS["row_alt"])
        vsb2 = ttk.Scrollbar(tbl_wrap, orient="vertical",  command=self.rec_tree.yview)
        hsb2 = ttk.Scrollbar(tbl_wrap, orient="horizontal", command=self.rec_tree.xview)
        self.rec_tree.configure(yscrollcommand=vsb2.set, xscrollcommand=hsb2.set)
        vsb2.pack(side="right", fill="y"); hsb2.pack(side="bottom", fill="x")
        self.rec_tree.pack(fill="both", expand=True)
        self.rec_tree.bind("<Double-1>", lambda e: self._rec_load_for_update())

        # Action buttons row
        vact = tk.Frame(view_frame, bg=COLORS["bg_dark"])
        vact.pack(fill="x", pady=(8,0))
        for txt, cmd, col in [("✏️  Edit Selected",  self._rec_load_for_update, COLORS["warning"]),
                               ("🗑  Delete Selected", self._rec_delete,         COLORS["danger"]),
                               ("👁  View Profile",    self._rec_view_profile,   COLORS["success"])]:
            b = tk.Button(vact, text=txt, command=cmd, bg=col, fg="white",
                          font=("Segoe UI",10,"bold"), relief="flat",
                          cursor="hand2", padx=14, pady=7, bd=0, activeforeground="white")
            b.pack(side="left", padx=(0,6))
            b.bind("<Enter>", lambda e, bt=b, c=col: bt.config(bg=self._lighten(c)))
            b.bind("<Leave>", lambda e, bt=b, c=col: bt.config(bg=c))

        # Delete by ID row
        del_row = tk.Frame(view_frame, bg=COLORS["bg_dark"])
        del_row.pack(fill="x", pady=(8,0))
        tk.Label(del_row, text="Delete by Student ID:", bg=COLORS["bg_dark"],
                 fg=COLORS["text_muted"], font=("Segoe UI",10)).pack(side="left")
        self.del_id_var = tk.StringVar()
        tk.Entry(del_row, textvariable=self.del_id_var, bg=COLORS["bg_card"],
                 fg=COLORS["text_primary"], insertbackground=COLORS["text_primary"],
                 font=("Segoe UI",10), relief="flat", width=20, bd=0,
                 highlightthickness=1, highlightbackground=COLORS["border"],
                 highlightcolor=COLORS["accent"]).pack(side="left", padx=8, ipady=5)
        b = tk.Button(del_row, text="🗑  Delete", command=self._delete_by_id,
                      bg=COLORS["danger"], fg="white", font=("Segoe UI",10,"bold"),
                      relief="flat", cursor="hand2", padx=14, pady=5, bd=0, activeforeground="white")
        b.pack(side="left")
        b.bind("<Enter>", lambda e: b.config(bg=self._lighten(COLORS["danger"])))
        b.bind("<Leave>", lambda e: b.config(bg=COLORS["danger"]))

        # ── ADD tab ───────────────────────────────────────────────
        add_frame = tk.Frame(self.records_page, bg=COLORS["bg_dark"])
        self._tab_frames["add"] = add_frame
        self._build_inline_form(add_frame, mode="add")

        # ── UPDATE tab ────────────────────────────────────────────
        update_frame = tk.Frame(self.records_page, bg=COLORS["bg_dark"])
        self._tab_frames["update"] = update_frame

        uf_top = tk.Frame(update_frame, bg=COLORS["bg_dark"])
        uf_top.pack(fill="x", pady=(0,10))
        tk.Label(uf_top, text="Enter Student ID to load:", bg=COLORS["bg_dark"],
                 fg=COLORS["text_muted"], font=("Segoe UI",10)).pack(side="left")
        self.upd_search_var = tk.StringVar()
        tk.Entry(uf_top, textvariable=self.upd_search_var, bg=COLORS["bg_card"],
                 fg=COLORS["text_primary"], insertbackground=COLORS["text_primary"],
                 font=("Segoe UI",11), relief="flat", width=22, bd=0,
                 highlightthickness=1, highlightbackground=COLORS["border"],
                 highlightcolor=COLORS["accent"]).pack(side="left", padx=10, ipady=5)
        tk.Button(uf_top, text="Load Student", command=self._rec_load_by_id,
                  bg=COLORS["accent"], fg="white", font=("Segoe UI",10,"bold"),
                  relief="flat", cursor="hand2", padx=14, pady=6, bd=0).pack(side="left")
        tk.Label(uf_top, text="  — or double-click a row in View tab",
                 bg=COLORS["bg_dark"], fg=COLORS["text_muted"],
                 font=("Segoe UI",9,"italic")).pack(side="left")

        self._build_inline_form(update_frame, mode="update")

    # ── Tab switching ──
    def _records_show_tab(self, key):
        for k, f in self._tab_frames.items(): f.pack_forget()
        self._tab_frames[key].pack(fill="both", expand=True)
        for k, b in self._tab_btns.items():
            b.config(bg=COLORS["accent"] if k==key else COLORS["bg_card"],
                     fg="white"          if k==key else COLORS["text_muted"])
        if key == "view": self._rec_refresh()

    # ── Records table helpers ──
    def _rec_refresh(self):
        self.rec_tree.delete(*self.rec_tree.get_children())
        for i, s in enumerate(self.manager.get_all()):
            self.rec_tree.insert("", "end", iid=s.uuid,
                                 tags=("alt" if i%2 else "", s.status.lower()),
                                 values=(s.uuid,s.name,s.student_id,s.course,
                                         s.email,s.phone,s.grade,s.status))

    def _rec_get_selected(self):
        sel = self.rec_tree.selection()
        if not sel:
            messagebox.showwarning("No Selection", "Please select a student row first.")
            return None
        return self.manager.get_by_uuid(sel[0])

    def _rec_view_profile(self):
        s = self._rec_get_selected()
        if s: StudentDetailDialog(self, s)

    def _rec_delete(self):
        s = self._rec_get_selected()
        if not s: return
        if messagebox.askyesno("Confirm Delete", f"⚠️ Delete '{s.name}'?\n\nThis cannot be undone.", icon="warning"):
            self.manager.delete_student(s.uuid)
            self._on_data_change()
            messagebox.showinfo("Deleted", f"'{s.name}' removed.")

    def _delete_by_id(self):
        sid = self.del_id_var.get().strip()
        if not sid:
            messagebox.showwarning("Empty", "Please enter a Student ID."); return
        s = self.manager.get_by_student_id(sid)
        if not s:
            messagebox.showerror("Not Found", f"No student found with ID '{sid}'."); return
        if messagebox.askyesno("Confirm Delete", f"Delete '{s.name}' (ID: {sid})?", icon="warning"):
            self.manager.delete_student(s.uuid)
            self.del_id_var.set("")
            self._on_data_change()
            messagebox.showinfo("Deleted", f"'{s.name}' removed successfully.")

    def _rec_load_for_update(self):
        s = self._rec_get_selected()
        if s:
            self.upd_search_var.set(s.student_id)
            self._populate_update_form(s)
            self._records_show_tab("update")

    def _rec_load_by_id(self):
        sid = self.upd_search_var.get().strip()
        if not sid:
            messagebox.showwarning("Empty", "Enter a Student ID to load."); return
        s = self.manager.get_by_student_id(sid)
        if not s:
            messagebox.showerror("Not Found", f"No student found with ID '{sid}'."); return
        self._populate_update_form(s)

    # ── Inline form (shared Add / Update) ──
    def _build_inline_form(self, parent, mode="add"):
        sf = ScrollableFrame(parent, bg=COLORS["bg_dark"])
        sf.pack(fill="both", expand=True)
        panel = tk.Frame(sf.inner, bg=COLORS["bg_panel"],
                         highlightbackground=COLORS["border"], highlightthickness=1)
        panel.pack(fill="both", expand=True, pady=4)
        panel.columnconfigure(1, weight=1); panel.columnconfigure(3, weight=1)

        def lbl(text, row, col, req=False):
            tk.Label(panel, text=text+(" *" if req else ""), bg=COLORS["bg_panel"],
                     fg=COLORS["text_primary"] if req else COLORS["text_muted"],
                     font=("Segoe UI",10)).grid(row=row, column=col, sticky="w", padx=(16,8), pady=6)

        def ent(row, col, ph=""):
            e = tk.Entry(panel, bg=COLORS["bg_card"], fg=COLORS["text_primary"],
                         insertbackground=COLORS["text_primary"], relief="flat",
                         font=("Segoe UI",11), bd=0, highlightthickness=1,
                         highlightbackground=COLORS["border"], highlightcolor=COLORS["accent"])
            e.grid(row=row, column=col, sticky="ew", padx=(0,16), pady=6, ipady=6)
            if ph:
                e.insert(0,ph); e.config(fg=COLORS["text_muted"])
                e.bind("<FocusIn>",  lambda ev, en=e, p=ph: (en.delete(0,"end"), en.config(fg=COLORS["text_primary"])) if en.get()==p else None)
                e.bind("<FocusOut>", lambda ev, en=e, p=ph: (en.insert(0,p), en.config(fg=COLORS["text_muted"])) if not en.get() else None)
            return e

        def cmb(vals, row, col):
            cb = ttk.Combobox(panel, values=vals, state="readonly", font=("Segoe UI",11))
            cb.grid(row=row, column=col, sticky="ew", padx=(0,16), pady=6, ipady=4)
            return cb

        def sec(text, row):
            f = tk.Frame(panel, bg=COLORS["bg_panel"])
            f.grid(row=row, column=0, columnspan=4, sticky="ew", padx=8, pady=(14,2))
            tk.Label(f, text=text, bg=COLORS["bg_panel"], fg=COLORS["accent"],
                     font=("Segoe UI",10,"bold")).pack(side="left")
            tk.Frame(f, bg=COLORS["border"], height=1).pack(side="left", fill="x", expand=True, padx=(8,0), pady=6)

        sec("👤  Personal Information", 0)
        lbl("Full Name",     1,0,req=True); e_name    = ent(1,1,"e.g. Ahmed Khan")
        lbl("Date of Birth", 1,2);          e_dob     = ent(1,3,"YYYY-MM-DD")
        lbl("Phone",         2,0,req=True); e_phone   = ent(2,1,"+92 300 0000000")
        lbl("Email",         2,2,req=True); e_email   = ent(2,3,"student@email.com")
        lbl("Address",       3,0);          e_address = ent(3,1,"City, Country")

        sec("📚  Academic Information", 4)
        lbl("Student ID",      5,0,req=True); e_sid    = ent(5,1,"e.g. STU-2024-001")
        lbl("Course",          5,2,req=True); cb_course = cmb(COURSES,5,3); cb_course.set(COURSES[0])
        lbl("Enrollment Date", 6,0);          e_enroll = ent(6,1,datetime.now().strftime("%Y-%m-%d"))
        lbl("Grade",           6,2);          cb_grade  = cmb(GRADES,6,3);  cb_grade.set("N/A")
        lbl("Status",          7,0,req=True); cb_status = cmb(STATUSES,7,1);cb_status.set("Active")

        tk.Label(panel, text="* Required fields", bg=COLORS["bg_panel"],
                 fg=COLORS["text_muted"], font=("Segoe UI",9,"italic")).grid(
            row=8, column=0, columnspan=4, sticky="w", padx=16, pady=(6,0))

        refs = dict(e_name=e_name, e_dob=e_dob, e_phone=e_phone, e_email=e_email,
                    e_address=e_address, e_sid=e_sid, e_enroll=e_enroll,
                    cb_course=cb_course, cb_grade=cb_grade, cb_status=cb_status)

        if mode == "add":
            self._add_form = refs
        else:
            self._upd_form = refs
            self._upd_uuid = None

        btn_row = tk.Frame(panel, bg=COLORS["bg_panel"])
        btn_row.grid(row=9, column=0, columnspan=4, sticky="w", padx=12, pady=14)

        if mode == "add":
            tk.Button(btn_row, text="✅  Enroll Student", command=self._rec_save_add,
                      bg=COLORS["accent"], fg="white", font=("Segoe UI",11,"bold"),
                      relief="flat", cursor="hand2", padx=22, pady=8, bd=0,
                      activebackground=COLORS["accent_hover"]).pack(side="left", padx=(0,8))
            tk.Button(btn_row, text="🔄  Clear Form", command=lambda: self._clear_inline_form("add"),
                      bg=COLORS["bg_card"], fg=COLORS["text_muted"], font=("Segoe UI",10),
                      relief="flat", cursor="hand2", padx=16, pady=8, bd=0).pack(side="left")
        else:
            tk.Button(btn_row, text="💾  Save Changes", command=self._rec_save_update,
                      bg=COLORS["warning"], fg="white", font=("Segoe UI",11,"bold"),
                      relief="flat", cursor="hand2", padx=22, pady=8, bd=0,
                      activeforeground="white").pack(side="left", padx=(0,8))
            tk.Button(btn_row, text="🔄  Clear", command=lambda: self._clear_inline_form("update"),
                      bg=COLORS["bg_card"], fg=COLORS["text_muted"], font=("Segoe UI",10),
                      relief="flat", cursor="hand2", padx=16, pady=8, bd=0).pack(side="left")

    # ── Form helpers ──
    PLACEHOLDERS = {
        "e_name":"e.g. Ahmed Khan","e_dob":"YYYY-MM-DD","e_phone":"+92 300 0000000",
        "e_email":"student@email.com","e_address":"City, Country","e_sid":"e.g. STU-2024-001",
    }

    def _get_form_values(self, refs):
        vals = {}
        for key, widget in refs.items():
            if key.startswith("cb_"):
                vals[key] = widget.get()
            else:
                v = widget.get().strip()
                vals[key] = "" if v == self.PLACEHOLDERS.get(key,"") else v
        return vals

    def _validate_form(self, v):
        errs = []
        if not v["e_name"]:  errs.append("• Full Name is required.")
        if not v["e_sid"]:   errs.append("• Student ID is required.")
        if not v["e_email"]: errs.append("• Email is required.")
        elif not validate_email(v["e_email"]): errs.append("• Email format is invalid.")
        if not v["e_phone"]: errs.append("• Phone is required.")
        elif not validate_phone(v["e_phone"]): errs.append("• Phone format is invalid.")
        if not v["cb_course"]: errs.append("• Course is required.")
        if v["e_dob"]:
            try: datetime.strptime(v["e_dob"],"%Y-%m-%d")
            except ValueError: errs.append("• Date of Birth must be YYYY-MM-DD.")
        enroll = v["e_enroll"] or datetime.now().strftime("%Y-%m-%d")
        try: datetime.strptime(enroll,"%Y-%m-%d")
        except ValueError: errs.append("• Enrollment Date must be YYYY-MM-DD.")
        return errs

    def _rec_save_add(self):
        v = self._get_form_values(self._add_form)
        errs = self._validate_form(v)
        if errs: messagebox.showerror("Validation Errors","\n".join(errs)); return
        try:
            s = Student(name=v["e_name"],student_id=v["e_sid"],email=v["e_email"],
                        phone=v["e_phone"],course=v["cb_course"],
                        enrollment_date=v["e_enroll"] or datetime.now().strftime("%Y-%m-%d"),
                        grade=v["cb_grade"],status=v["cb_status"],
                        address=v["e_address"],dob=v["e_dob"])
            self.manager.add_student(s)
            self._on_data_change()
            messagebox.showinfo("Enrolled", f"🎓 {v['e_name']} enrolled!\nUUID: {s.uuid}")
            self._clear_inline_form("add")
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def _rec_save_update(self):
        if not self._upd_uuid:
            messagebox.showwarning("No Student Loaded","Load a student first using the Student ID field above."); return
        v = self._get_form_values(self._upd_form)
        errs = self._validate_form(v)
        if errs: messagebox.showerror("Validation Errors","\n".join(errs)); return
        try:
            data = dict(name=v["e_name"],student_id=v["e_sid"],email=v["e_email"],
                        phone=v["e_phone"],course=v["cb_course"],
                        enrollment_date=v["e_enroll"] or datetime.now().strftime("%Y-%m-%d"),
                        grade=v["cb_grade"],status=v["cb_status"],
                        address=v["e_address"],dob=v["e_dob"])
            self.manager.update_student(self._upd_uuid, data)
            self._on_data_change()
            messagebox.showinfo("Updated", f"✅ {v['e_name']}'s record saved.")
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def _populate_update_form(self, s):
        self._upd_uuid = s.uuid
        refs = self._upd_form
        for key, val in [("e_name",s.name),("e_dob",s.dob),("e_phone",s.phone),
                          ("e_email",s.email),("e_address",s.address),
                          ("e_sid",s.student_id),("e_enroll",s.enrollment_date)]:
            refs[key].delete(0,"end")
            if val: refs[key].insert(0,val); refs[key].config(fg=COLORS["text_primary"])
        if s.course  in COURSES:  refs["cb_course"].set(s.course)
        if s.grade   in GRADES:   refs["cb_grade"].set(s.grade)
        if s.status  in STATUSES: refs["cb_status"].set(s.status)

    def _clear_inline_form(self, mode):
        refs = self._add_form if mode=="add" else self._upd_form
        for key, widget in refs.items():
            if key.startswith("cb_"):
                if key=="cb_course": widget.set(COURSES[0])
                elif key=="cb_grade": widget.set("N/A")
                elif key=="cb_status": widget.set("Active")
            else:
                widget.delete(0,"end")
                ph = self.PLACEHOLDERS.get(key,"")
                if ph: widget.insert(0,ph); widget.config(fg=COLORS["text_muted"])
        if mode=="update": self._upd_uuid = None

    # ── Statistics popup ──
    def _show_stats(self):
        self.page_title.config(text="Statistics")
        st = self.manager.get_stats()
        win = tk.Toplevel(self)
        win.title("System Statistics")
        win.configure(bg=COLORS["bg_dark"])
        win.geometry("500x440")
        win.grab_set()
        tk.Frame(win, bg=COLORS["accent"], height=6).pack(fill="x")
        tk.Label(win, text="📊  System Statistics", bg=COLORS["bg_dark"],
                 fg=COLORS["text_primary"], font=("Segoe UI",15,"bold")).pack(pady=20)
        p = tk.Frame(win, bg=COLORS["bg_panel"], padx=20, pady=16)
        p.pack(fill="both", expand=True, padx=20, pady=(0,16))
        for i,(label,val) in enumerate([("Total Students",st["total"]),("Active",st["active"]),
                                         ("Inactive",st["inactive"]),("Graduated",st["graduated"])]):
            tk.Label(p,text=label,bg=COLORS["bg_panel"],fg=COLORS["text_muted"],font=("Segoe UI",11)).grid(row=i,column=0,sticky="w",pady=6)
            tk.Label(p,text=str(val),bg=COLORS["bg_panel"],fg=COLORS["text_primary"],font=("Segoe UI",11,"bold")).grid(row=i,column=1,sticky="e",pady=6,padx=(40,0))
        if st["courses"]:
            tk.Label(p,text="Courses Breakdown",bg=COLORS["bg_panel"],fg=COLORS["accent"],
                     font=("Segoe UI",10,"bold")).grid(row=4,column=0,columnspan=2,sticky="w",pady=(16,4))
            for j,(course,count) in enumerate(sorted(st["courses"].items(),key=lambda x:-x[1])):
                tk.Label(p,text=f"  {course}",bg=COLORS["bg_panel"],fg=COLORS["text_muted"],font=("Segoe UI",10)).grid(row=5+j,column=0,sticky="w",pady=2)
                tk.Label(p,text=str(count),bg=COLORS["bg_panel"],fg=COLORS["text_primary"],font=("Segoe UI",10,"bold")).grid(row=5+j,column=1,sticky="e",pady=2)
        tk.Button(win,text="Close",command=win.destroy,bg=COLORS["accent"],fg="white",
                  font=("Segoe UI",11,"bold"),relief="flat",cursor="hand2",padx=30,pady=8).pack(pady=(0,16))


# ─── Entry Point ─────────────────────────────────────────────────
if __name__ == "__main__":
    app = StudentManagementApp()
    app.mainloop()