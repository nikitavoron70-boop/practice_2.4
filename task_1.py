import tkinter as tk
from tkinter import messagebox
import requests
from PIL import Image, ImageTk
from io import BytesIO
import json
import os


class WeatherApp:
    def __init__(self, root):
        self.city_entry = None
        self.feels_label = None
        self.root = root
        self.root.title("Погодное приложение")
        self.root.geometry("600x700")
        self.root.resizable(False, False)

        self.api_key = "f917873a9c722a374060fd46eb64bb4a"
        self.base_url = "https://api.openweathermap.org/data/2.5/weather"

        self.config_file = "weather_config.json"

        self.bg_color = "#2c3e50"
        self.root.configure(bg=self.bg_color)

        self.setup_ui()
        self.load_last_city()

    def setup_ui(self):
        title = tk.Label(
            self.root,
            text="Погодное приложение",
            font=("Arial", 24, "bold"),
            bg=self.bg_color,
            fg="white"
        )
        title.pack(pady=20)

        input_frame = tk.Frame(self.root, bg=self.bg_color)
        input_frame.pack(pady=10)

        city_label = tk.Label(
            input_frame,
            text="Город:",
            font=("Arial", 14),
            bg=self.bg_color,
            fg="white"
        )
        city_label.pack(side=tk.LEFT, padx=5)

        self.city_entry = tk.Entry(
            input_frame,
            font=("Arial", 14),
            width=20
        )
        self.city_entry.pack(side=tk.LEFT, padx=5)
        self.city_entry.bind('<Return>', lambda event: self.get_weather())

        self.get_btn = tk.Button(
            self.root,
            text="Узнать погоду",
            font=("Arial", 14, "bold"),
            bg="#e74c3c",
            fg="white",
            activebackground="#c0392b",
            command=self.get_weather
        )
        self.get_btn.pack(pady=10)

        self.info_frame = tk.Frame(
            self.root,
            bg="#34495e",
            relief=tk.RAISED,
            bd=2
        )
        self.info_frame.pack(pady=20, padx=20, fill=tk.BOTH, expand=True)

        self.icon_label = tk.Label(self.info_frame, bg="#34495e")
        self.icon_label.pack(pady=10)

        self.city_temp_label = tk.Label(
            self.info_frame,
            font=("Arial", 18, "bold"),
            bg="#34495e",
            fg="white"
        )
        self.city_temp_label.pack(pady=5)

        self.desc_label = tk.Label(
            self.info_frame,
            font=("Arial", 14),
            bg="#34495e",
            fg="#ecf0f1"
        )
        self.desc_label.pack(pady=5)

        self.feels_label = tk.Label(
            self.info_frame,
            font=("Arial", 12),
            bg="#34495e",
            fg="#bdc3c7"
        )
        self.feels_label.pack(pady=2)

        self.humidity_label = tk.Label(
            self.info_frame,
            font=("Arial", 12),
            bg="#34495e",
            fg="#bdc3c7"
        )
        self.humidity_label.pack(pady=2)

        self.pressure_label = tk.Label(
            self.info_frame,
            font=("Arial", 12),
            bg="#34495e",
            fg="#bdc3c7"
        )
        self.pressure_label.pack(pady=2)

        self.wind_label = tk.Label(
            self.info_frame,
            font=("Arial", 12),
            bg="#34495e",
            fg="#bdc3c7"
        )
        self.wind_label.pack(pady=2)

        self.status_label = tk.Label(
            self.root,
            text="Введите название города",
            font=("Arial", 10),
            bg=self.bg_color,
            fg="#7f8c8d"
        )
        self.status_label.pack(side=tk.BOTTOM, pady=10)

    def load_last_city(self):
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    last_city = config.get('last_city', '')
                    if last_city:
                        self.city_entry.insert(0, last_city)
            except:
                pass

    def save_last_city(self, city):
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump({'last_city': city}, f)
        except:
            pass

    def get_weather(self):
        city = self.city_entry.get().strip()

        if not city:
            messagebox.showwarning("Предупреждение", "Пожалуйста, введите название города")
            return

        self.save_last_city(city)

        self.get_btn.config(state=tk.DISABLED, text="Загрузка...")
        self.status_label.config(text=f"Поиск погоды в {city}...")
        self.root.update()

        params = {
            'q': city,
            'rapid': self.api_key,
            'units': 'metric',
            'lang': 'ru'
        }

        try:
            response = requests.get(self.base_url, params=params, timeout=15)
            response.raise_for_status()

            data = response.json()

            city_name = data['name']
            country = data['sys']['country']
            temp = data['main']['temp']
            feels_like = data['main']['feels_like']
            description = data['weather'][0]['description'].capitalize()
            humidity = data['main']['humidity']
            pressure = data['main']['pressure']
            wind_speed = data['wind']['speed']
            icon_code = data['weather'][0]['icon']

            self.city_temp_label.config(text=f"{city_name}, {country} | {temp:.1f}°C")
            self.desc_label.config(text=description)
            self.feels_label.config(text=f"Ощущается как: {feels_like:.1f}°C")
            self.humidity_label.config(text=f"Влажность: {humidity}%")
            self.pressure_label.config(text=f"Давление: {pressure} мм рт. ст.")
            self.wind_label.config(text=f"Ветер: {wind_speed} м/с")

            self.load_weather_icon(icon_code)

            self.status_label.config(text=f"Погода в {city_name} обновлена")

        except requests.exceptions.ConnectionError:
            messagebox.showerror("Ошибка", "Нет подключения к интернету")
            self.status_label.config(text="Ошибка подключения")
        except requests.exceptions.Timeout:
            messagebox.showerror("Ошибка", "Превышено время ожидания ответа от сервера")
            self.status_label.config(text="Таймаут подключения")
        except requests.exceptions.HTTPError as e:
            if response.status_code == 401:
                messagebox.showerror("Ошибка", "Неверный API ключ")
                self.status_label.config(text="Ошибка API ключа")
            elif response.status_code == 404:
                messagebox.showerror("Ошибка", f"Город '{city}' не найден")
                self.status_label.config(text="Город не найден")
            else:
                messagebox.showerror("Ошибка", f"Ошибка HTTP: {e}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Произошла ошибка: {str(e)}")
            self.status_label.config(text="Произошла ошибка")
        finally:
            self.get_btn.config(state=tk.NORMAL, text="Узнать погоду")

    def load_weather_icon(self, icon_code):
        icon_url = f"http://openweathermap.org/img/wn/{icon_code}@2x.png"

        try:
            response = requests.get(icon_url, timeout=10)
            response.raise_for_status()

            img_data = response.content
            img = Image.open(BytesIO(img_data))
            img = img.resize((100, 100), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)

            self.icon_label.config(image=photo, text="")
            self.icon_label.image = photo

        except Exception as e:
            self.icon_label.config(text="[Нет иконки]", font=("Arial", 12))
            self.icon_label.image = None
            print(f"Не удалось загрузить иконку: {e}")


def main():
    root = tk.Tk()
    app = WeatherApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()