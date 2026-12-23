import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

conn = sqlite3.connect("movies.db")
conn.execute("CREATE TABLE IF NOT EXISTS movies_table (movies_id INTEGER PRIMARY KEY AUTOINCREMENT, movies_name TEXT, movies_duration TEXT, movies_genre TEXT, movies_year INTEGER, movies_ratings REAL)")
conn.commit()

def read_form():
    name = name_entry.get().strip()
    duration = duration_entry.get().strip()
    genre = genre_entry.get().strip()
    try:
        movie_id = int(id_entry.get().strip())
        year = int(year_entry.get().strip())
        rating = float(rating_entry.get().strip())
    except ValueError:
        messagebox.showwarning("Invalid input", "ID and year must be whole numbers, rating must be a number.")
        return None
    if not name:
        messagebox.showwarning("Missing", "Please enter a movie name")
        return None
    if not duration.isdecimal():
        messagebox.showwarning("Invalid input", "Duration must be a whole number of minutes")
        return None
    if movie_id < 0 or year < 0 or not 0 <= rating <= 10:
        messagebox.showwarning("Invalid input", "No negative values, and rating must be 0 to 10")
        return None
    return movie_id, name, duration, genre, year, rating

def id_exists(movie_id):
    result = conn.execute("SELECT movies_id FROM movies_table WHERE movies_id = ?", (movie_id,))
    return result.fetchone() is not None

def is_duplicate(name, year, movie_id):
    # Same name and year on a different ID counts as a duplicate
    result = conn.execute(
        "SELECT movies_id FROM movies_table WHERE movies_name = ? COLLATE NOCASE AND movies_year = ? AND movies_id != ?",
        (name, year, movie_id))
    return result.fetchone() is not None

def add():
    data = read_form()
    if data is None:
        return
    movie_id, name, duration, genre, year, rating = data

    if id_exists(movie_id):
        messagebox.showerror("Error", "ID already exists")
        return
    if is_duplicate(name, year, movie_id):
        messagebox.showwarning("Duplicate", "This movie (same name and year) already exists")
        return

    conn.execute("INSERT INTO movies_table (movies_id, movies_name, movies_duration, movies_genre, movies_year, movies_ratings) VALUES (?, ?, ?, ?, ?, ?)",
                 (movie_id, name, duration, genre, year, rating))
    conn.commit()
    show()
    messagebox.showinfo("Success", "Movie added")

def update():
    data = read_form()
    if data is None:
        return
    movie_id, name, duration, genre, year, rating = data

    if not id_exists(movie_id):
        messagebox.showerror("Error", "No movie with this ID")
        return
    if is_duplicate(name, year, movie_id):
        messagebox.showwarning("Duplicate", "Another movie already has this name and year")
        return

    conn.execute("UPDATE movies_table SET movies_name = ?, movies_duration = ?, movies_genre = ?, movies_year = ?, movies_ratings = ? WHERE movies_id = ?",
                 (name, duration, genre, year, rating, movie_id))
    conn.commit()
    show()
    messagebox.showinfo("Success", "Movie updated")

def delete():
    try:
        movie_id = int(id_entry.get().strip())
    except ValueError:
        messagebox.showwarning("Invalid input", "Enter a valid ID")
        return

    if not id_exists(movie_id):
        messagebox.showerror("Error", "No movie with this ID")
        return
    if not messagebox.askyesno("Confirm", "Delete movie " + str(movie_id) + "?"):
        return

    conn.execute("DELETE FROM movies_table WHERE movies_id = ?", (movie_id,))
    conn.commit()
    show()
    messagebox.showinfo("Success", "Movie deleted")

def show(name=""):
    for item in table.get_children():
        table.delete(item)
    for row in conn.execute("SELECT * FROM movies_table WHERE movies_name LIKE ?", (name + "%",)):
        table.insert("", tk.END, values=row)

def search():
    name = name_entry.get().strip()
    if not name:
        messagebox.showwarning("Missing", "Type a movie name to search")
        return
    show(name)
    if not table.get_children():
        messagebox.showerror("Error", "No movies found")

def clear():
    for box in (id_entry, name_entry, duration_entry, genre_entry, year_entry, rating_entry):
        box.delete(0, tk.END)
    show()

def on_select(event):
    selected = table.selection()
    if not selected:
        return
    row = table.item(selected[0])["values"]
    boxes = [id_entry, name_entry, duration_entry, genre_entry, year_entry, rating_entry]
    for i in range(6):
        boxes[i].delete(0, tk.END)
        boxes[i].insert(0, row[i])

def on_close():
    conn.close()
    root.destroy()

root = tk.Tk()
root.geometry("780x620")
root.title("Movies Database System")
root.config(bg="#f3eef8")

# Big heading
tk.Label(root, text="MOVIE MANAGEMENT SYSTEM", bg="#5b2a86", fg="white", font=("Arial", 20, "bold"), pady=10).pack(fill="x")

# Table heading colour
style = ttk.Style()
style.theme_use("clam")
style.configure("Treeview.Heading", background="#5b2a86", foreground="white", font=("Arial", 10, "bold"))
style.map("Treeview.Heading", background=[("active", "#5b2a86")])

frame1 = tk.Frame(root, bg="#f3eef8")
frame1.pack(padx=5, pady=5)

tk.Label(frame1, bg="#f3eef8", text="ID").grid(row=0, column=0, padx=5, pady=5)
id_entry = tk.Entry(frame1)
id_entry.grid(row=0, column=1)

tk.Label(frame1, bg="#f3eef8", text="Name").grid(row=1, column=0, padx=5, pady=5)
name_entry = tk.Entry(frame1)
name_entry.grid(row=1, column=1)

tk.Label(frame1, bg="#f3eef8", text="Duration (min)").grid(row=2, column=0, padx=5, pady=5)
duration_entry = tk.Entry(frame1)
duration_entry.grid(row=2, column=1)

tk.Label(frame1, bg="#f3eef8", text="Genre").grid(row=3, column=0, padx=5, pady=5)
genre_entry = tk.Entry(frame1)
genre_entry.grid(row=3, column=1)

tk.Label(frame1, bg="#f3eef8", text="Release year").grid(row=4, column=0, padx=5, pady=5)
year_entry = tk.Entry(frame1)
year_entry.grid(row=4, column=1)

tk.Label(frame1, bg="#f3eef8", text="Rating (0-10)").grid(row=5, column=0, padx=5, pady=5)
rating_entry = tk.Entry(frame1)
rating_entry.grid(row=5, column=1)

frame2 = tk.Frame(root, bg="#f3eef8")
frame2.pack(padx=5, pady=5)

tk.Button(frame2, text="Add", command=add, bg="#2e9e5b", fg="white", relief="flat", width=9).grid(row=0, column=0, padx=5)
tk.Button(frame2, text="Update", command=update, bg="#2f80b7", fg="white", relief="flat", width=9).grid(row=0, column=1, padx=5)
tk.Button(frame2, text="Delete", command=delete, bg="#d64541", fg="white", relief="flat", width=9).grid(row=0, column=2, padx=5)
tk.Button(frame2, text="Search", command=search, bg="#5b2a86", fg="white", relief="flat", width=9).grid(row=0, column=3, padx=5)
tk.Button(frame2, text="Clear", command=clear, bg="#d98b0b", fg="white", relief="flat", width=9).grid(row=0, column=4, padx=5)

frame3 = tk.Frame(root)
frame3.pack(fill="both", expand=True, padx=10, pady=10)

columns = ("ID", "Name", "Duration", "Genre", "Year", "Rating")
table = ttk.Treeview(frame3, columns=columns, show="headings")
for col in columns:
    table.heading(col, text=col)
    table.column(col, width=110, anchor="center")

scroll = ttk.Scrollbar(frame3, command=table.yview)
table.config(yscrollcommand=scroll.set)
scroll.pack(side="right", fill="y")
table.pack(fill="both", expand=True)

table.bind("<<TreeviewSelect>>", on_select)
show()
root.protocol("WM_DELETE_WINDOW", on_close)
root.mainloop()