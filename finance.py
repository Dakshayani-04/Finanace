# finance_builtin.py

import tkinter as tk
from tkinter import messagebox, ttk, filedialog
import sqlite3
import csv

# ---------- Database Setup ----------
conn = sqlite3.connect('finance.db')
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    type TEXT NOT NULL,
    category TEXT NOT NULL,
    amount REAL NOT NULL,
    date TEXT NOT NULL
)
""")
conn.commit()

# ---------- Functions ----------
def add_transaction():
    t_type = type_var.get()
    category = category_entry.get()
    amount = amount_entry.get()
    date = date_entry.get()

    if not category or not amount or not date:
        messagebox.showwarning("Input Error", "Please fill all fields")
        return

    try:
        amount = float(amount)
    except:
        messagebox.showwarning("Input Error", "Amount must be a number")
        return

    cursor.execute("INSERT INTO transactions (type, category, amount, date) VALUES (?, ?, ?, ?)",
                   (t_type, category, amount, date))
    conn.commit()
    messagebox.showinfo("Success", "Transaction added")
    clear_entries()
    show_transactions()

def clear_entries():
    category_entry.delete(0, tk.END)
    amount_entry.delete(0, tk.END)
    date_entry.delete(0, tk.END)

def show_transactions():
    for row in tree.get_children():
        tree.delete(row)
    cursor.execute("SELECT * FROM transactions")
    rows = cursor.fetchall()
    for row in rows:
        tree.insert('', tk.END, values=row)

def show_summary():
    cursor.execute("SELECT type, category, SUM(amount) FROM transactions GROUP BY type, category")
    rows = cursor.fetchall()
    if not rows:
        messagebox.showinfo("No Data", "No transactions to summarize")
        return

    summary = "Summary of Transactions:\n\n"
    for r in rows:
        summary += f"{r[0]} - {r[1]}: {r[2]:.2f}\n"

    messagebox.showinfo("Transaction Summary", summary)

def export_csv():
    cursor.execute("SELECT * FROM transactions")
    rows = cursor.fetchall()
    if not rows:
        messagebox.showinfo("No Data", "No transactions to export")
        return

    file_path = filedialog.asksaveasfilename(defaultextension=".csv")
    if file_path:
        with open(file_path, mode='w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['ID','Type','Category','Amount','Date'])
            writer.writerows(rows)
        messagebox.showinfo("Exported", f"Transactions exported to {file_path}")

# ---------- GUI ----------
root = tk.Tk()
root.title("Finance Dashboard (Built-in Python)")
root.geometry("800x500")

# Input Frame
frame = tk.Frame(root)
frame.pack(pady=10)

type_var = tk.StringVar(value="Expense")
tk.Radiobutton(frame, text="Expense", variable=type_var, value="Expense").grid(row=0, column=0)
tk.Radiobutton(frame, text="Income", variable=type_var, value="Income").grid(row=0, column=1)

tk.Label(frame, text="Category").grid(row=1, column=0, padx=5, pady=5)
category_entry = tk.Entry(frame)
category_entry.grid(row=1, column=1, padx=5, pady=5)

tk.Label(frame, text="Amount").grid(row=1, column=2, padx=5, pady=5)
amount_entry = tk.Entry(frame)
amount_entry.grid(row=1, column=3, padx=5, pady=5)

tk.Label(frame, text="Date (YYYY-MM-DD)").grid(row=1, column=4, padx=5, pady=5)
date_entry = tk.Entry(frame)
date_entry.grid(row=1, column=5, padx=5, pady=5)

tk.Button(frame, text="Add Transaction", command=add_transaction).grid(row=2, column=0, pady=10)
tk.Button(frame, text="Show Summary", command=show_summary).grid(row=2, column=1, pady=10)
tk.Button(frame, text="Export CSV", command=export_csv).grid(row=2, column=2, pady=10)

# Treeview for transactions
columns = ('ID','Type','Category','Amount','Date')
tree = ttk.Treeview(root, columns=columns, show='headings')
for col in columns:
    tree.heading(col, text=col)
tree.pack(fill=tk.BOTH, expand=True)

show_transactions()
root.mainloop()
