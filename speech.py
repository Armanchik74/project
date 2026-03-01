import tkinter as tk
from tkinter import filedialog
import speech_recognition as sr
from pydub import AudioSegment
from docx import Document
import os

def open_file_dialog():
    root = tk.Tk()
    root.withdraw()  # Скрыть главное окно
    file_path = filedialog.askopenfilename(filetypes=[("MP3 files", "*.mp3")])
    return file_path

def convert_mp3_to_text(mp3_path):
    recognizer = sr.Recognizer()

    # Конвертируем MP3 в WAV для обработки
    audio = AudioSegment.from_mp3(mp3_path)
    wav_path = "temp.wav"
    audio.export(wav_path, format="wav")

    # Разбиваем аудио на сегменты по 30 секунд с перекрытием 10 секунд
    audio = AudioSegment.from_wav(wav_path)
    segment_length = 30 * 1000  # 30 секунд в миллисекундах
    overlap = 10 * 1000  # Перекрытие 10 секунд в миллисекундах
    segments = []
    for i in range(0, len(audio), segment_length - overlap):
        segments.append(audio[i:i + segment_length])

    full_text = ""

    for i, segment in enumerate(segments):
        segment_path = f"temp_segment_{i}.wav"
        segment.export(segment_path, format="wav")

        with sr.AudioFile(segment_path) as source:
            audio_data = recognizer.record(source)

        # Преобразуем речь в текст
        try:
            text = recognizer.recognize_google(audio_data, language="ru-RU")
            # Добавляем текст с новой строки, тире и большой буквы
            phrases = text.split('. ')
            for phrase in phrases:
                full_text += f"- {phrase.strip().capitalize()}.\n"
        except sr.UnknownValueError:
            full_text += "- [Не удалось распознать речь]\n"
        except sr.RequestError as e:
            full_text += f"- [Ошибка сервиса распознавания речи: {e}]\n"

        os.remove(segment_path)

    os.remove(wav_path)
    return full_text

def save_text_to_word(text, output_path):
    doc = Document()
    for line in text.strip().split('\n'):
        if line.strip():  # Добавляем только непустые строки
            doc.add_paragraph(line)
    doc.save(output_path)

def main():
    mp3_path = open_file_dialog()
    if not mp3_path:
        print("Файл не выбран.")
        return

    text = convert_mp3_to_text(mp3_path)
    print(f"Распознанный текст:\n{text}")

    output_path = os.path.join(os.path.dirname(__file__), "output.docx")
    save_text_to_word(text, output_path)
    print(f"Текст сохранен в {output_path}")

if __name__ == "__main__":
    main()
