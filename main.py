import json
import os
import random
import tkinter as tk
from tkinter import ttk, messagebox

DATA_FILE = "data.json"


class TaxiDispatcherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Taxi Dispatcher — рабочее место диспетчера такси")
        self.root.geometry("1050x620")
        self.root.resizable(False, False)

        self.orders = []

        self.client_name_var = tk.StringVar()
        self.phone_var = tk.StringVar()
        self.pickup_address_var = tk.StringVar()
        self.destination_address_var = tk.StringVar()
        self.price_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Новый")
        self.filter_status_var = tk.StringVar(value="Все")

        self.create_widgets()
        self.load_orders()

    def create_widgets(self):
        title = tk.Label(
            self.root,
            text="Taxi Dispatcher — учёт заказов такси",
            font=("Arial", 18, "bold")
        )
        title.pack(pady=10)

        input_frame = tk.LabelFrame(self.root, text="Данные заказа", padx=10, pady=10)
        input_frame.pack(fill="x", padx=10)

        tk.Label(input_frame, text="Имя клиента:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        tk.Entry(input_frame, textvariable=self.client_name_var, width=25).grid(row=0, column=1, padx=5, pady=5)

        tk.Label(input_frame, text="Телефон:").grid(row=0, column=2, sticky="w", padx=5, pady=5)
        tk.Entry(input_frame, textvariable=self.phone_var, width=25).grid(row=0, column=3, padx=5, pady=5)

        tk.Label(input_frame, text="Адрес подачи:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        tk.Entry(input_frame, textvariable=self.pickup_address_var, width=25).grid(row=1, column=1, padx=5, pady=5)

        tk.Label(input_frame, text="Адрес назначения:").grid(row=1, column=2, sticky="w", padx=5, pady=5)
        tk.Entry(input_frame, textvariable=self.destination_address_var, width=25).grid(row=1, column=3, padx=5, pady=5)

        tk.Label(input_frame, text="Стоимость:").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        tk.Entry(input_frame, textvariable=self.price_var, width=25).grid(row=2, column=1, padx=5, pady=5)

        tk.Label(input_frame, text="Статус:").grid(row=2, column=2, sticky="w", padx=5, pady=5)
        status_box = ttk.Combobox(
            input_frame,
            textvariable=self.status_var,
            values=["Новый", "В работе", "Завершён", "Отменён"],
            state="readonly",
            width=22
        )
        status_box.grid(row=2, column=3, padx=5, pady=5)

        button_frame = tk.Frame(self.root)
        button_frame.pack(fill="x", padx=10, pady=10)

        tk.Button(button_frame, text="Добавить заказ", command=self.add_order, width=18).pack(side="left", padx=5)
        tk.Button(button_frame, text="Сохранить в JSON", command=self.save_orders, width=18).pack(side="left", padx=5)
        tk.Button(button_frame, text="Загрузить из JSON", command=self.load_orders, width=18).pack(side="left", padx=5)
        tk.Button(button_frame, text="Удалить выбранный", command=self.delete_selected_order, width=18).pack(side="left", padx=5)
        tk.Button(button_frame, text="Очистить поля", command=self.clear_fields, width=18).pack(side="left", padx=5)

        filter_frame = tk.LabelFrame(self.root, text="Фильтрация заказов", padx=10, pady=10)
        filter_frame.pack(fill="x", padx=10)

        tk.Label(filter_frame, text="Фильтр по статусу:").pack(side="left", padx=5)
        filter_box = ttk.Combobox(
            filter_frame,
            textvariable=self.filter_status_var,
            values=["Все", "Новый", "В работе", "Завершён", "Отменён"],
            state="readonly",
            width=20
        )
        filter_box.pack(side="left", padx=5)

        tk.Button(filter_frame, text="Применить фильтр", command=self.apply_filter, width=18).pack(side="left", padx=5)
        tk.Button(filter_frame, text="Показать все", command=self.show_all_orders, width=18).pack(side="left", padx=5)
        tk.Button(filter_frame, text="Случайный заказ", command=self.generate_random_order, width=18).pack(side="left", padx=5)

        table_frame = tk.Frame(self.root)
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        columns = ("id", "client", "phone", "pickup", "destination", "price", "status")
        self.table = ttk.Treeview(table_frame, columns=columns, show="headings", height=14)

        self.table.heading("id", text="№")
        self.table.heading("client", text="Клиент")
        self.table.heading("phone", text="Телефон")
        self.table.heading("pickup", text="Адрес подачи")
        self.table.heading("destination", text="Адрес назначения")
        self.table.heading("price", text="Стоимость")
        self.table.heading("status", text="Статус")

        self.table.column("id", width=50, anchor="center")
        self.table.column("client", width=140)
        self.table.column("phone", width=120)
        self.table.column("pickup", width=200)
        self.table.column("destination", width=200)
        self.table.column("price", width=90, anchor="center")
        self.table.column("status", width=100, anchor="center")

        self.table.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

    def validate_input(self):
        client = self.client_name_var.get().strip()
        phone = self.phone_var.get().strip()
        pickup = self.pickup_address_var.get().strip()
        destination = self.destination_address_var.get().strip()
        price = self.price_var.get().strip()

        if not client or not phone or not pickup or not destination or not price:
            messagebox.showerror("Ошибка ввода", "Все поля должны быть заполнены.")
            return False

        if len(phone) < 7:
            messagebox.showerror("Ошибка ввода", "Телефон должен содержать не менее 7 символов.")
            return False

        try:
            price_value = float(price)
            if price_value <= 0:
                messagebox.showerror("Ошибка ввода", "Стоимость должна быть больше 0.")
                return False
        except ValueError:
            messagebox.showerror("Ошибка ввода", "Стоимость должна быть числом.")
            return False

        return True

    def add_order(self):
        if not self.validate_input():
            return

        order = {
            "id": self.get_next_id(),
            "client": self.client_name_var.get().strip(),
            "phone": self.phone_var.get().strip(),
            "pickup": self.pickup_address_var.get().strip(),
            "destination": self.destination_address_var.get().strip(),
            "price": round(float(self.price_var.get().strip()), 2),
            "status": self.status_var.get()
        }

        self.orders.append(order)
        self.refresh_table(self.orders)
        self.save_orders(show_message=False)
        self.clear_fields()
        messagebox.showinfo("Успех", "Заказ успешно добавлен.")

    def get_next_id(self):
        if not self.orders:
            return 1
        return max(order["id"] for order in self.orders) + 1

    def refresh_table(self, orders):
        for item in self.table.get_children():
            self.table.delete(item)

        for order in orders:
            self.table.insert(
                "",
                "end",
                values=(
                    order["id"],
                    order["client"],
                    order["phone"],
                    order["pickup"],
                    order["destination"],
                    order["price"],
                    order["status"]
                )
            )

    def save_orders(self, show_message=True):
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as file:
                json.dump(self.orders, file, ensure_ascii=False, indent=4)
            if show_message:
                messagebox.showinfo("Сохранение", "Данные успешно сохранены в JSON.")
        except OSError:
            messagebox.showerror("Ошибка", "Не удалось сохранить данные.")

    def load_orders(self):
        if not os.path.exists(DATA_FILE):
            self.orders = []
            self.refresh_table(self.orders)
            return

        try:
            with open(DATA_FILE, "r", encoding="utf-8") as file:
                self.orders = json.load(file)
            self.refresh_table(self.orders)
        except (OSError, json.JSONDecodeError):
            messagebox.showerror("Ошибка", "Не удалось загрузить данные из JSON.")
            self.orders = []
            self.refresh_table(self.orders)

    def delete_selected_order(self):
        selected_item = self.table.selection()
        if not selected_item:
            messagebox.showwarning("Внимание", "Выберите заказ для удаления.")
            return

        item_values = self.table.item(selected_item[0], "values")
        order_id = int(item_values[0])

        self.orders = [order for order in self.orders if order["id"] != order_id]
        self.refresh_table(self.orders)
        self.save_orders(show_message=False)
        messagebox.showinfo("Удаление", "Заказ удалён.")

    def apply_filter(self):
        status = self.filter_status_var.get()
        if status == "Все":
            self.refresh_table(self.orders)
            return

        filtered_orders = [order for order in self.orders if order["status"] == status]
        self.refresh_table(filtered_orders)

    def show_all_orders(self):
        self.filter_status_var.set("Все")
        self.refresh_table(self.orders)

    def clear_fields(self):
        self.client_name_var.set("")
        self.phone_var.set("")
        self.pickup_address_var.set("")
        self.destination_address_var.set("")
        self.price_var.set("")
        self.status_var.set("Новый")

    def generate_random_order(self):
        clients = ["Иван", "Мария", "Алексей", "Ольга", "Дмитрий"]
        phones = ["+79990001122", "+79991234567", "+79005553322", "+79161234567"]
        pickups = ["ул. Ленина, 10", "пр. Мира, 25", "ул. Гагарина, 7", "Вокзал"]
        destinations = ["Аэропорт", "ТРЦ Сити", "ул. Пушкина, 14", "Площадь Победы"]
        statuses = ["Новый", "В работе", "Завершён", "Отменён"]

        self.client_name_var.set(random.choice(clients))
        self.phone_var.set(random.choice(phones))
        self.pickup_address_var.set(random.choice(pickups))
        self.destination_address_var.set(random.choice(destinations))
        self.price_var.set(str(random.randint(150, 1500)))
        self.status_var.set(random.choice(statuses))


if __name__ == "__main__":
    root = tk.Tk()
    app = TaxiDispatcherApp(root)
    root.mainloop()
