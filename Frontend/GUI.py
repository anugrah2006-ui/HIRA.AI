from PySide6.QtWidgets import QApplication, QMainWindow, QTextEdit, QStackedWidget, QWidget, QLineEdit, QGridLayout, QVBoxLayout, QHBoxLayout, QPushButton, QFrame, QLabel, QSizePolicy
from PySide6.QtGui import QIcon, QPainter, QMovie, QColor, QTextCharFormat, QFont, QPixmap, QTextBlockFormat
from PySide6.QtCore import Qt, QSize, QTimer
from dotenv import dotenv_values
import os
import sys

# Get the directory where GUI.py is located
current_dir = os.path.dirname(os.path.abspath(__file__))
# Get the project root directory
project_root = os.path.dirname(current_dir)

# Load environment variables from the project root
env_vars = dotenv_values(os.path.join(project_root, ".env"))
Assistantname = env_vars.get("Assistant_name", "Hira")

old_chat_message = ""
TempDirPath = os.path.join(current_dir, "Files")
GraphicsDirPath = os.path.join(current_dir, "Graphics")

# Ensure TempDirPath exists
if not os.path.exists(TempDirPath):
    os.makedirs(TempDirPath)

def AnswerModifier(answer):
    lines = answer.split("\n")
    non_empty_lines = [line for line in lines if line.strip()]
    modified_answer = "\n".join(non_empty_lines)
    return modified_answer

def QueryModifier(query):
    new_query = query.lower().strip()
    query_words = new_query.split()
    question_words = [
        "how", "what", "who", "where", "when", "why",
        "which", "whose", "whom", "can you",
        "what's", "where's", "how's"
    ]

    if not query_words:
        return ""

    if any(word + " " in new_query for word in question_words):
        if query_words[-1][-1] in [".", "?", "!"]:
            new_query = new_query[:-1] + "?"
        else:
            new_query += "?"
    else:
        if query_words[-1][-1] in [".", "?", "!"]:
            new_query = new_query[:-1] + "."
        else:
            new_query += "."

    return new_query.capitalize()

def SetMicrophoneStatus(Command):
    with open(os.path.join(TempDirPath, "Mic.data"), "w", encoding="utf-8") as file:
        file.write(Command)

def GetMicrophoneStatus():
    try:
        with open(os.path.join(TempDirPath, "Mic.data"), "r", encoding="utf-8") as file:
            Status = file.read()
            return Status
    except FileNotFoundError:
        return "True"

def SetAssistantName(Name):
    with open(os.path.join(TempDirPath, "AssistantName.data"), "w", encoding="utf-8") as file:
        file.write(Name)

def GetAssistantName():
    try:
        with open(os.path.join(TempDirPath, "AssistantName.data"), "r", encoding="utf-8") as file:
            Status = file.read()
            return Status
    except FileNotFoundError:
        return Assistantname

def MicButtonInitialed():
    SetMicrophoneStatus("False")

def MicButtonClosed():
    SetMicrophoneStatus("True")

def GraphicsDirectoryPath(Filename):
    path = os.path.join(GraphicsDirPath, Filename)
    return path

def TempDirectoryPath(Filename):
    path = os.path.join(TempDirPath, Filename)
    return path

def ShowTextToScreen(text):
    with open(os.path.join(TempDirPath, "response.data"), "w", encoding="utf-8") as file:
        file.write(text)

def SetAssistantStatus(Status):
    with open(os.path.join(TempDirPath, "Status.data"), "w", encoding="utf-8") as file:
        file.write(Status)

def GetAssistantStatus():
    try:
        with open(os.path.join(TempDirPath, "Status.data"), "r", encoding="utf-8") as file:
            Status = file.read()
            return Status
    except FileNotFoundError:
        return "Available..."

class ChatSection(QWidget):
    def __init__(self):
        super(ChatSection, self).__init__()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)

        self.chat_text_edit = QTextEdit()
        self.chat_text_edit.setReadOnly(True)
        self.chat_text_edit.setTextInteractionFlags(Qt.NoTextInteraction)
        self.chat_text_edit.setFrameStyle(QFrame.NoFrame)

        layout.addWidget(self.chat_text_edit)

        self.setStyleSheet("background-color: black;")
        layout.setSizeConstraint(QVBoxLayout.SetDefaultConstraint)
        layout.setStretch(1, 1)

        self.setSizePolicy(
            QSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        )

        text_color = QColor(0, 200, 255) # HIRA Cyan
        text_color_text = QTextCharFormat()
        text_color_text.setForeground(text_color)
        self.chat_text_edit.setCurrentCharFormat(text_color_text)

        self.gif_label = QLabel()
        self.gif_label.setStyleSheet("border: none;")

        movie = QMovie(GraphicsDirectoryPath("hira.gif"))

        max_gif_size_w = 480
        max_gif_size_h = 270
        movie.setScaledSize(QSize(max_gif_size_w, max_gif_size_h))

        self.gif_label.setAlignment(Qt.AlignRight | Qt.AlignBottom)
        self.gif_label.setMovie(movie)
        movie.start()

        layout.addWidget(self.gif_label)

        self.label = QLabel("")
        self.label.setStyleSheet(
            "color: white; font-size: 16px; margin-right: 195px; "
            "border: none; margin-top: -30px;"
        )
        self.label.setAlignment(Qt.AlignRight)
        layout.addWidget(self.label)

        layout.setSpacing(10)
        
        font = QFont()
        font.setPointSize(13)
        self.chat_text_edit.setFont(font)
        
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.loadMessages)
        self.timer.timeout.connect(self.SpeechRecogText)
        self.timer.start(50)
        
        self.setStyleSheet("""
        QScrollBar:vertical {
            border: none;
            background: black;
            width: 10px;
            margin: 0px 0px 0px 0px;
        }

        QScrollBar::handle:vertical {
            background: white;
            min-height: 20px;
        }

        QScrollBar::add-line:vertical {
            background: black;
            subcontrol-position: top;
            subcontrol-origin: margin;
            height: 10px;
        }

        QScrollBar::sub-line:vertical {
            background: black;
            subcontrol-position: bottom;
            subcontrol-origin: margin;
            height: 10px;
        }

        QScrollBar::up-arrow:vertical,
        QScrollBar::down-arrow:vertical {
            border: none;
            background: none;
            color: transparent;
        }

        QScrollBar::add-page:vertical,
        QScrollBar::sub-page:vertical {
            background: none;
        }
        """)

    def loadMessages(self):
        global old_chat_message
        try:
            if os.path.exists(TempDirectoryPath("response.data")):
                with open(TempDirectoryPath("response.data"), "r", encoding="utf-8") as file:
                    messages = file.read()
                    if messages and str(old_chat_message) != str(messages):
                        self.addMessage(messages, "white")
                        old_chat_message = messages
        except Exception:
            pass

    def SpeechRecogText(self):
        try:
            if os.path.exists(TempDirectoryPath("Status.data")):
                with open(TempDirectoryPath("Status.data"), "r", encoding="utf-8") as file:
                    messages = file.read()
                    self.label.setText(messages)
        except Exception:
            pass

    def addMessage(self, message, color):
        cursor = self.chat_text_edit.textCursor()
        format = QTextCharFormat()
        formatm = QTextBlockFormat()
        formatm.setTopMargin(10)
        formatm.setLeftMargin(10)

        format.setForeground(QColor(color))

        cursor.setCharFormat(format)
        cursor.setBlockFormat(formatm)
        cursor.insertText(message + "\n")

        self.chat_text_edit.setTextCursor(cursor)

class InitialScreen(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        screen = QApplication.primaryScreen().geometry()
        screen_width = screen.width()
        screen_height = screen.height()

        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)

        self.gif_label = QLabel()
        movie = QMovie(GraphicsDirectoryPath("hira.gif"))
        self.gif_label.setMovie(movie)

        # Scale GIF to a proportional size based on screen height for better fit
        gif_height = int(screen_height * 0.5)
        gif_width = int(gif_height * 16 / 9) # Assuming 16:9 aspect ratio
        movie.setScaledSize(QSize(gif_width, gif_height))

        self.gif_label.setAlignment(Qt.AlignCenter)
        movie.start()

        self.icon_label = QLabel()
        # Fallback to unmute.png if Mic_on.png isn't there
        mic_icon = "unmute.png" if not os.path.exists(GraphicsDirectoryPath("Mic_on.png")) else "Mic_on.png"
        pixmap = QPixmap(GraphicsDirectoryPath(mic_icon))
        if not pixmap.isNull():
            new_pixmap = pixmap.scaled(80, 80, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.icon_label.setPixmap(new_pixmap)
        
        self.icon_label.setFixedSize(100, 100)
        self.icon_label.setAlignment(Qt.AlignCenter)

        self.toggled = True
        self.icon_label.mousePressEvent = self.toggle_icon

        self.label = QLabel("Initializing HIRA...")
        self.label.setStyleSheet(
            "color: white; font-size: 20px; font-weight: bold; margin-bottom: 20px;"
        )

        content_layout.addStretch(2)
        content_layout.addWidget(self.gif_label, alignment=Qt.AlignCenter)
        content_layout.addStretch(1)
        content_layout.addWidget(self.label, alignment=Qt.AlignCenter)
        content_layout.addWidget(self.icon_label, alignment=Qt.AlignCenter)
        content_layout.addStretch(1)

        self.setLayout(content_layout)
        # self.setFixedHeight(screen_height)
        # self.setFixedWidth(screen_width)
        self.setStyleSheet("background-color: black;")

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.SpeechRecogText)
        self.timer.start(50)

    def SpeechRecogText(self):
        try:
            if os.path.exists(TempDirectoryPath("Status.data")):
                with open(TempDirectoryPath("Status.data"), "r", encoding="utf-8") as file:
                    messages = file.read()
                    if messages:
                        self.label.setText(messages)
        except Exception:
            pass

    def load_icon(self, filename, width=80, height=80):
        pixmap = QPixmap(GraphicsDirectoryPath(filename))
        if not pixmap.isNull():
            new_pixmap = pixmap.scaled(width, height, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.icon_label.setPixmap(new_pixmap)

    def toggle_icon(self, event=None):
        if self.toggled:
            # Try Mic_on.png or unmute.png
            mic_on = "Mic_on.png" if os.path.exists(GraphicsDirectoryPath("Mic_on.png")) else "unmute.png"
            self.load_icon(mic_on)
            MicButtonInitialed()
        else:
            # Try Mic_off.png or mute.png
            mic_off = "Mic_off.png" if os.path.exists(GraphicsDirectoryPath("Mic_off.png")) else "mute.png"
            self.load_icon(mic_off)
            MicButtonClosed()

        self.toggled = not self.toggled

class MessageScreen(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        screen = QApplication.primaryScreen().geometry()
        screen_width = screen.width()
        screen_height = screen.height()

        layout = QVBoxLayout()
        chat_section = ChatSection()
        layout.addWidget(chat_section)

        self.setLayout(layout)
        self.setStyleSheet("background-color: black;")
        # self.setFixedHeight(screen_height)
        # self.setFixedWidth(screen_width)

class CustomTopBar(QWidget):
    def __init__(self, parent, stacked_widget):
        super().__init__(parent)
        self.stacked_widget = stacked_widget
        self.initUI()

    def initUI(self):
        self.setFixedHeight(60)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 0, 20, 0)

        title_label = QLabel(f"{str(Assistantname).upper()} AI")
        title_label.setStyleSheet("color: white; font-size: 22px; font-weight: bold;")
        layout.addWidget(title_label)
        layout.addStretch(1)

        home_button = self.create_nav_button("Home.png", " HOME ", 0)
        chat_button = self.create_nav_button("chats.png", " CHAT ", 1)
        
        layout.addWidget(home_button)
        layout.addWidget(chat_button)
        layout.addStretch(1)

        min_btn = self.create_window_button("minimize.png", self.minimizeWindow)
        max_btn = self.create_window_button("maximize.png", self.maximizeWindow)
        close_btn = self.create_window_button("close.png", self.closeWindow)

        layout.addWidget(min_btn)
        layout.addWidget(max_btn)
        layout.addWidget(close_btn)

        self.draggable = True
        self.offset = None

    def create_nav_button(self, icon_name, text, index):
        btn = QPushButton(text)
        icon = QIcon(GraphicsDirectoryPath(icon_name))
        btn.setIcon(icon)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setStyleSheet("""
            QPushButton {
                height: 40px; 
                padding: 0 15px;
                background-color: #111; 
                color: white; 
                border: 1px solid #333;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #222;
                border: 1px solid #00c8ff;
            }
        """)
        btn.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(index))
        return btn

    def create_window_button(self, icon_name, slot):
        btn = QPushButton()
        icon = QIcon(GraphicsDirectoryPath(icon_name))
        btn.setIcon(icon)
        btn.setFixedSize(30, 30)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setStyleSheet("QPushButton { background: transparent; border: none; } QPushButton:hover { background: #333; }")
        btn.clicked.connect(slot)
        return btn

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(10, 10, 10))
        super().paintEvent(event)

    def minimizeWindow(self): self.window().showMinimized()
    def closeWindow(self): self.window().close()
    def maximizeWindow(self):
        if self.window().isMaximized(): self.window().showNormal()
        else: self.window().showMaximized()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.draggable = True
            self.offset = event.position().toPoint()

    def mouseMoveEvent(self, event):
        if self.draggable and self.offset:
            self.window().move(event.globalPosition().toPoint() - self.offset)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.initUI()

    def initUI(self):
        screen = QApplication.primaryScreen().geometry()
        
        self.stacked_widget = QStackedWidget(self)
        self.stacked_widget.addWidget(InitialScreen(self))
        self.stacked_widget.addWidget(MessageScreen(self))

        self.setGeometry(0, 0, screen.width(), screen.height())
        self.setStyleSheet("background-color: black;")

        self.top_bar = CustomTopBar(self, self.stacked_widget)
        
        central_widget = QWidget()
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        main_layout.addWidget(self.top_bar)
        main_layout.addWidget(self.stacked_widget)
        
        self.setCentralWidget(central_widget)

def GraphicalUserInterface():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    GraphicalUserInterface()
