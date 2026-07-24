# speakertest_python.py — тест динамиков (частотный диапазон) на Python

import pyaudio
import numpy as np
import threading
import time
import tkinter as tk
from tkinter import ttk, Scale, Label, Button, Frame
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class SpeakerTest:
    def __init__(self, root):
        self.root = root
        self.root.title("🔊 SpeakerTest Pro — Python")
        self.root.geometry("700x600")
        self.root.resizable(True, True)

        self.p = pyaudio.PyAudio()
        self.stream = None
        self.running = False
        self.frequency = 440.0
        self.volume = 0.5
        self.sample_rate = 44100
        self.chunk_size = 1024
        self.wave_type = 'sine'  # sine, square, sawtooth, triangle

        self.create_widgets()
        self.update_display()

    def create_widgets(self):
        # Управление частотой
        freq_frame = Frame(self.root)
        freq_frame.pack(pady=10)
        Label(freq_frame, text="Частота (Гц):").pack(side=tk.LEFT)
        self.freq_slider = Scale(freq_frame, from_=20, to=20000, orient=tk.HORIZONTAL,
                                 length=400, command=self.on_freq_change)
        self.freq_slider.set(self.frequency)
        self.freq_slider.pack(side=tk.LEFT, padx=10)
        self.freq_label = Label(freq_frame, text="440 Hz", width=10)
        self.freq_label.pack(side=tk.LEFT)

        # Громкость
        vol_frame = Frame(self.root)
        vol_frame.pack(pady=5)
        Label(vol_frame, text="Громкость:").pack(side=tk.LEFT)
        self.vol_slider = Scale(vol_frame, from_=0, to=100, orient=tk.HORIZONTAL,
                                length=300, command=self.on_vol_change)
        self.vol_slider.set(50)
        self.vol_slider.pack(side=tk.LEFT, padx=10)
        self.vol_label = Label(vol_frame, text="50%", width=5)
        self.vol_label.pack(side=tk.LEFT)

        # Тип волны
        wave_frame = Frame(self.root)
        wave_frame.pack(pady=5)
        Label(wave_frame, text="Тип сигнала:").pack(side=tk.LEFT)
        self.wave_var = tk.StringVar(value="sine")
        wave_combo = ttk.Combobox(wave_frame, textvariable=self.wave_var,
                                  values=["sine", "square", "sawtooth", "triangle"],
                                  width=10, state="readonly")
        wave_combo.pack(side=tk.LEFT, padx=10)
        wave_combo.bind("<<ComboboxSelected>>", self.on_wave_change)

        # Кнопки
        btn_frame = Frame(self.root)
        btn_frame.pack(pady=10)
        self.play_btn = Button(btn_frame, text="▶ Воспроизвести", command=self.play,
                               bg="green", fg="white", width=15)
        self.play_btn.pack(side=tk.LEFT, padx=5)
        self.stop_btn = Button(btn_frame, text="⏹ Остановить", command=self.stop,
                               bg="red", fg="white", width=15, state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=5)
        Button(btn_frame, text="🔄 Сканировать", command=self.scan,
               bg="orange", width=15).pack(side=tk.LEFT, padx=5)

        # График осциллограммы
        self.fig, self.ax = plt.subplots(figsize=(6, 2), dpi=100)
        self.ax.set_ylim(-1, 1)
        self.ax.set_xlim(0, 200)
        self.ax.set_xlabel("Время (семплы)")
        self.ax.set_ylabel("Амплитуда")
        self.ax.grid(True)
        self.line, = self.ax.plot([], [], 'b-', linewidth=1)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.root)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Статус
        self.status = Label(self.root, text="Готов", anchor=tk.W)
        self.status.pack(fill=tk.X, padx=10)

        # Генерация начального буфера
        self.update_buffer()

    def generate_wave(self, freq, samples):
        t = np.linspace(0, samples/self.sample_rate, samples, endpoint=False)
        if self.wave_type == 'sine':
            wave = np.sin(2 * np.pi * freq * t)
        elif self.wave_type == 'square':
            wave = np.sign(np.sin(2 * np.pi * freq * t))
        elif self.wave_type == 'sawtooth':
            wave = 2 * (t * freq - np.floor(t * freq + 0.5))
        elif self.wave_type == 'triangle':
            wave = 2 * np.abs(2 * (t * freq - np.floor(t * freq + 0.5))) - 1
        else:
            wave = np.sin(2 * np.pi * freq * t)
        return wave

    def update_buffer(self):
        samples = self.chunk_size
        wave = self.generate_wave(self.frequency, samples)
        self.audio_data = (wave * self.volume * 32767).astype(np.int16)
        # Обновление графика
        self.line.set_data(range(len(wave[:200])), wave[:200])
        self.ax.relim()
        self.ax.autoscale_view()
        self.canvas.draw_idle()

    def on_freq_change(self, val):
        self.frequency = float(val)
        self.freq_label.config(text=f"{int(self.frequency)} Hz")
        if self.running:
            self.update_buffer()

    def on_vol_change(self, val):
        self.volume = float(val) / 100.0
        self.vol_label.config(text=f"{int(val)}%")
        if self.running:
            self.update_buffer()

    def on_wave_change(self, event):
        self.wave_type = self.wave_var.get()
        if self.running:
            self.update_buffer()

    def audio_callback(self, in_data, frame_count, time_info, status):
        if self.running:
            # Генерируем аудио в реальном времени (для демонстрации используем предварительно сгенерированный буфер)
            # Для плавности лучше генерировать на лету, но для простоты используем готовый
            return (self.audio_data.tobytes(), pyaudio.paContinue)
        else:
            return (b'\x00' * frame_count * 2, pyaudio.paContinue)

    def play(self):
        if self.running:
            return
        self.running = True
        self.play_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.status.config(text="Воспроизведение...")
        self.stream = self.p.open(format=pyaudio.paInt16,
                                  channels=1,
                                  rate=self.sample_rate,
                                  output=True,
                                  frames_per_buffer=self.chunk_size,
                                  stream_callback=self.audio_callback)
        self.stream.start_stream()

    def stop(self):
        if not self.running:
            return
        self.running = False
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
            self.stream = None
        self.play_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.status.config(text="Остановлено")

    def scan(self):
        # Автоматическое сканирование частот
        if self.running:
            self.stop()
        self.status.config(text="Сканирование... (от 20 Гц до 20 кГц)")
        def do_scan():
            for freq in range(20, 20001, 50):
                if not self.running:
                    break
                self.frequency = freq
                self.root.after(0, lambda: self.freq_slider.set(freq))
                self.root.after(0, lambda: self.freq_label.config(text=f"{freq} Hz"))
                self.update_buffer()
                if not self.running:
                    self.play()
                    time.sleep(0.3)
                    self.stop()
            self.status.config(text="Сканирование завершено")
        threading.Thread(target=do_scan, daemon=True).start()

    def update_display(self):
        self.update_buffer()
        self.root.after(100, self.update_display)

if __name__ == "__main__":
    root = tk.Tk()
    app = SpeakerTest(root)
    root.mainloop()
