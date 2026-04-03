import tkinter as tk
from tkinter import messagebox
import requests
from PIL import Image, ImageTk
from io import BytesIO
import time
import socket
import requests.adapters

socket.setdefaulttimeout(30)

session = requests.Session()
adapter = requests.adapters.HTTPAdapter(
    pool_connections=10,
    pool_maxsize=10,
    max_retries=3
)
session.mount('http://', adapter)
session.mount('https://', adapter)


class DogImageApp:
    def __init__(self, root):
        self.current_image = None
        self.root = root
        self.root.title("Генератор собак")
        self.root.geometry("650x750")
        self.root.resizable(False, False)

        self.dog_api_url = "https://dog.ceo/api/breeds/image/random"

        self.bg_color = "#2c3e50"
        self.root.configure(bg=self.bg_color)

        self.setup_ui()

    def setup_ui(self):
        title = tk.Label(
            self.root,
            text="Генератор собак",
            font=("Arial", 20, "bold"),
            bg=self.bg_color,
            fg="white"
        )
        title.pack(pady=20)

        self.dog_btn = tk.Button(
            self.root,
            text="Получить собаку",
            font=("Arial", 14, "bold"),
            bg="#3498db",
            fg="white",
            activebackground="#2980b9",
            command=self.get_dog_image
        )
        self.dog_btn.pack(pady=10)

        self.image_frame = tk.Frame(
            self.root,
            bg="#34495e",
            relief=tk.RAISED,
            bd=3
        )
        self.image_frame.pack(pady=20, padx=20, fill=tk.BOTH, expand=True)

        self.image_label = tk.Label(self.image_frame, bg="#34495e")
        self.image_label.pack(expand=True)

        self.placeholder_label = tk.Label(
            self.image_frame,
            text="Нажмите кнопку,\nчтобы получить изображение собаки",
            font=("Arial", 16),
            bg="#34495e",
            fg="#7f8c8d"
        )
        self.placeholder_label.pack(expand=True)

        self.status_label = tk.Label(
            self.root,
            text="Готов к работе",
            font=("Arial", 10),
            bg=self.bg_color,
            fg="#7f8c8d"
        )
        self.status_label.pack(side=tk.BOTTOM, pady=10)

        self.current_image = None

    def get_dog_image(self):
        self.disable_button()
        self.status_label.config(text="Загрузка собаки...")
        self.root.update()

        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }

            response = session.get(self.dog_api_url, headers=headers, timeout=30)
            response.raise_for_status()

            data = response.json()
            if data and data.get('status') == 'success':
                image_url = data['message']
                self.load_and_display_image(image_url)
            else:
                messagebox.showerror("Ошибка", "Не удалось получить изображение собаки")
                self.status_label.config(text="Ошибка загрузки")

        except requests.exceptions.ConnectionError:
            messagebox.showerror("Ошибка", "Нет подключения к интернету")
            self.status_label.config(text="Ошибка подключения")
        except requests.exceptions.Timeout:
            messagebox.showerror("Ошибка", "Превышено время ожидания")
            self.status_label.config(text="Таймаут")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Произошла ошибка: {str(e)}")
            self.status_label.config(text="Ошибка")
        finally:
            self.enable_button()

    def load_and_display_image(self, image_url):

        max_retries = 2
        for attempt in range(max_retries + 1):
            try:
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }

                response = session.get(image_url, headers=headers, timeout=30)
                response.raise_for_status()

                content_type = response.headers.get('content-type', '')
                if 'image' not in content_type:
                    raise Exception(f"URL вернул не изображение, а {content_type}")

                img_data = response.content
                img = Image.open(BytesIO(img_data))

                max_width = 550
                max_height = 450
                img.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)

                photo = ImageTk.PhotoImage(img)

                self.placeholder_label.pack_forget()
                self.image_label.config(image=photo)
                self.image_label.image = photo

                self.status_label.config(text="Собака успешно загружена")
                return

            except requests.exceptions.Timeout:
                if attempt < max_retries:
                    self.status_label.config(text=f"Повторная попытка {attempt + 1}...")
                    self.root.update()
                    time.sleep(2)
                else:
                    raise Exception(f"Таймаут после {max_retries + 1} попыток")

            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить изображение: {str(e)}")
                self.status_label.config(text="Ошибка загрузки изображения")
                return

    def disable_button(self):
        self.dog_btn.config(state=tk.DISABLED)

    def enable_button(self):
        self.dog_btn.config(state=tk.NORMAL)


def main():
    root = tk.Tk()
    app = DogImageApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()