from AppOpener import open as open_app, close as close_app
from webbrowser import open as webopen
from pywhatkit import search, playonyt
from dotenv import dotenv_values
from bs4 import BeautifulSoup
from rich import print
from groq import Groq
import webbrowser
import subprocess
import requests
import keyboard
import asyncio
import os

# Load environment variables
script_dir = os.path.dirname(os.path.abspath(__file__))
env_path = os.path.join(script_dir, "..", ".env")
env_vars = dotenv_values(env_path)

groq_api_key = env_vars.get("groq_api_key")
username = env_vars.get("username", "User")

# Define CSS classes for parsing specific elements in HTML content.
classes = [
    "ZCwuf", "hgKElc", "LTK00 SY7ric", "Z0LcW",
    "gsrt vk_bk FzvWSb YwPhnf", "pclqee",
    "tw-Data-text tw-text-small tw-ta",
    "i8Zr6d", "O5uR6d LTK00", "vlzY6d",
    "webanswers-webanswers_table webanswers-table",
    "dDoNo ikb4Bb gsrt", "sXLa0e",
    "LWkfKe", "VQF4g", "qv3Wpe",
    "kno-rdesc", "SPZz6b"
]

# Define a user-agent for making web requests.
useragent = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/100.0.4896.75 Safari/537.36"
)

# Initialize the Groq client with the API key.
if not groq_api_key:
    # Fallback to check if it's in os.environ
    groq_api_key = os.environ.get("groq_api_key")

client = Groq(api_key=groq_api_key)

# Predefined professional responses for user interactions.
professional_responses = [
    "Your satisfaction is my top priority; feel free to reach out if there's anything else I can help you with.",
    "I'm at your service for any additional questions or support you may need—don't hesitate to ask."
]

# List to store chatbot messages.
messages = []

# System message to provide context to the chatbot.
systemChatbot = [
    {
        "role": "system",
        "content": f"Hello, I am {username}. You're a content writer. You have to write content like letters, applications, or codes based on the topic provided."
    }
]

def GoogleSearch(topic):
    search(topic)
    return True

def Content(Topic):
    def OpenNotepad(file_path):
        default_text_editor = "notepad.exe"
        subprocess.Popen([default_text_editor, file_path])
    
    def contentWriterAI(prompt):
        messages.append({"role": "user", "content": prompt})
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant", # Changed to a faster model
            messages=systemChatbot + messages,
            temperature=0.7,
            max_tokens=1000,
            stream=False # Changed to False for easier handling here
        )

        answer = completion.choices[0].message.content
        answer = answer.replace("</s>", "").strip()
        messages.append({"role": "assistant", "content": answer})
        return answer

    clean_topic = Topic.replace("content", "").strip()
    contentByAI = contentWriterAI(clean_topic)

    data_dir = os.path.join(script_dir, "Data")
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)

    file_name = f"{clean_topic.lower().replace(' ', '')}.txt"
    file_path = os.path.join(data_dir, file_name)

    with open(file_path, "w", encoding="utf-8") as file:
        file.write(contentByAI)

    OpenNotepad(file_path)
    return True

def YouTube(topic):
    playonyt(topic)
    return True

def YouTubeSearch(topic):
    search_query = topic.replace("youtube search", "").strip()
    webbrowser.open(f"https://www.youtube.com/results?search_query={search_query}")
    return True

def OpenApp(app, sess=requests.Session()):
    try:
        # Try AppOpener first
        open_app(app, match_closest=True, output=True)
        return True
    except Exception as e:
        print(f"AppOpener failed for {app}: {e}")
        
        def extract_links(html):
            if html is None:
                return []
            soup = BeautifulSoup(html, 'html.parser')
            # Extract links that might be the official website
            links = []
            for a in soup.find_all("a", href=True):
                if "http" in a['href'] and "google.com" not in a['href']:
                    links.append(a['href'])
            return links

        def search_google(query):
            url = f"https://www.google.com/search?q={query}"
            headers = {"User-Agent": useragent}
            response = sess.get(url, headers=headers)

            if response.status_code == 200:
                return response.text
            else:
                print("failed to fetch result")
            return None
        
        html = search_google(app)
        
        if html:
            links = extract_links(html)
            if links:
                webopen(links[0])
                return True
    return False

def CloseApp(app):
    if "chrome" in app:
        # Be careful with closing chrome
        pass
    else:
        try:
            close_app(app, match_closest=True, output=True)
            return True
        except:
            return False
    return True

def system_task(command):
    def mute():
        keyboard.press_and_release("volume mute")
    def volumedown():
        keyboard.press_and_release("volume down")
    def volumeup():
        keyboard.press_and_release("volume up")

    if "mute" in command or "unmute" in command:
        mute()
    elif "volume down" in command:
        volumedown()
    elif "volume up" in command:
        volumeup()
    return True

async def TranslateAndExecute(commands: list[str]):
    funcs = []
    for cmd in commands:
        cmd = cmd.strip().lower()
        if not cmd:
            continue
            
        if cmd.startswith("open "):
            app_name = cmd.removeprefix("open ")
            if "file" in app_name: # Handle special cases if any
                pass
            else:
                funcs.append(asyncio.to_thread(OpenApp, app_name))
        elif cmd.startswith("close "):
            app_name = cmd.removeprefix("close ")
            funcs.append(asyncio.to_thread(CloseApp, app_name))
        elif cmd.startswith("play "):
            song_name = cmd.removeprefix("play ")
            funcs.append(asyncio.to_thread(YouTube, song_name))
        elif cmd.startswith("google search "):
            topic = cmd.removeprefix("google search ")
            funcs.append(asyncio.to_thread(GoogleSearch, topic))
        elif cmd.startswith("youtube search "):
            topic = cmd.removeprefix("youtube search ")
            funcs.append(asyncio.to_thread(YouTubeSearch, topic))
        elif cmd.startswith("content "):
            topic = cmd.removeprefix("content ")
            funcs.append(asyncio.to_thread(Content, topic))
        elif cmd.startswith("system "):
            task = cmd.removeprefix("system ")
            funcs.append(asyncio.to_thread(system_task, task))
        elif cmd.startswith("general ") or cmd.startswith("realtime "):
            # These are usually handled by Chatbot.py or RealtimeSearchengine.py
            pass
        else:
            print(f"Unknown command: {cmd}")

    if funcs:
        results = await asyncio.gather(*funcs)
        return results
    return []

async def Automation(commands: list[str]):
    await TranslateAndExecute(commands)
    return True

if __name__ == "__main__":
    # Example usage:
    # asyncio.run(automation(["open notepad", "system volume up"]))
    pass