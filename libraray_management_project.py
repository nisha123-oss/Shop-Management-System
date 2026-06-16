
# ============================================================
# SHOP MANAGEMENT SYSTEM (CustomTkinter + MySQL)
# Theme: Dark
# Default Admin Credentials:
# Username : username
# Password : ng
# ============================================================

import customtkinter as ctk
from tkinter import messagebox, ttk
import tkinter as tk
import mysql.connector

# ---------------- DATABASE ----------------
mydb = mysql.connector.connect(
    host="localhost",
    user="root",
    passwd="nisha123"
)
cur = mydb.cursor()
cur.execute("CREATE DATABASE IF NOT EXISTS sales_new")
cur.execute("USE sales_new")
cur.execute("CREATE TABLE IF NOT EXISTS login(username VARCHAR(25), password VARCHAR(25))")
cur.execute("CREATE TABLE IF NOT EXISTS stock(code INT, name VARCHAR(25), quantity INT, price INT)")
cur.execute("CREATE TABLE IF NOT EXISTS purchase(date DATE, name VARCHAR(25), code INT, amount INT)")
mydb.commit()

cur.execute("SELECT COUNT(*) FROM login")
if cur.fetchone()[0] == 0:
    cur.execute("INSERT INTO login VALUES(%s,%s)", ("username", "ng"))
    mydb.commit()

# ---------------- APP ----------------
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

app = ctk.CTk()
app.geometry("1000x650")
app.title("Shop Management System")

customer_amount = 0

def clear(frame):
    for w in frame.winfo_children():
        w.destroy()

container = ctk.CTkFrame(app, corner_radius=15)
container.pack(fill="both", expand=True, padx=20, pady=20)

def show_home():
    clear(container)
    title = ctk.CTkLabel(
        container,
        text="🛒 SHOP MANAGEMENT SYSTEM",
        font=("Arial", 34, "bold")
    )
    title.pack(pady=(50,10))

    ctk.CTkLabel(
        container,
        text="Welcome to Our Shop",
        font=("Arial", 18)
    ).pack(pady=10)

    ctk.CTkButton(
        container,
        text="👨‍💼 Admin Login",
        width=300,
        height=50,
        command=admin_login
    ).pack(pady=15)

    ctk.CTkButton(
        container,
        text="👤 Customer Portal",
        width=300,
        height=50,
        command=customer_menu
    ).pack(pady=15)

    ctk.CTkButton(
        container,
        text="🚪 Exit",
        width=300,
        height=50,
        command=app.destroy
    ).pack(pady=15)

def admin_login():
    win = ctk.CTkToplevel(app)
    win.title("Admin Login")
    win.geometry("350x220")

    ctk.CTkLabel(win, text="Admin Login", font=("Arial",24,"bold")).pack(pady=20)
    entry = ctk.CTkEntry(win, placeholder_text="Enter Password", show="*", width=220)
    entry.pack(pady=15)

    def check():
        cur.execute("SELECT * FROM login")
        username, pwd = cur.fetchone()
        if entry.get() == pwd:
            win.destroy()
            admin_dashboard()
        else:
            messagebox.showerror("Error", "Wrong Password!")

    ctk.CTkButton(win, text="Login", command=check).pack(pady=15)

def admin_dashboard():
    clear(container)
    ctk.CTkLabel(container, text="ADMIN DASHBOARD", font=("Arial",30,"bold")).pack(pady=20)

    grid = ctk.CTkFrame(container)
    grid.pack(pady=20)

    def add_product():
        top = ctk.CTkToplevel(app)
        top.geometry("350x350")
        top.title("Add Product")

        code = ctk.CTkEntry(top, placeholder_text="Product Code")
        name = ctk.CTkEntry(top, placeholder_text="Product Name")
        qty = ctk.CTkEntry(top, placeholder_text="Quantity")
        price = ctk.CTkEntry(top, placeholder_text="Price")

        for x in (code,name,qty,price):
            x.pack(pady=10)

        def save():
            cur.execute(
                "INSERT INTO stock VALUES(%s,%s,%s,%s)",
                (int(code.get()), name.get(), int(qty.get()), int(price.get()))
            )
            mydb.commit()
            messagebox.showinfo("Success", "Product Added")
            top.destroy()

        ctk.CTkButton(top, text="Save", command=save).pack(pady=10)

    def update_price():
        top = ctk.CTkToplevel(app)
        top.geometry("300x250")
        c = ctk.CTkEntry(top, placeholder_text="Product Code")
        p = ctk.CTkEntry(top, placeholder_text="New Price")
        c.pack(pady=15)
        p.pack(pady=15)

        def update():
            cur.execute("UPDATE stock SET price=%s WHERE code=%s",
                        (int(p.get()), int(c.get())))
            mydb.commit()
            messagebox.showinfo("Updated", "Price Updated")
            top.destroy()

        ctk.CTkButton(top, text="Update", command=update).pack(pady=15)

    def delete_product():
        top = ctk.CTkToplevel(app)
        top.geometry("300x200")
        c = ctk.CTkEntry(top, placeholder_text="Product Code")
        c.pack(pady=20)

        def delete():
            cur.execute("DELETE FROM stock WHERE code=%s", (int(c.get()),))
            mydb.commit()
            messagebox.showinfo("Deleted", "Product Deleted")
            top.destroy()

        ctk.CTkButton(top, text="Delete", command=delete).pack()

    def view_stock():
        top = ctk.CTkToplevel(app)
        top.geometry("600x400")
        tree = ttk.Treeview(top, columns=("Code","Name","Qty","Price"), show="headings")
        for col in ("Code","Name","Qty","Price"):
            tree.heading(col, text=col)
        cur.execute("SELECT * FROM stock")
        for row in cur.fetchall():
            tree.insert("", "end", values=row)
        tree.pack(fill="both", expand=True)

    def change_password():
        top = ctk.CTkToplevel(app)
        top.geometry("320x250")
        old = ctk.CTkEntry(top, placeholder_text="Old Password", show="*")
        new = ctk.CTkEntry(top, placeholder_text="New Password", show="*")
        old.pack(pady=15)
        new.pack(pady=15)

        def save():
            cur.execute("SELECT * FROM login")
            u,p = cur.fetchone()
            if old.get()==p:
                cur.execute("UPDATE login SET password=%s",(new.get(),))
                mydb.commit()
                messagebox.showinfo("Success","Password Updated")
                top.destroy()
            else:
                messagebox.showerror("Error","Wrong Password")

        ctk.CTkButton(top,text="Save",command=save).pack(pady=15)

    buttons = [
        ("➕ Add Product", add_product),
        ("✏️ Update Price", update_price),
        ("❌ Delete Product", delete_product),
        ("📦 View Stock", view_stock),
        ("🔑 Change Password", change_password),
        ("🏠 Home", show_home)
    ]

    r = c = 0
    for txt, cmd in buttons:
        ctk.CTkButton(grid, text=txt, width=220, height=60, command=cmd)\
            .grid(row=r, column=c, padx=15, pady=15)
        c += 1
        if c == 2:
            c = 0
            r += 1

def customer_menu():
    clear(container)
    ctk.CTkLabel(container, text="CUSTOMER PORTAL", font=("Arial",30,"bold")).pack(pady=20)

    def view_products():
        top = ctk.CTkToplevel(app)
        top.geometry("600x400")
        tree = ttk.Treeview(top, columns=("Code","Name","Qty","Price"), show="headings")
        for col in ("Code","Name","Qty","Price"):
            tree.heading(col, text=col)
        cur.execute("SELECT * FROM stock")
        for row in cur.fetchall():
            tree.insert("", "end", values=row)
        tree.pack(fill="both", expand=True)

    def buy_product():
        top = ctk.CTkToplevel(app)
        top.geometry("350x350")
        name = ctk.CTkEntry(top, placeholder_text="Customer Name")
        code = ctk.CTkEntry(top, placeholder_text="Product Code")
        qty = ctk.CTkEntry(top, placeholder_text="Quantity")
        name.pack(pady=10)
        code.pack(pady=10)
        qty.pack(pady=10)

        def purchase():
            global customer_amount
            cur.execute("SELECT * FROM stock WHERE code=%s", (int(code.get()),))
            row = cur.fetchone()
            if not row:
                messagebox.showerror("Error","Product Not Found")
                return
            pcode,pname,stock_qty,price = row
            if int(qty.get()) > stock_qty:
                messagebox.showerror("Error","Insufficient Stock")
                return
            total = price * int(qty.get())
            cur.execute("UPDATE stock SET quantity=%s WHERE code=%s",
                        (stock_qty-int(qty.get()), pcode))
            cur.execute("INSERT INTO purchase VALUES(NOW(),%s,%s,%s)",
                        (name.get(), pcode, total))
            mydb.commit()
            customer_amount = total
            messagebox.showinfo("Success", f"Bill Amount: ₹{total}")
            top.destroy()

        ctk.CTkButton(top, text="Purchase", command=purchase).pack(pady=15)

    def payment():
        messagebox.showinfo("Payment", f"Amount to be paid: ₹{customer_amount}")

    ctk.CTkButton(container, text="🛒 Buy Product", width=300, height=50,
                  command=buy_product).pack(pady=12)
    ctk.CTkButton(container, text="📋 View Products", width=300, height=50,
                  command=view_products).pack(pady=12)
    ctk.CTkButton(container, text="💳 Payment", width=300, height=50,
                  command=payment).pack(pady=12)
    ctk.CTkButton(container, text="🏠 Home", width=300, height=50,
                  command=show_home).pack(pady=12)

show_home()
app.mainloop()
