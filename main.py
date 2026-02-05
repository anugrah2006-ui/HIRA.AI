# ===================== IMPORTS =====================

from Frontend.GUI import (
    GraphicalUserInterface,
    SetAssistantStatus,
    ShowTextToScreen,
    TempDirectoryPath,
    SetMicrophoneStatus,
    AnswerModifier,
    QueryModifier,
    GetMicrophoneStatus,
    GetAssistantStatus
)

from Backend.Model import FirstLayerDMM
from Backend.RealtimeSearchEngine import RealtimeSearchEngine
from Backend.Automation import Automation
from Backend.SpeechToText import SpeechRecognition
from Backend.Chatbot import ChatBot
from Backend.TextToSpeech import TTS

from dotenv import dotenv_values
from asyncio import run
from time import sleep
import subprocess
import threading
import json
import os

# ===================== ENV =====================

env_vars = dotenv_values(".env")
Username = env_vars.get("Username", "User")
Assistantname = env_vars.get("Assistantname", "Assistant")

DefaultMessage = (
    f"{Username} : Hello {Assistantname}, How are you?\n"
    f"{Assistantname} : Welcome {Username}. I am doing well. How may I help you?"
)

Functions = [
    "open", "close", "play",
    "system", "content",
    "google search", "youtube search"
]

subprocesses = []

# ===================== CHAT LOG =====================

def ReadChatLogJson():
    try:
        with open(r"Data\ChatLog.json", "r", encoding="utf-8") as file:
            return json.load(file)
    except Exception:
        return []


def ShowDefaultChatIfNoChats():
    try:
        with open(r"Data\ChatLog.json", "r", encoding="utf-8") as file:
            if len(file.read()) < 5:
                with open(TempDirectoryPath("Database.data"), "w", encoding="utf-8"):
                    pass
                with open(TempDirectoryPath("Responses.data"), "w", encoding="utf-8") as f:
                    f.write(DefaultMessage)
    except FileNotFoundError:
        pass


def ChatLogIntegration():
    chatlog = ReadChatLogJson()
    formatted = []

    for entry in chatlog:
        role = Username if entry["role"] == "user" else Assistantname
        formatted.append(f"{role} : {entry['content']}")

    with open(TempDirectoryPath("Database.data"), "w", encoding="utf-8") as file:
        file.write(AnswerModifier("\n".join(formatted)))


def ShowChatsOnGUI():
    try:
        with open(TempDirectoryPath("Database.data"), "r", encoding="utf-8") as file:
            data = file.read()

        if data.strip():
            with open(TempDirectoryPath("Responses.data"), "w", encoding="utf-8") as file:
                file.write(data)
    except FileNotFoundError:
        pass


def InitialExecution():
    SetMicrophoneStatus("False")
    ShowTextToScreen("")
    ShowDefaultChatIfNoChats()
    ChatLogIntegration()
    ShowChatsOnGUI()


InitialExecution()

# ===================== MAIN AI LOOP =====================

def MainExecution():

    SetAssistantStatus("Listening...")
    query = SpeechRecognition()
    ShowTextToScreen(f"{Username} : {query}")

    SetAssistantStatus("Thinking...")
    decision = FirstLayerDMM(query)

    print(f"\nDecision : {decision}\n")

    merged_query = " and ".join(
        " ".join(i.split()[1:])
        for i in decision
        if i.startswith(("general", "realtime"))
    )

    # ---------- Automation ----------
    for q in decision:
        if any(q.startswith(f) for f in Functions):
            run(Automation(decision))
            break

    # ---------- Image Generation ----------
    for q in decision:
        if "generate" in q:
            with open(r"Frontend\Files\ImageGeneration.data", "w") as file:
                file.write(f"{q},True")

            try:
                p = subprocess.Popen(
                    ["python", r"Backend\ImageGeneration.py"],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE
                )
                subprocesses.append(p)
            except Exception as e:
                print(f"Image generation error: {e}")

    # ---------- Realtime ----------
    if any(i.startswith("realtime") for i in decision):
        SetAssistantStatus("Searching...")
        answer = RealtimeSearchEngine(QueryModifier(merged_query))
        ShowTextToScreen(f"{Assistantname} : {answer}")
        TextToSpeech(answer)
        return

    # ---------- General ----------
    for q in decision:
        if q.startswith("general"):
            query_final = q.replace("general ", "")
            answer = ChatBot(QueryModifier(query_final))
            ShowTextToScreen(f"{Assistantname} : {answer}")
            TextToSpeech(answer)
            return

        if q == "exit":
            answer = "Okay, Bye!"
            ShowTextToScreen(f"{Assistantname} : {answer}")
            TextToSpeech(answer)
            os._exit(0)

# ===================== THREADS =====================

def FirstThread():
    while True:
        if GetMicrophoneStatus() == "True":
            MainExecution()
        else:
            if "Available..." not in GetAssistantStatus():
                SetAssistantStatus("Available...")
            sleep(0.1)  # CPU SAFE


def SecondThread():
    GraphicalUserInterface()


# ===================== ENTRY =====================

if __name__ == "__main__":
    threading.Thread(target=FirstThread, daemon=True).start()
    SecondThread()
