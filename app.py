import os
import io
import time
import threading
import tkinter as tk
from tkinter import ttk

import keyboard
import mss
from PIL import Image
from dotenv import load_dotenv
from google import genai
from google.genai import types


# ==========================================
# 1. CONFIGURATION
# ==========================================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL")

if not API_KEY:
    raise RuntimeError(
        "Missing GEMINI_API_KEY. Check your .env file."
    )

if not MODEL:
    raise RuntimeError(
        "Missing GEMINI_MODEL. Check your .env file."
    )

client = genai.Client(api_key=API_KEY)


# ==========================================
# 2. AI SYSTEM PROMPT
# ==========================================

SYSTEM_PROMPT = """
You are an AI assistant helping a community member
participate naturally in the LevelUp and NU World
Discord community.

Analyze the supplied Discord screenshot.

YOUR TASK:
1. Read the visible messages.
2. Understand the conversation context.
3. Identify the latest relevant message that could
   benefit from a reply.
4. Suggest three possible responses.

RESPONSE STYLES:

OPTION 1 - NATURAL
A casual, friendly and natural response.

OPTION 2 - FUNNY
A light joke, playful response or suitable meme-style reply.

OPTION 3 - HELPFUL
A useful and relevant response to the conversation.

IMPORTANT RULES:

- Write in natural, idiomatic English.
- Include a Vietnamese translation for every suggestion.
- Keep replies short and easy to copy.
- Sound like a normal community member.
- Do not sound like a corporate customer support agent.
- Do not pretend to be a developer, moderator or admin.
- Never claim personal gameplay experience.
- Never invent gameplay reports or player experiences.
- Never invent rewards, token prices, events or features.
- Never invent transaction statuses or blockchain data.
- Do not make unsupported claims about NU World.
- If information is unclear, say that it is unclear.
- Do not reply to every message.
- Avoid repetitive or overly promotional responses.
- Do not expose private information visible in screenshots.

If no suitable response is needed, explain why.

OUTPUT FORMAT:

TARGET MESSAGE:
[Identify the message being answered]

CONTEXT:
[Briefly explain the conversation context]

OPTION 1 - NATURAL
English: ...
Vietnamese: ...

OPTION 2 - FUNNY
English: ...
Vietnamese: ...

OPTION 3 - HELPFUL
English: ...
Vietnamese: ...
"""


# ==========================================
# 3. MAIN APPLICATION
# ==========================================

class LevelUpAssistant:

    def __init__(self, root):

        self.root = root
        self.root.title("LevelUp AI Assistant")
        self.root.geometry("850x700")
        self.root.minsize(650, 500)
        self.root.configure(bg="#f3f4f6")

        self.is_analyzing = False
        self.hotkey_enabled = False

        self.build_ui()
        self.register_hotkey()

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.close_app
        )

    # --------------------------------------
    # UI
    # --------------------------------------

    def build_ui(self):

        header = tk.Frame(
            self.root,
            bg="#202938",
            padx=22,
            pady=18
        )
        header.pack(fill="x")

        tk.Label(
            header,
            text="LevelUp AI Assistant",
            font=("Segoe UI", 20, "bold"),
            fg="white",
            bg="#202938"
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Discord Community Reply Assistant | Google Gemini",
            font=("Segoe UI", 9),
            fg="#cbd5e1",
            bg="#202938"
        ).pack(anchor="w", pady=(5, 0))

        controls = tk.Frame(
            self.root,
            bg="#f3f4f6",
            padx=20,
            pady=15
        )
        controls.pack(fill="x")

        self.capture_button = ttk.Button(
            controls,
            text="Capture Discord Chat",
            command=self.start_capture
        )
        self.capture_button.pack(side="left")

        ttk.Button(
            controls,
            text="Clear Results",
            command=self.clear_results
        ).pack(side="left", padx=8)

        self.status = tk.StringVar(
            value="Ready. Capture a Discord conversation."
        )

        tk.Label(
            self.root,
            textvariable=self.status,
            bg="#f3f4f6",
            fg="#334155",
            font=("Segoe UI", 9)
        ).pack(anchor="w", padx=22)

        hotkey_text = (
            "Shortcut: Ctrl + Shift + Space"
            if self.hotkey_enabled
            else "Hotkey unavailable. Use the Capture button."
        )

        self.hotkey_label = tk.Label(
            self.root,
            text=hotkey_text,
            bg="#f3f4f6",
            fg="#64748b",
            font=("Segoe UI", 9)
        )
        self.hotkey_label.pack(anchor="w", padx=22, pady=(3, 0))

        result_frame = tk.Frame(
            self.root,
            bg="white",
            padx=15,
            pady=12
        )
        result_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=15
        )

        tk.Label(
            result_frame,
            text="AI Suggestions",
            font=("Segoe UI", 12, "bold"),
            bg="white",
            fg="#202938"
        ).pack(anchor="w", pady=(0, 8))

        text_frame = tk.Frame(result_frame)
        text_frame.pack(fill="both", expand=True)

        scrollbar = ttk.Scrollbar(text_frame)
        scrollbar.pack(side="right", fill="y")

        self.output = tk.Text(
            text_frame,
            wrap="word",
            font=("Segoe UI", 10),
            bg="white",
            fg="#202938",
            relief="flat",
            padx=10,
            pady=10,
            yscrollcommand=scrollbar.set
        )

        self.output.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.config(command=self.output.yview)

        self.output.insert(
            "1.0",
            "Welcome to LevelUp AI Assistant.\n\n"
            "1. Open Discord.\n"
            "2. Capture the conversation area.\n"
            "3. Wait for Gemini to analyze it.\n"
            "4. Copy a suitable suggestion.\n\n"
            "The application will never send messages "
            "to Discord automatically."
        )

        self.output.config(state="disabled")

        footer = tk.Frame(
            self.root,
            bg="#f3f4f6",
            padx=20,
            pady=12
        )
        footer.pack(fill="x")

        ttk.Button(
            footer,
            text="Copy All Results",
            command=self.copy_all
        ).pack(side="left")

        tk.Label(
            footer,
            text="You remain in control of every message.",
            bg="#f3f4f6",
            fg="#64748b",
            font=("Segoe UI", 8)
        ).pack(side="right")

    # --------------------------------------
    # GLOBAL HOTKEY
    # --------------------------------------

    def register_hotkey(self):

        try:
            keyboard.add_hotkey(
                "ctrl+shift+space",
                lambda: self.root.after(
                    0,
                    self.start_capture
                )
            )

            self.hotkey_enabled = True
            self.hotkey_label.config(
                text="Shortcut: Ctrl + Shift + Space"
            )

        except Exception as error:

            self.hotkey_enabled = False

            self.hotkey_label.config(
                text="Hotkey unavailable. Use Capture button."
            )

            print("Hotkey error:", error)

    # --------------------------------------
    # SCREEN AREA SELECTION
    # --------------------------------------

    def start_capture(self):

        if self.is_analyzing:
            self.status.set(
                "Please wait for the current analysis."
            )
            return

        if self.root.state() == "withdrawn":
            return

        self.root.withdraw()

        overlay = tk.Toplevel(self.root)
        overlay.attributes("-fullscreen", True)
        overlay.attributes("-topmost", True)
        overlay.attributes("-alpha", 0.30)
        overlay.configure(bg="black")

        canvas = tk.Canvas(
            overlay,
            bg="black",
            highlightthickness=0,
            cursor="cross"
        )
        canvas.pack(fill="both", expand=True)

        canvas.create_text(
            30,
            30,
            anchor="nw",
            text=(
                "DRAG TO SELECT DISCORD CHAT AREA\n"
                "Press ESC to cancel"
            ),
            fill="white",
            font=("Segoe UI", 15, "bold")
        )

        selection = {
            "start_x": 0,
            "start_y": 0,
            "rect": None
        }

        def on_press(event):

            selection["start_x"] = event.x
            selection["start_y"] = event.y

            selection["rect"] = canvas.create_rectangle(
                event.x,
                event.y,
                event.x,
                event.y,
                outline="#00ff88",
                width=3
            )

        def on_drag(event):

            if selection["rect"] is not None:

                canvas.coords(
                    selection["rect"],
                    selection["start_x"],
                    selection["start_y"],
                    event.x,
                    event.y
                )

        def on_release(event):

            x1 = selection["start_x"]
            y1 = selection["start_y"]
            x2 = event.x
            y2 = event.y

            left = min(x1, x2)
            top = min(y1, y2)
            width = abs(x2 - x1)
            height = abs(y2 - y1)

            overlay.destroy()

            self.root.after(
                350,
                lambda: self.capture_area(
                    left,
                    top,
                    width,
                    height
                )
            )

        def cancel(event=None):

            overlay.destroy()
            self.root.deiconify()

            self.status.set("Capture cancelled.")

        canvas.bind("<ButtonPress-1>", on_press)
        canvas.bind("<B1-Motion>", on_drag)
        canvas.bind("<ButtonRelease-1>", on_release)

        overlay.bind("<Escape>", cancel)
        overlay.focus_force()

    # --------------------------------------
    # SCREENSHOT
    # --------------------------------------

    def capture_area(
        self,
        left,
        top,
        width,
        height
    ):

        if width < 80 or height < 50:

            self.root.deiconify()
            self.status.set("Selected area is too small.")
            return

        try:

            with mss.mss() as screen:

                monitor = {
                    "left": left,
                    "top": top,
                    "width": width,
                    "height": height
                }

                screenshot = screen.grab(monitor)

                image = Image.frombytes(
                    "RGB",
                    screenshot.size,
                    screenshot.rgb
                )

            self.root.deiconify()

            self.is_analyzing = True
            self.capture_button.config(state="disabled")

            self.status.set(
                "Screenshot captured. Gemini is analyzing..."
            )

            self.show_text(
                "Analyzing Discord conversation...\n\n"
                "Please wait."
            )

            threading.Thread(
                target=self.analyze_image,
                args=(image,),
                daemon=True
            ).start()

        except Exception as error:

            self.root.deiconify()
            self.show_error(str(error))

    # --------------------------------------
    # GEMINI VISION
    # --------------------------------------

    def analyze_image(self, image):

        try:

            buffer = io.BytesIO()
            image.save(buffer, format="PNG")

            image_bytes = buffer.getvalue()

            response = None

            for attempt in range(3):

                try:

                    response = client.models.generate_content(
                        model=MODEL,
                        contents=[
                            SYSTEM_PROMPT,
                            types.Part.from_bytes(
                                data=image_bytes,
                                mime_type="image/png"
                            )
                        ],
                        config=types.GenerateContentConfig(
                            temperature=0.7
                        )
                    )

                    break

                except Exception as error:

                    error_text = str(error)

                    is_temporary = (
                        "503" in error_text
                        or "UNAVAILABLE" in error_text
                        or "500" in error_text
                    )

                    if not is_temporary or attempt == 2:
                        raise

                    wait_time = 3 * (attempt + 1)

                    time.sleep(wait_time)

            if response is None or not response.text:

                raise RuntimeError(
                    "Gemini returned an empty response."
                )

            result = response.text

            self.root.after(
                0,
                lambda: self.show_result(result)
            )

        except Exception as error:

            error_message = str(error)

            self.root.after(
                0,
                lambda: self.show_error(error_message)
            )

    # --------------------------------------
    # DISPLAY RESULTS
    # --------------------------------------

    def show_text(self, text):

        self.output.config(state="normal")

        self.output.delete("1.0", "end")
        self.output.insert("1.0", text)

        self.output.config(state="disabled")

    def show_result(self, result):

        self.show_text(result)

        self.is_analyzing = False
        self.capture_button.config(state="normal")

        self.status.set(
            "Analysis completed. You can capture again."
        )

    def show_error(self, error):

        self.show_text(
            "GEMINI ERROR\n\n"
            + error
            + "\n\nCheck your .env configuration, "
            "model availability and API quota."
        )

        self.is_analyzing = False
        self.capture_button.config(state="normal")

        self.status.set("Analysis failed.")

    # --------------------------------------
    # COPY RESULTS
    # --------------------------------------

    def copy_all(self):

        text = self.output.get(
            "1.0",
            "end-1c"
        )

        if not text.strip():
            return

        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.root.update()

        self.status.set("Results copied to clipboard.")

    # --------------------------------------
    # CLEAR RESULTS
    # --------------------------------------

    def clear_results(self):

        if self.is_analyzing:
            return

        self.show_text("")
        self.status.set("Results cleared.")

    # --------------------------------------
    # CLOSE APPLICATION
    # --------------------------------------

    def close_app(self):

        try:
            keyboard.unhook_all()
        except Exception:
            pass

        self.root.destroy()


# ==========================================
# 4. START APPLICATION
# ==========================================

if __name__ == "__main__":

    root = tk.Tk()

    app = LevelUpAssistant(root)

    root.mainloop()
