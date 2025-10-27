import pyttsx3
import speech_recognition as sr
import requests
import webbrowser
from datetime import datetime
import time
from word2number import w2n
import threading
import tkinter as tk
from tkinter import scrolledtext

recognizer = sr.Recognizer()
engine = pyttsx3.init()

# ---------- GUI + Message Display ----------
def add_message(sender, text):
    """Display messages in the chat window with timestamps."""
    time_now = datetime.now().strftime("[%H:%M] ")
    chat_box.config(state=tk.NORMAL)
    chat_box.insert(tk.END, f"{time_now}{sender}: {text}\n\n")
    chat_box.config(state=tk.DISABLED)
    chat_box.yview(tk.END)  # Auto-scroll

def speak(text):
    """Speak the given text and display it."""
    add_message("Peach", text)
    engine.say(text)
    engine.runAndWait()

# ---------- Listening Function ----------
def listen():
    """Listen for user's voice command with better timing."""
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=2)
        add_message("Peach", "🎙️ I'm listening... (take your time)")
        try:
            audio = recognizer.listen(source, timeout=15, phrase_time_limit=20)
            command = recognizer.recognize_google(audio)
            add_message("You 🎤", command)
            return command.lower()
        except sr.WaitTimeoutError:
            speak("Sorry, I didn’t hear anything. Please try again when you're ready.")
            return ""
        except sr.UnknownValueError:
            speak("Sorry, I couldn’t understand that. Please speak more clearly.")
            return ""
        except sr.RequestError:
            speak("I ran into a small issue with my speech service.")
            return ""

# ---------- Functional Commands ----------
def get_weather():
    """Fetch the weather information for a given city."""
    while True:
        speak("Which city's weather would you like to know?")
        city = listen()
        if city:
            api_key = "51c1945f987ecf18ad879e8906d669f5"
            url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"

            try:
                response = requests.get(url)
                response.raise_for_status()
                data = response.json()

                if data["cod"] == "404":
                    speak(f"Sorry, I couldn't find the weather for {city}. Please try again.")
                    continue

                desc = data['weather'][0]['description']
                temp = data['main']['temp']
                speak(f"The current temperature in {city} is {temp}°C with {desc}.")
                break
            except requests.RequestException:
                speak("Sorry, I couldn't fetch the weather information. Please try again later.")
                break
        else:
            speak("I didn't understand the city name. Please repeat it.")

def search_web(query):
    """Open a web browser to search the given query."""
    speak(f"Searching for {query} on the web.")
    webbrowser.open(f"https://www.google.com/search?q={query}")

def set_reminder(reminder, delay):
    """Set a reminder after the specified delay in seconds."""
    speak(f"Setting a reminder for {reminder} in {delay} seconds.")
    time.sleep(delay)
    speak(f"Reminder: {reminder}")

def respond_to_command(command):
    """Respond to various user commands."""
    if any(greet in command for greet in ['hello', 'hi', 'hey', 'greetings']):
        speak("Hello! How can I assist you today?")
        return True

    if any(q in command for q in ['time', 'current time', 'what time is it']):
        now = datetime.now().strftime("%H:%M")
        speak(f"The current time is {now}.")
        return True

    if any(q in command for q in ['date', 'current date', 'what date is it']):
        today = datetime.now().strftime("%B %d, %Y")
        speak(f"Today's date is {today}.")
        return True

    if any(q in command for q in ['day', 'what day is it', 'day of the week']):
        day = datetime.now().strftime("%A")
        speak(f"Today is {day}.")
        return True

    if any(q in command for q in ['weather', 'current weather', 'what is the weather', 'forecast']):
        get_weather()
        return True

    if any(q in command for q in ['search', 'find', 'look up', 'google']):
        query = command.replace("search", "").replace("find", "").replace("look up", "").replace("google", "").strip()
        search_web(query)
        return True

    if any(q in command for q in ['remind me', 'set a reminder', 'remind me to']):
        reminder = command.replace("remind me to", "").replace("set a reminder", "").strip()
        speak("In how many seconds should I remind you?")
        try:
            delay_input = listen()
            delay = w2n.word_to_num(delay_input)
            set_reminder(reminder, delay)
        except ValueError:
            speak("Sorry, I need a valid number to set the reminder.")
        return True

    return False

# ---------- Main Voice Thread ----------
def run_peach():
    speak("Hello! I'm Peach, your voice assistant. How may I help you today?")
    while True:
        command = listen()
        if 'stop' in command:
            speak("Goodbye! Have a lovely day")
            break
        if command and not respond_to_command(command):
            speak("Sorry, I didn't understand that. Please try again.")

def start_peach():
    threading.Thread(target=run_peach, daemon=True).start()

def stop_peach():
    speak("Goodbye!")
    root.destroy()

# ---------- GUI Setup ----------
root = tk.Tk()
root.title("Peach Voice Assistant")
root.geometry("600x400")
root.config(bg="#FFDAB9")

title_label = tk.Label(root, text="Peach Voice Assistant", font=("Segoe UI", 18, "bold"),
                       bg="#FFDAB9", fg="#5A3E36")
title_label.pack(pady=10)

chat_box = scrolledtext.ScrolledText(root, wrap=tk.WORD, state=tk.DISABLED, bg="#FFF1E6",
                                     fg="#5A3E36", font=("Segoe UI", 11), relief="flat", height=12)
chat_box.pack(padx=15, pady=10, fill=tk.BOTH, expand=True)

button_frame = tk.Frame(root, bg="#FFDAB9")
button_frame.pack(pady=10)

start_button = tk.Button(button_frame, text="Start Listening", font=("Segoe UI", 12),
                         bg="#FFB6A3", fg="white", width=15, command=start_peach)
start_button.grid(row=0, column=0, padx=10)

stop_button = tk.Button(button_frame, text="Stop", font=("Segoe UI", 12),
                        bg="#FF8C69", fg="white", width=15, command=stop_peach)
stop_button.grid(row=0, column=1, padx=10)

add_message("Peach", "Hello! Click 'Start Listening' to begin.")

root.mainloop()
