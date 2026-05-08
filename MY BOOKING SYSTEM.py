import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime
import re

# ----------------------------
# DATA & BACKEND LOGIC
# ----------------------------
bookings = []
booking_id = 1
PRICE_PER_HOUR = 200
current_role = None

USERS = {
    "admin": {"password": "1234", "role": "admin"},
    "user":  {"password": "1234", "role": "user"},
}

# ----------------------------
# VALIDATION
# ----------------------------
def is_valid_full_name(name):
    return re.match(r"^[A-Za-z]+ [A-Za-z]\.? [A-Za-z]+$", name)

def is_valid_date(date):
    return re.match(r"^\d{4}-\d{2}-\d{2}$", date)

def is_valid_time(time):
    return re.match(r"^(1[0-2]|0?[1-9]):[0-5][0-9]\s?(AM|PM|am|pm)$", time)

def convert_to_24hr(time_str):
    return datetime.strptime(time_str.upper().strip(), "%I:%M %p")

# ----------------------------
# THEME / STYLE CONSTANTS
# ----------------------------
BG        = "#f0f2f5"
CARD_BG   = "#ffffff"
PRIMARY   = "#2ecc71"
BLUE      = "#3498db"
DANGER    = "#e74c3c"
DARK      = "#2c3e50"
MID       = "#7f8c8d"
LIGHT_LINE= "#ecf0f1"
FONT_HEAD = ("Segoe UI", 22, "bold")
FONT_SUB  = ("Segoe UI", 11)
FONT_BODY = ("Segoe UI", 10)
FONT_BTN  = ("Segoe UI", 10, "bold")
FONT_SMALL= ("Segoe UI", 9)

# ----------------------------
# ROOT WINDOW
# ----------------------------
root = tk.Tk()
root.title("Booking Reservation System")
root.state("zoomed")
root.configure(bg=BG)

container = tk.Frame(root, bg=BG)
container.pack(fill="both", expand=True)
container.grid_rowconfigure(0, weight=1)
container.grid_columnconfigure(0, weight=1)

frames = {}

def show_frame(name):
    frames[name].tkraise()

# ----------------------------
# STYLE HELPERS
# ----------------------------
def card(parent, padx=40, pady=30, width=None):
    outer = tk.Frame(parent, bg=BG)
    outer.place(relx=0.5, rely=0.5, anchor="center")
    inner = tk.Frame(outer, bg=CARD_BG,
                     relief="flat", bd=0,
                     highlightbackground="#d5d8dc",
                     highlightthickness=1)
    if width:
        inner.config(width=width)
    inner.pack(padx=2, pady=2)
    return outer, inner

def section_title(parent, text, color=DARK):
    tk.Label(parent, text=text,
             font=FONT_HEAD, bg=CARD_BG, fg=color).pack(pady=(28, 4))

def divider(parent):
    tk.Frame(parent, bg=LIGHT_LINE, height=1).pack(fill="x", padx=30, pady=8)

def subtitle(parent, text, color=MID):
    tk.Label(parent, text=text,
             font=FONT_SMALL, bg=CARD_BG, fg=color).pack(pady=(0, 10))

def field_group(parent, label_text, hint=""):
    wrap = tk.Frame(parent, bg=CARD_BG)
    wrap.pack(fill="x", padx=40, pady=4)
    row = tk.Frame(wrap, bg=CARD_BG)
    row.pack(fill="x")
    tk.Label(row, text=label_text,
             font=("Segoe UI", 9, "bold"),
             bg=CARD_BG, fg=DARK, width=22, anchor="w").pack(side="left")
    if hint:
        tk.Label(row, text=hint,
                 font=FONT_SMALL, bg=CARD_BG, fg=MID).pack(side="left")
    entry = tk.Entry(wrap,
                     font=FONT_BODY,
                     bg="#f8f9fa", fg=DARK,
                     relief="flat",
                     highlightbackground="#bdc3c7",
                     highlightthickness=1,
                     insertbackground=DARK)
    entry.pack(fill="x", ipady=7, pady=2)
    return entry

def styled_button(parent, text, color, command, width=22, pady=5):
    btn = tk.Button(parent, text=text,
                    font=FONT_BTN,
                    bg=color, fg="white",
                    activebackground=color,
                    activeforeground="white",
                    relief="flat", cursor="hand2",
                    width=width,
                    command=command)
    btn.pack(pady=pady, ipady=6)
    return btn

def back_btn(parent, target="menu"):
    def go_back():
        if target == "menu":
            if current_role == "admin":
                show_frame("admin_menu")
            else:
                show_frame("user_menu")
        else:
            show_frame(target)
    tk.Button(parent, text="← BACK",
              font=FONT_BTN,
              bg="#ecf0f1", fg=DARK,
              activebackground="#d5d8dc",
              relief="flat", cursor="hand2",
              width=22,
              command=go_back).pack(pady=(4, 20), ipady=5)

def badge(parent, text, color):
    tk.Label(parent, text=f"  {text}  ",
             font=("Segoe UI", 8, "bold"),
             bg=color, fg="white",
             relief="flat").pack(pady=(0, 8))

# ----------------------------
# EXIT CONFIRMATION
# ----------------------------
def confirm_exit():
    popup = tk.Toplevel(root)
    popup.title("Confirm Exit")
    popup.geometry("320x180")
    popup.configure(bg=CARD_BG)
    popup.resizable(False, False)
    popup.grab_set()

    tk.Label(popup, text="Exit System",
             font=("Segoe UI", 14, "bold"),
             bg=CARD_BG, fg=DARK).pack(pady=(24, 4))
    tk.Label(popup, text="Are you sure you want to exit?",
             font=FONT_SUB, bg=CARD_BG, fg=MID).pack(pady=4)

    tk.Frame(popup, bg=LIGHT_LINE, height=1).pack(fill="x", padx=20, pady=10)

    btn_row = tk.Frame(popup, bg=CARD_BG)
    btn_row.pack(pady=8)

    tk.Button(btn_row, text="YES, EXIT", bg=DANGER, fg="white",
              font=FONT_BTN, relief="flat", cursor="hand2",
              width=12, command=root.destroy).pack(side="left", padx=8, ipady=6)

    tk.Button(btn_row, text="CANCEL", bg="#ecf0f1", fg=DARK,
              font=FONT_BTN, relief="flat", cursor="hand2",
              width=12, command=popup.destroy).pack(side="left", padx=8, ipady=6)

# ----------------------------
# BUILD ALL FRAMES
# ----------------------------
screen_names = ["login", "admin_menu", "user_menu",
                "add", "view", "update", "search", "delete", "revenue"]

for name in screen_names:
    f = tk.Frame(container, bg=BG)
    frames[name] = f
    f.grid(row=0, column=0, sticky="nsew")

# ============================
# LOGIN SCREEN
# ============================
login_frame = frames["login"]

_, login_card = card(login_frame)
login_card.config(width=420)

header_bar = tk.Frame(login_card, bg=DARK, height=8)
header_bar.pack(fill="x")

tk.Label(login_card, text="🗓", font=("Segoe UI", 36),
         bg=CARD_BG, fg=PRIMARY).pack(pady=(28, 0))

tk.Label(login_card, text="BOOKING SYSTEM",
         font=("Segoe UI", 18, "bold"), bg=CARD_BG, fg=DARK).pack()
tk.Label(login_card, text="LOGIN",
         font=("Segoe UI", 12, "bold"), bg=CARD_BG, fg=PRIMARY).pack()

tk.Frame(login_card, bg=LIGHT_LINE, height=1).pack(fill="x", padx=30, pady=14)

login_user = field_group(login_card, "Username")
login_pass = field_group(login_card, "Password")
login_pass.config(show="●")

login_err = tk.Label(login_card, text="",
                     font=FONT_SMALL, bg=CARD_BG, fg=DANGER)
login_err.pack()

def do_login():
    global current_role
    uname = login_user.get().strip()
    pwd   = login_pass.get().strip()

    if uname in USERS and USERS[uname]["password"] == pwd:
        current_role = USERS[uname]["role"]
        login_user.delete(0, tk.END)
        login_pass.delete(0, tk.END)
        login_err.config(text="")
        if current_role == "admin":
            show_frame("admin_menu")
        else:
            show_frame("user_menu")
    else:
        login_err.config(text="⚠  Invalid username or password")

styled_button(login_card, "LOGIN", PRIMARY, do_login)

tk.Label(login_card,
         text="Admin: admin / 1234     User: user / 1234",
         font=("Segoe UI", 8), bg=CARD_BG, fg=MID).pack(pady=(0, 24))

# ============================
# ADMIN MENU
# ============================
admin_frame = frames["admin_menu"]

_, amenu_card = card(admin_frame)
amenu_card.config(width=380)

tk.Frame(amenu_card, bg=DARK, height=8).pack(fill="x")

tk.Label(amenu_card, text="ADMIN PANEL",
         font=("Segoe UI", 20, "bold"), bg=CARD_BG, fg=DARK).pack(pady=(24, 0))
tk.Label(amenu_card, text="  ADMINISTRATOR  ",
         font=("Segoe UI", 8, "bold"),
         bg="#f39c12", fg="white").pack(pady=(4, 0))
tk.Label(amenu_card, text="Full system access",
         font=FONT_SMALL, bg=CARD_BG, fg=MID).pack(pady=(2, 10))

tk.Frame(amenu_card, bg=LIGHT_LINE, height=1).pack(fill="x", padx=30, pady=6)

admin_items = [
    ("📋  Add Reservation",    PRIMARY, "add"),
    ("📄  View Bookings",      BLUE,    "view"),
    ("✏️   Update Reservation", "#8e44ad", "update"),
    ("🗑️   Delete Reservation", DANGER,  "delete"),
    ("🔍  Search Reservation", "#16a085", "search"),
    ("💰  Compute Revenue",    "#e67e22", "revenue"),
]

for label, color, screen in admin_items:
    tk.Button(amenu_card, text=label,
              font=FONT_BTN, bg=color, fg="white",
              activebackground=color, relief="flat",
              cursor="hand2", width=28,
              command=lambda s=screen: show_frame(s)).pack(pady=3, ipady=7)

tk.Frame(amenu_card, bg=LIGHT_LINE, height=1).pack(fill="x", padx=30, pady=8)

def logout():
    global current_role
    current_role = None
    show_frame("login")

tk.Button(amenu_card, text="🚪  Logout",
          font=FONT_BTN, bg="#ecf0f1", fg=DARK,
          relief="flat", cursor="hand2", width=28,
          command=logout).pack(pady=3, ipady=6)

tk.Button(amenu_card, text="✖  Exit System",
          font=FONT_BTN, bg=DANGER, fg="white",
          relief="flat", cursor="hand2", width=28,
          command=confirm_exit).pack(pady=(3, 24), ipady=6)

# ============================
# USER MENU
# ============================
user_frame = frames["user_menu"]

_, umenu_card = card(user_frame)
umenu_card.config(width=380)

tk.Frame(umenu_card, bg=BLUE, height=8).pack(fill="x")

tk.Label(umenu_card, text="USER PANEL",
         font=("Segoe UI", 20, "bold"), bg=CARD_BG, fg=DARK).pack(pady=(24, 0))
tk.Label(umenu_card, text="  STANDARD USER  ",
         font=("Segoe UI", 8, "bold"),
         bg=BLUE, fg="white").pack(pady=(4, 0))
tk.Label(umenu_card, text="Limited access",
         font=FONT_SMALL, bg=CARD_BG, fg=MID).pack(pady=(2, 10))

tk.Frame(umenu_card, bg=LIGHT_LINE, height=1).pack(fill="x", padx=30, pady=6)

user_items = [
    ("📋  Add Reservation",    PRIMARY, "add"),
    ("📄  View Bookings",      BLUE,    "view"),
    ("🔍  Search Reservation", "#16a085", "search"),
]

for label, color, screen in user_items:
    tk.Button(umenu_card, text=label,
              font=FONT_BTN, bg=color, fg="white",
              activebackground=color, relief="flat",
              cursor="hand2", width=28,
              command=lambda s=screen: show_frame(s)).pack(pady=3, ipady=7)

tk.Frame(umenu_card, bg=LIGHT_LINE, height=1).pack(fill="x", padx=30, pady=8)

tk.Button(umenu_card, text="🚪  Logout",
          font=FONT_BTN, bg="#ecf0f1", fg=DARK,
          relief="flat", cursor="hand2", width=28,
          command=logout).pack(pady=3, ipady=6)

tk.Button(umenu_card, text="✖  Exit System",
          font=FONT_BTN, bg=DANGER, fg="white",
          relief="flat", cursor="hand2", width=28,
          command=confirm_exit).pack(pady=(3, 24), ipady=6)

# ============================
# ADD RESERVATION
# ============================
add_frame = frames["add"]

_, add_card = card(add_frame)
add_card.config(width=480)

tk.Frame(add_card, bg=PRIMARY, height=8).pack(fill="x")
section_title(add_card, "📋 Add Reservation", PRIMARY)
subtitle(add_card, "Fill in all fields to create a new booking")
divider(add_card)

e_name  = field_group(add_card, "Full Name", "  First M. Last")
e_date  = field_group(add_card, "Date", "  YYYY-MM-DD")
e_start = field_group(add_card, "Start Time", "  e.g. 02:30 PM")
e_end   = field_group(add_card, "End Time", "  e.g. 05:00 PM")

add_msg = tk.Label(add_card, text="", font=FONT_SMALL, bg=CARD_BG, fg=DANGER)
add_msg.pack()

def add_reservation():
    global booking_id
    name  = e_name.get().strip()
    date  = e_date.get().strip()
    start = e_start.get().strip()
    end   = e_end.get().strip()

    add_msg.config(text="", fg=DANGER)

    if not name or not date or not start or not end:
        add_msg.config(text="⚠  All fields are required!")
        return
    if not is_valid_full_name(name):
        add_msg.config(text="⚠  Name format: First M. Last")
        return
    if not is_valid_date(date):
        add_msg.config(text="⚠  Date format: YYYY-MM-DD")
        return
    if not is_valid_time(start) or not is_valid_time(end):
        add_msg.config(text="⚠  Use format: HH:MM AM/PM")
        return

    start_dt = convert_to_24hr(start)
    end_dt   = convert_to_24hr(end)

    if end_dt <= start_dt:
        add_msg.config(text="⚠  End time must be after start time!")
        return

    for b in bookings:
        if b["name"].lower() == name.lower() and b["date"] == date:
            b_start = convert_to_24hr(b["start"])
            b_end   = convert_to_24hr(b["end"])
            if not (end_dt <= b_start or start_dt >= b_end):
                add_msg.config(text="⚠  Booking conflict detected!")
                return

    bookings.append({"id": booking_id, "name": name,
                     "date": date, "start": start, "end": end})
    booking_id += 1

    add_msg.config(text="✔  Reservation saved successfully!", fg=PRIMARY)
    for e in [e_name, e_date, e_start, e_end]:
        e.delete(0, tk.END)

btn_row_add = tk.Frame(add_card, bg=CARD_BG)
btn_row_add.pack(pady=8)

tk.Button(btn_row_add, text="SAVE",
          font=FONT_BTN, bg=PRIMARY, fg="white",
          relief="flat", cursor="hand2", width=14,
          command=add_reservation).pack(side="left", padx=6, ipady=7)

tk.Button(btn_row_add, text="← BACK",
          font=FONT_BTN, bg="#ecf0f1", fg=DARK,
          relief="flat", cursor="hand2", width=14,
          command=lambda: show_frame("admin_menu" if current_role=="admin" else "user_menu")
          ).pack(side="left", padx=6, ipady=7)

tk.Frame(add_card, bg=CARD_BG, height=16).pack()

# ============================
# VIEW BOOKINGS
# ============================
view_frame = frames["view"]

_, view_card = card(view_frame)
view_card.config(width=720)

tk.Frame(view_card, bg=BLUE, height=8).pack(fill="x")
section_title(view_card, "📄 All Bookings", BLUE)
subtitle(view_card, "Live booking table — click Refresh to update")
divider(view_card)

style = ttk.Style()
style.theme_use("clam")
style.configure("Custom.Treeview",
                background=CARD_BG,
                foreground=DARK,
                fieldbackground=CARD_BG,
                rowheight=30,
                font=FONT_BODY)
style.configure("Custom.Treeview.Heading",
                background=DARK,
                foreground="white",
                font=("Segoe UI", 9, "bold"),
                relief="flat")
style.map("Custom.Treeview", background=[("selected", "#d6eaf8")])

tree_wrap = tk.Frame(view_card, bg=CARD_BG)
tree_wrap.pack(padx=30, pady=8, fill="both")

tree = ttk.Treeview(tree_wrap,
                    columns=("ID", "Name", "Date", "Start", "End"),
                    show="headings",
                    style="Custom.Treeview",
                    height=12)

col_widths = {"ID": 50, "Name": 200, "Date": 110, "Start": 110, "End": 110}
for col in ("ID", "Name", "Date", "Start", "End"):
    tree.heading(col, text=col)
    tree.column(col, width=col_widths[col], anchor="center")

scrollbar = ttk.Scrollbar(tree_wrap, orient="vertical", command=tree.yview)
tree.configure(yscrollcommand=scrollbar.set)
tree.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

def refresh_table():
    for row in tree.get_children():
        tree.delete(row)
    for b in bookings:
        tree.insert("", "end",
                    values=(b["id"], b["name"], b["date"], b["start"], b["end"]))

count_lbl = tk.Label(view_card, text="", font=FONT_SMALL, bg=CARD_BG, fg=MID)
count_lbl.pack()

def refresh_and_count():
    refresh_table()
    count_lbl.config(text=f"{len(bookings)} booking(s) found")

btn_row_view = tk.Frame(view_card, bg=CARD_BG)
btn_row_view.pack(pady=8)

tk.Button(btn_row_view, text="🔄  REFRESH",
          font=FONT_BTN, bg=BLUE, fg="white",
          relief="flat", cursor="hand2", width=14,
          command=refresh_and_count).pack(side="left", padx=6, ipady=7)

tk.Button(btn_row_view, text="← BACK",
          font=FONT_BTN, bg="#ecf0f1", fg=DARK,
          relief="flat", cursor="hand2", width=14,
          command=lambda: show_frame("admin_menu" if current_role=="admin" else "user_menu")
          ).pack(side="left", padx=6, ipady=7)

tk.Frame(view_card, bg=CARD_BG, height=14).pack()

# ============================
# UPDATE RESERVATION (ADMIN)
# ============================
upd_frame = frames["update"]

_, upd_card = card(upd_frame)
upd_card.config(width=480)

tk.Frame(upd_card, bg="#8e44ad", height=8).pack(fill="x")
section_title(upd_card, "✏️ Update Reservation", "#8e44ad")
subtitle(upd_card, "Enter the Booking ID, then edit the fields")
divider(upd_card)

e_uid   = field_group(upd_card, "Booking ID")
e_uname = field_group(upd_card, "New Name", "  First M. Last")
e_udate = field_group(upd_card, "New Date", "  YYYY-MM-DD")
e_ustart= field_group(upd_card, "New Start Time", "  HH:MM AM/PM")
e_uend  = field_group(upd_card, "New End Time", "  HH:MM AM/PM")

upd_msg = tk.Label(upd_card, text="", font=FONT_SMALL, bg=CARD_BG, fg=DANGER)
upd_msg.pack()

def update_reservation():
    upd_msg.config(text="", fg=DANGER)
    try:
        uid = int(e_uid.get())
    except:
        upd_msg.config(text="⚠  Please enter a valid numeric ID")
        return

    for b in bookings:
        if b["id"] == uid:
            b["name"]  = e_uname.get().strip()
            b["date"]  = e_udate.get().strip()
            b["start"] = e_ustart.get().strip()
            b["end"]   = e_uend.get().strip()
            upd_msg.config(text="✔  Reservation updated successfully!", fg=PRIMARY)
            for e in [e_uid, e_uname, e_udate, e_ustart, e_uend]:
                e.delete(0, tk.END)
            return

    upd_msg.config(text="⚠  Booking ID not found")

btn_row_upd = tk.Frame(upd_card, bg=CARD_BG)
btn_row_upd.pack(pady=8)

tk.Button(btn_row_upd, text="UPDATE",
          font=FONT_BTN, bg="#8e44ad", fg="white",
          relief="flat", cursor="hand2", width=14,
          command=update_reservation).pack(side="left", padx=6, ipady=7)

tk.Button(btn_row_upd, text="← BACK",
          font=FONT_BTN, bg="#ecf0f1", fg=DARK,
          relief="flat", cursor="hand2", width=14,
          command=lambda: show_frame("admin_menu")).pack(side="left", padx=6, ipady=7)

tk.Frame(upd_card, bg=CARD_BG, height=14).pack()

# ============================
# SEARCH RESERVATION
# ============================
srch_frame = frames["search"]

_, srch_card = card(srch_frame)
srch_card.config(width=480)

tk.Frame(srch_card, bg="#16a085", height=8).pack(fill="x")
section_title(srch_card, "🔍 Search Reservation", "#16a085")
subtitle(srch_card, "Search by Booking ID or Full Name")
divider(srch_card)

e_search = field_group(srch_card, "Search Query", "  ID or Name")

result_box = tk.Frame(srch_card, bg="#f8f9fa",
                      highlightbackground="#bdc3c7",
                      highlightthickness=1)
result_box.pack(fill="x", padx=40, pady=8)

result_lbl = tk.Label(result_box, text="Results will appear here",
                      font=FONT_BODY, bg="#f8f9fa", fg=MID,
                      justify="left", anchor="w",
                      wraplength=360)
result_lbl.pack(padx=16, pady=14, anchor="w")

def search_reservation():
    keyword = e_search.get().strip()
    for b in bookings:
        if keyword == str(b["id"]) or keyword.lower() == b["name"].lower():
            result_lbl.config(
                fg=DARK,
                text=(f"🆔 ID:     {b['id']}\n"
                      f"👤 Name:   {b['name']}\n"
                      f"📅 Date:   {b['date']}\n"
                      f"⏱  Start:  {b['start']}\n"
                      f"⏱  End:    {b['end']}")
            )
            return
    result_lbl.config(fg=DANGER, text="⚠  Reservation not found.")

btn_row_srch = tk.Frame(srch_card, bg=CARD_BG)
btn_row_srch.pack(pady=8)

tk.Button(btn_row_srch, text="🔍 SEARCH",
          font=FONT_BTN, bg="#16a085", fg="white",
          relief="flat", cursor="hand2", width=14,
          command=search_reservation).pack(side="left", padx=6, ipady=7)

tk.Button(btn_row_srch, text="← BACK",
          font=FONT_BTN, bg="#ecf0f1", fg=DARK,
          relief="flat", cursor="hand2", width=14,
          command=lambda: show_frame("admin_menu" if current_role=="admin" else "user_menu")
          ).pack(side="left", padx=6, ipady=7)

tk.Frame(srch_card, bg=CARD_BG, height=14).pack()

# ============================
# DELETE RESERVATION (ADMIN)
# ============================
del_frame = frames["delete"]

_, del_card = card(del_frame)
del_card.config(width=420)

tk.Frame(del_card, bg=DANGER, height=8).pack(fill="x")
section_title(del_card, "🗑️ Delete Reservation", DANGER)
subtitle(del_card, "Enter the Booking ID to permanently remove it")
divider(del_card)

e_delete = field_group(del_card, "Booking ID")

del_msg = tk.Label(del_card, text="", font=FONT_SMALL, bg=CARD_BG, fg=DANGER)
del_msg.pack()

def confirm_delete():
    del_msg.config(text="", fg=DANGER)
    try:
        did = int(e_delete.get())
    except:
        del_msg.config(text="⚠  Please enter a valid numeric ID")
        return

    target = None
    for b in bookings:
        if b["id"] == did:
            target = b
            break

    if not target:
        del_msg.config(text="⚠  Booking ID not found")
        return

    popup = tk.Toplevel(root)
    popup.title("Confirm Delete")
    popup.geometry("360x200")
    popup.configure(bg=CARD_BG)
    popup.resizable(False, False)
    popup.grab_set()

    tk.Label(popup, text="⚠ Confirm Deletion",
             font=("Segoe UI", 13, "bold"),
             bg=CARD_BG, fg=DANGER).pack(pady=(20, 4))

    tk.Label(popup,
             text=f"Delete booking #{target['id']} for\n{target['name']} on {target['date']}?",
             font=FONT_SUB, bg=CARD_BG, fg=DARK).pack(pady=6)

    tk.Frame(popup, bg=LIGHT_LINE, height=1).pack(fill="x", padx=20, pady=8)

    row = tk.Frame(popup, bg=CARD_BG)
    row.pack()

    def do_delete():
        bookings.remove(target)
        popup.destroy()
        e_delete.delete(0, tk.END)
        del_msg.config(text="✔  Reservation deleted.", fg=PRIMARY)

    tk.Button(row, text="YES, DELETE", bg=DANGER, fg="white",
              font=FONT_BTN, relief="flat", cursor="hand2",
              width=13, command=do_delete).pack(side="left", padx=6, ipady=6)

    tk.Button(row, text="CANCEL", bg="#ecf0f1", fg=DARK,
              font=FONT_BTN, relief="flat", cursor="hand2",
              width=13, command=popup.destroy).pack(side="left", padx=6, ipady=6)

btn_row_del = tk.Frame(del_card, bg=CARD_BG)
btn_row_del.pack(pady=8)

tk.Button(btn_row_del, text="DELETE",
          font=FONT_BTN, bg=DANGER, fg="white",
          relief="flat", cursor="hand2", width=14,
          command=confirm_delete).pack(side="left", padx=6, ipady=7)

tk.Button(btn_row_del, text="← BACK",
          font=FONT_BTN, bg="#ecf0f1", fg=DARK,
          relief="flat", cursor="hand2", width=14,
          command=lambda: show_frame("admin_menu")).pack(side="left", padx=6, ipady=7)

tk.Frame(del_card, bg=CARD_BG, height=14).pack()

# ============================
# REVENUE (ADMIN)
# ============================
rev_frame = frames["revenue"]

_, rev_card = card(rev_frame)
rev_card.config(width=420)

tk.Frame(rev_card, bg="#e67e22", height=8).pack(fill="x")
section_title(rev_card, "💰 Revenue Report", "#e67e22")
subtitle(rev_card, f"Rate: ₱{PRICE_PER_HOUR}/hour · All bookings included")
divider(rev_card)

rev_display = tk.Frame(rev_card, bg="#fef9f0",
                        highlightbackground="#f0c075",
                        highlightthickness=1)
rev_display.pack(fill="x", padx=40, pady=8)

rev_title_lbl = tk.Label(rev_display, text="Total Revenue",
                          font=("Segoe UI", 10, "bold"),
                          bg="#fef9f0", fg=MID)
rev_title_lbl.pack(pady=(16, 2))

rev_amount_lbl = tk.Label(rev_display, text="₱ —",
                           font=("Segoe UI", 32, "bold"),
                           bg="#fef9f0", fg="#e67e22")
rev_amount_lbl.pack(pady=(0, 4))

rev_detail_lbl = tk.Label(rev_display, text="",
                           font=FONT_SMALL, bg="#fef9f0", fg=MID)
rev_detail_lbl.pack(pady=(0, 16))

def compute_revenue():
    total = 0
    for b in bookings:
        s = convert_to_24hr(b["start"])
        e = convert_to_24hr(b["end"])
        total += ((e - s).seconds / 3600) * PRICE_PER_HOUR

    rev_amount_lbl.config(text=f"₱ {int(total):,}")
    rev_detail_lbl.config(
        text=f"{len(bookings)} booking(s) · ₱{PRICE_PER_HOUR}/hr"
    )

btn_row_rev = tk.Frame(rev_card, bg=CARD_BG)
btn_row_rev.pack(pady=8)

tk.Button(btn_row_rev, text="COMPUTE",
          font=FONT_BTN, bg="#e67e22", fg="white",
          relief="flat", cursor="hand2", width=14,
          command=compute_revenue).pack(side="left", padx=6, ipady=7)

tk.Button(btn_row_rev, text="← BACK",
          font=FONT_BTN, bg="#ecf0f1", fg=DARK,
          relief="flat", cursor="hand2", width=14,
          command=lambda: show_frame("admin_menu")).pack(side="left", padx=6, ipady=7)

tk.Frame(rev_card, bg=CARD_BG, height=14).pack()

# ----------------------------
# LAUNCH
# ----------------------------
show_frame("login")
root.mainloop()