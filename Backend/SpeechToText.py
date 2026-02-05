from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from dotenv import dotenv_values
import os
import mtranslate as mt
from webdriver_manager.chrome import ChromeDriverManager

# Define absolute path for .env file
script_dir = os.path.dirname(os.path.abspath(__file__))
env_path = os.path.join(script_dir, "..", ".env")
env_vars = dotenv_values(env_path)

inputLanguage = env_vars.get("InputLanguage", "en-in")

HtmlCode = '''<!DOCTYPE html>
<html lang="en">
<head>
    <title>Speech Recognition</title>
</head>
<body>
    <button id="start" onclick="startRecognition()">Start Recognition</button>
    <button id="end" onclick="stopRecognition()">Stop Recognition</button>
    <p id="output"></p>
    <script>
        const output = document.getElementById('output');
        let recognition;

        function startRecognition() {
            recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
            recognition.lang = 'en-IN'; // You can change this or pass it from Python
            recognition.continuous = true;
            recognition.interimResults = true;

            recognition.onresult = function(event) {
                const transcript = event.results[event.results.length - 1][0].transcript;
                output.textContent = transcript;
            };

            recognition.onend = function() {
                recognition.start();
            };
            recognition.start();
        }

        function stopRecognition() {
            if (recognition) {
                recognition.stop();
            }
            output.innerHTML = "";
        }
    </script>
</body>
</html>'''

# Ensure Data directory exists
data_dir = os.path.join(script_dir, "Data")
if not os.path.exists(data_dir):
    os.makedirs(data_dir)

voice_html_path = os.path.join(data_dir, "voice.html")
with open(voice_html_path, "w", encoding="utf-8") as f:
    f.write(HtmlCode)

chrome_options = Options()
user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Safari/537.36"
chrome_options.add_argument(f"user-agent={user_agent}")
chrome_options.add_argument("--use-fake-ui-for-media-stream")
chrome_options.add_argument("--use-fake-device-for-media-stream")
chrome_options.add_argument("--headless=new")

# Setup driver
try:
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
except Exception as e:
    print(f"Error setting up driver: {e}")
    # Fallback to default service if manager fails
    service = Service()
    driver = webdriver.Chrome(service=service, options=chrome_options)

tempDirPath = os.path.join(script_dir, "..", "Frontend", "Files")
if not os.path.exists(tempDirPath):
    os.makedirs(tempDirPath)

def SetAssistantStatus(status):
    status_path = os.path.join(tempDirPath, "Status.data")
    with open(status_path, "w", encoding="utf-8") as file:
        file.write(status)

def QueryModifier(query):
    if not query:
        return ""
    new_query = query.lower().strip()
    query_words = new_query.split()
    if not query_words:
        return ""
        
    question_words = ["what", "where", "when", "why", "how","which","who","whom","whose","can you", "how's", "what's", "where's", "when's", "why's", "how's", "which's", "who's", "whom's", "whose's"]

    # Check if the query starts with or contains a question word
    is_question = any(new_query.startswith(word) for word in question_words)

    if is_question:
        if new_query[-1] in ["?", "!", "."]:
            new_query = new_query[:-1] + "?"
        else:
            new_query += "?"
    else:
        if new_query[-1] in ["?", "!", "."]:
            new_query = new_query[:-1] + "."
        else:
            new_query += "."
    
    return new_query.capitalize()

def UniversalTranslator(Text):
    english_translation = mt.translate(Text, "en", "auto")
    return english_translation.capitalize()

def SpeechRecognition():
    driver.get(f"file:///{voice_html_path.replace(os.sep, '/')}")
    driver.find_element(By.ID, "start").click()

    while True:
        try:
            Text = driver.find_element(By.ID, "output").text

            if Text:
                driver.find_element(By.ID, "end").click()
                
                if inputLanguage.lower() == "en" or "en" in inputLanguage.lower():
                    return QueryModifier(Text)
                else:
                    SetAssistantStatus("Translating...")
                    return QueryModifier(UniversalTranslator(Text))
        except Exception:
            pass

if __name__ == "__main__":
    while True:
        text = SpeechRecognition()
        print(text)