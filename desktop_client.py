# desktop_client.py
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import requests
import os


class ProductApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Менеджер товаров — Мой магазин")
        self.root.geometry("1000x700")
        self.root.resizable(True, True)

        self.session = requests.Session()
        self.base_url = "http://127.0.0.1:8000/api/products/"
        self.login_url = "http://127.0.0.1:8000/admin/login/"

        self.create_widgets()
        self.login()

    def create_widgets(self):
        # Верхняя панель
        top_frame = tk.Frame(self.root)
        top_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(top_frame, text="Товары", font=("Arial", 14, "bold")).pack(side=tk.LEFT)

        self.refresh_btn = tk.Button(top_frame, text="🔄 Обновить", command=self.load_products)
        self.refresh_btn.pack(side=tk.RIGHT)

        # Таблица
        columns = ('id', 'name', 'price', 'stock')
        self.tree = ttk.Treeview(self.root, columns=columns, show='headings', height=20)
        self.tree.heading('id', text='ID')
        self.tree.heading('name', text='Название')
        self.tree.heading('price', text='Цена (₽)')
        self.tree.heading('stock', text='Остаток')

        self.tree.column('id', width=50, anchor='center')
        self.tree.column('price', width=100, anchor='e')
        self.tree.column('stock', width=80, anchor='center')

        # Прокрутка
        scroll_y = ttk.Scrollbar(self.root, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scroll_y.set)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Кнопки управления
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="✏️ Редактировать", width=15, command=self.edit_product).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="🖼️ Загрузить фото", width=18, command=self.upload_image).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="➕ Новый товар", width=15, command=self.create_product).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="🗑️ Удалить", width=12, command=self.delete_product).pack(side=tk.LEFT, padx=5)

    def login(self):
        login_win = tk.Toplevel(self.root)
        login_win.title("Вход в систему")
        login_win.geometry("300x180")
        login_win.resizable(False, False)
        login_win.transient(self.root)
        login_win.grab_set()

        tk.Label(login_win, text="Авторизация", font=("Arial", 14, "bold")).pack(pady=10)

        tk.Label(login_win, text="Логин:").pack()
        username_entry = tk.Entry(login_win, width=30)
        username_entry.pack(pady=2)

        tk.Label(login_win, text="Пароль:").pack()
        password_entry = tk.Entry(login_win, width=30, show="*")
        password_entry.pack(pady=2)

        def on_login():
            username = username_entry.get().strip()
            password = password_entry.get()

            if not username or not password:
                messagebox.showwarning("Ошибка", "Заполните все поля")
                return

            data = {
                'username': username,
                'password': password,
                'this_is_the_login_form': 1,
                'next': '/admin/'
            }

            try:
                response = self.session.post(self.login_url, data=data)
                if response.status_code == 200 and "Log in" not in response.text:
                    messagebox.showinfo("Успех", "Вход выполнен!")
                    login_win.destroy()
                    self.load_products()
                else:
                    messagebox.showerror("Ошибка", "Неверный логин или пароль")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось подключиться к серверу:\n{e}")

        tk.Button(login_win, text="Войти", command=on_login).pack(pady=15)

    def load_products(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        try:
            response = self.session.get(self.base_url)
            if response.status_code == 200:
                products = response.json()
                for p in products:
                    self.tree.insert('', tk.END, values=(
                        p['id'],
                        p['name'],
                        f"{float(p['price']):,.0f}".replace(',', ' '),
                        p['stock']
                    ))
            else:
                messagebox.showerror("Ошибка", f"HTTP {response.status_code}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Нет соединения с сервером:\n{e}")

    def edit_product(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите товар")
            return

        item = self.tree.item(selected[0])
        product_id = item['values'][0]

        # Получаем полные данные
        try:
            response = self.session.get(f"{self.base_url}{product_id}/")
            if response.status_code != 200:
                messagebox.showerror("Ошибка", "Не удалось загрузить данные товара")
                return
            data = response.json()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
            return

        # Окно редактирования
        win = tk.Toplevel(self.root)
        win.title("Редактировать товар")
        win.geometry("500x400")
        win.transient(self.root)
        win.grab_set()

        tk.Label(win, text=f"ID: {product_id}", font=("Arial", 10, "bold")).pack(pady=5)

        tk.Label(win, text="Название:").pack(anchor='w', padx=20)
        name_var = tk.StringVar(value=data['name'])
        tk.Entry(win, textvariable=name_var, width=50).pack(pady=5)

        tk.Label(win, text="Цена:").pack(anchor='w', padx=20)
        price_var = tk.StringVar(value=str(data['price']))
        tk.Entry(win, textvariable=price_var, width=20).pack(pady=5)

        tk.Label(win, text="Остаток:").pack(anchor='w', padx=20)
        stock_var = tk.StringVar(value=str(data['stock']))
        tk.Entry(win, textvariable=stock_var, width=20).pack(pady=5)

        tk.Label(win, text="Описание:").pack(anchor='w', padx=20)
        desc_text = tk.Text(win, height=5, width=50)
        desc_text.insert("1.0", data['description'])
        desc_text.pack(pady=5)

        def save():
            try:
                price_val = float(price_var.get())
                stock_val = int(stock_var.get())
            except ValueError:
                messagebox.showerror("Ошибка", "Цена и остаток должны быть числами")
                return

            payload = {
                "name": name_var.get(),
                "price": price_val,
                "stock": stock_val,
                "description": desc_text.get("1.0", "end-1c"),
                "category_id": data['category']['id']
            }

            try:
                response = self.session.put(f"{self.base_url}{product_id}/", json=payload)
                if response.status_code == 200:
                    messagebox.showinfo("Успех", "Товар обновлён!")
                    win.destroy()
                    self.load_products()
                else:
                    err = response.json()
                    messagebox.showerror("Ошибка", f"Не удалось сохранить:\n{err}")
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))

        tk.Button(win, text="Сохранить", command=save).pack(pady=20)

    def upload_image(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите товар")
            return

        item = self.tree.item(selected[0])
        product_id = item['values'][0]

        file_path = filedialog.askopenfilename(
            title="Выберите фото",
            filetypes=[("Изображения", "*.jpg *.jpeg *.png *.gif")]
        )
        if not file_path:
            return

        try:
            with open(file_path, 'rb') as img:
                files = {'image': img}
                response = self.session.put(f"{self.base_url}{product_id}/", files=files)
                if response.status_code == 200:
                    messagebox.showinfo("Успех", "Фото загружено!")
                    self.load_products()
                else:
                    messagebox.showerror("Ошибка", f"Не удалось загрузить фото:\n{response.text}")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def create_product(self):
        win = tk.Toplevel(self.root)
        win.title("Новый товар")
        win.geometry("500x400")
        win.transient(self.root)
        win.grab_set()

        tk.Label(win, text="Новый товар", font=("Arial", 14, "bold")).pack(pady=10)

        tk.Label(win, text="Название:").pack(anchor='w', padx=20)
        name_var = tk.StringVar()
        tk.Entry(win, textvariable=name_var, width=50).pack(pady=5)

        tk.Label(win, text="Цена:").pack(anchor='w', padx=20)
        price_var = tk.StringVar()
        tk.Entry(win, textvariable=price_var, width=20).pack(pady=5)

        tk.Label(win, text="Остаток:").pack(anchor='w', padx=20)
        stock_var = tk.StringVar()
        tk.Entry(win, textvariable=stock_var, width=20).pack(pady=5)

        tk.Label(win, text="Описание:").pack(anchor='w', padx=20)
        desc_text = tk.Text(win, height=5, width=50)
        desc_text.pack(pady=5)

        tk.Label(win, text="Категория ID:").pack(anchor='w', padx=20)
        cat_id_var = tk.StringVar(value="1")  # Предполагаем, что категория 1 — основная
        tk.Entry(win, textvariable=cat_id_var, width=20).pack(pady=5)

        def save():
            try:
                price_val = float(price_var.get())
                stock_val = int(stock_var.get())
                cat_id = int(cat_id_var.get())
            except ValueError:
                messagebox.showerror("Ошибка", "Цена, остаток и ID категории должны быть числами")
                return

            payload = {
                "name": name_var.get(),
                "price": price_val,
                "stock": stock_val,
                "description": desc_text.get("1.0", "end-1c"),
                "category_id": cat_id
            }

            try:
                response = self.session.post(self.base_url, json=payload)
                if response.status_code == 201:
                    messagebox.showinfo("Успех", "Товар создан!")
                    win.destroy()
                    self.load_products()
                else:
                    err = response.json()
                    messagebox.showerror("Ошибка", f"Не удалось создать:\n{err}")
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))

        tk.Button(win, text="Создать", command=save).pack(pady=20)

    def delete_product(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите товар")
            return

        item = self.tree.item(selected[0])
        product_id = item['values'][0]
        name = item['values'][1]

        if not messagebox.askyesno("Подтверждение", f"Удалить товар:\n{name}?"):
            return

        try:
            response = self.session.delete(f"{self.base_url}{product_id}/")
            if response.status_code == 204:
                messagebox.showinfo("Успех", "Товар удалён!")
                self.load_products()
            else:
                messagebox.showerror("Ошибка", f"Не удалось удалить: {response.status_code}")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))


# === Запуск ===
if __name__ == "__main__":
    root = tk.Tk()
    app = ProductApp(root)
    root.mainloop()