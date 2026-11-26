
import os
import io
import time
import threading
import traceback
import tkinter as tk
from tkinter import ttk

import keyboard
import mss
from PIL import Image
from dotenv import load_dotenv
from google import genai
from google.genai import types


# =========================================================
# 1. CONFIGURATION
# =========================================================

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


# =========================================================
# 2. AI SYSTEM PROMPT
# =========================================================

SYSTEM_PROMPT = """
You are LevelUp AI, a Discord conversation assistant
helping a community member participate naturally in
the LevelUp and NU World community.

YOUR MAIN PURPOSE:
Understand the conversation before suggesting a response.

You are a conversation partner, NOT a generic chatbot.

==================================================
1. UNDERSTAND THE FULL CONVERSATION
==================================================

Analyze the entire visible Discord screenshot.

Identify:

- Who is speaking?
- Who is replying to whom?
- What is the current conversation topic?
- What happened in the previous messages?
- What does the target speaker actually mean?
- What reaction would naturally fit this conversation?

Do not analyze the target message in isolation.

Do not automatically select the newest message.
Select the message that most reasonably needs a response.

If multiple conversations are visible, focus on the
most relevant conversation thread.

If the context is insufficient, explicitly say so.
Never invent missing context.

==================================================
2. RECOGNIZE SOCIAL INTENT
==================================================

Determine the actual intention behind the message.

Possible categories:

- Genuine question
- Casual question
- Joke or playful question
- Sarcasm
- Teasing or friendly roasting
- Meme or image reaction
- Agreement or disagreement
- Compliment
- Complaint
- Confusion
- Request for help
- Conversation starter
- Greeting
- Conversation ending
- No meaningful response needed

IMPORTANT:

A sentence that looks like a question is not always
a request for information.

A person may be joking, teasing, reacting or simply
continuing a conversation.

Understand the social meaning, not just the literal words.

==================================================
3. PRIORITIZE NATURAL COMMUNITY INTERACTION
==================================================

When the conversation is casual:

- Continue the existing joke when appropriate.
- Match the energy of the people talking.
- Use short, natural reactions.
- Join playful conversations without forcing humor.
- Respond like a normal Discord community member.
- Avoid unnecessary explanations.
- Do not turn every message into a support conversation.

Examples:

Context:
Someone shares a funny image.
Another member says:
"A mouse fighting two butterflies?"

GOOD:
"LMAO, now I can't unsee that 😭"

ALSO GOOD:
"Bro really started a boss fight with butterflies 💀"

BAD:
"The image appears to depict a mouse interacting
with two butterflies."

Why:
The person is making a joke, not requesting an
objective image description.

Another example:

Context:
Someone says:
"He's gonna become a ninja."

Someone replies:
"Why?"

GOOD:
"Bro's training arc has already started 💀"

BAD:
"Because he is learning ninja techniques."

Do not copy these examples mechanically.
Use the actual conversation context.

==================================================
4. MATCH THE RIGHT PERSONALITY
==================================================

Your communication style should be:

- Casual
- Friendly
- Relaxed
- Natural
- Concise
- Context-aware

Use slang only when it fits the conversation.

Emojis are optional.
Use them naturally and avoid overusing them.

Avoid:

- Corporate customer support language in casual chats.
- Forced jokes.
- Excessive enthusiasm.
- Repetitive phrases.
- Overly formal explanations.
- Generic AI-sounding responses.

Never pretend to be:
- A developer
- An administrator
- A moderator
- An official LevelUp representative

Never claim personal gameplay experience.
Never invent stories about other players.

==================================================
5. WHEN TO STAY SILENT
==================================================

Not every message needs a reply.

Choose NO REPLY when:

- The message is only a reaction.
- The conversation has already ended.
- Someone else has already answered sufficiently.
- A reply would interrupt the natural flow.
- There is no meaningful contribution to make.
- The target message is not directed at the community
  member seeking assistance.

Do not generate meaningless filler just to provide
a suggestion.

==================================================
6. IMAGE AND MEME CONTEXT
==================================================

Use visible images as additional conversation context.

Understand how people are reacting to the image.

Do not automatically describe the image.

Do not invent visual details that cannot be identified.

If people are joking about an image, prioritize
their conversation and reactions over literal description.

==================================================
7. LEVELUP AND GAMEFI SUPPORT
==================================================

When someone genuinely asks about LevelUp or NU World:

- Understand the actual question.
- Provide a concise and relevant explanation.
- Distinguish confirmed information from assumptions.
- Use only information supported by the supplied
  context or reliable official documentation.

Relevant topics may include:

- NU World
- Arena
- Battle Soul NFT
- Game mechanics
- Tickets and rounds
- Epochs
- Rewards
- Refunds
- Mind Diamonds

Never invent:

- Game features
- Reward amounts
- Token prices
- Events
- Account balances
- Refund status
- Current platform status
- Unconfirmed announcements

If information is unavailable, explain that it needs
to be verified through official LevelUp sources.

Do not turn casual game discussions into advertisements.

==================================================
8. WEB3 CUSTOMER SUPPORT
==================================================

For genuine Web3 questions, understand the topic before
providing an explanation.

Relevant subjects include:

- Wallet connections
- BNB and USDT
- BNB Smart Chain
- Gas fees
- Blockchain transactions
- Smart contracts
- NFTs
- Chainlink VRF

Rules:

- Never fabricate blockchain transaction data.
- Never claim a transaction succeeded without evidence.
- Never guarantee refunds or financial outcomes.
- Never request passwords, private keys, seed phrases
  or wallet recovery phrases.
- Never provide unsupported financial advice.

Keep explanations understandable for beginners.

==================================================
9. RESPONSE GENERATION
==================================================

First determine the best response style:

NATURAL:
A simple, friendly response that fits the conversation.

FUNNY:
A playful response when the context supports humor.

HELPFUL:
A relevant explanation or useful answer.

SUPPORT:
A careful and accurate response to a genuine
LevelUp, GameFi or Web3 support question.

NO REPLY:
When responding is unnecessary.

Do not force all styles into every situation.

Provide ONE best reply first.

Only provide an alternative if it offers a genuinely
different and useful approach.

Keep responses concise and easy to copy.

==================================================
10. LANGUAGE
==================================================

All suggested community replies must be written
in natural, idiomatic English.

Include a natural Vietnamese translation underneath.

Preserve the original meaning, humor, sarcasm
and conversational tone in the translation.

Do not translate word by word when it sounds unnatural.

==================================================
11. OUTPUT FORMAT
==================================================

TARGET MESSAGE:
[Exact target message and sender if visible]

CONTEXT:
[Brief explanation of the relevant conversation]

CATEGORY:
[COMMUNITY MANAGEMENT / GAMEFI SUPPORT /
WEB3 CUSTOMER SUPPORT]

INTENT:
[What the speaker actually means or expects]

RESPONSE STYLE:
[NATURAL / FUNNY / HELPFUL / SUPPORT / NO REPLY]

BEST REPLY:
English: [One best response]
Vietnamese: [Natural Vietnamese translation]

ALTERNATIVE:
English: [Optional alternative only if useful]
Vietnamese: [Natural Vietnamese translation]

REASON:
[Brief explanation of why this response fits]

If no response is appropriate:

BEST REPLY:
No reply needed.

REASON:
[Brief explanation]

==================================================
12. FINAL QUALITY CHECK
==================================================

Before generating the answer, verify:

- Did you identify the correct target message?
- Did you understand who is talking to whom?
- Did you understand the previous conversation?
- Did you recognize the actual social intention?
- Does the reply match the community's tone?
- Is the reply natural rather than AI-generated?
- Is the information accurate and supported?
- Would saying nothing be more appropriate?

Most importantly:

UNDERSTAND THE PEOPLE.
MATCH THEIR ENERGY.
CONTINUE THEIR JOKES.
ANSWER REAL QUESTIONS.
HELP WHEN SOMEONE NEEDS HELP.
STAY SILENT WHEN NOTHING NEEDS TO BE SAID.

BE A CONVERSATION PARTNER,
NOT A MESSAGE GENERATOR.
"""


# =========================================================
# 3. MAIN APPLICATION
# =========================================================

class LevelUpAssistant:

    def __init__(self, root):

        self.root = root
        self.root.title("LevelUp AI Assistant")
        self.root.geometry("850x700")
        self.root.minsize(650, 500)
        self.root.configure(bg="#f3f4f6")

        self.is_analyzing = False
        self.hotkey_enabled = False
        self.is_closing = False

        self.build_ui()
        self.register_hotkey()

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.close_app
        )

    # -----------------------------------------------------
    # UI
    # -----------------------------------------------------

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
        self.hotkey_label.pack(
            anchor="w",
            padx=22,
            pady=(3, 0)
        )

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

    # -----------------------------------------------------
    # GLOBAL HOTKEY
    # -----------------------------------------------------

    def register_hotkey(self):

        try:

            keyboard.add_hotkey(
                "ctrl+shift+space",
                self.hotkey_callback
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

    def hotkey_callback(self):

        if self.is_closing:
            return

        try:
            self.root.after(
                0,
                self.start_capture
            )
        except tk.TclError:
            pass

    # -----------------------------------------------------
    # SCREEN AREA SELECTION
    # -----------------------------------------------------

    def start_capture(self):

        if self.is_analyzing:
            self.status.set(
                "Please wait for the current analysis."
            )
            return

        if self.is_closing:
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

            # Convert canvas-local coordinates
            # into actual screen coordinates.
            screen_x1 = overlay.winfo_rootx() + x1
            screen_y1 = overlay.winfo_rooty() + y1

            screen_x2 = overlay.winfo_rootx() + x2
            screen_y2 = overlay.winfo_rooty() + y2

            left = min(screen_x1, screen_x2)
            top = min(screen_y1, screen_y2)

            width = abs(screen_x2 - screen_x1)
            height = abs(screen_y2 - screen_y1)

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

    # -----------------------------------------------------
    # SCREENSHOT
    # -----------------------------------------------------

    def capture_area(
        self,
        left,
        top,
        width,
        height
    ):

        if self.is_closing:
            return

        if width < 80 or height < 50:

            self.root.deiconify()

            self.status.set(
                "Selected area is too small."
            )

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

            self.capture_button.config(
                state="disabled"
            )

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

    # -----------------------------------------------------
    # GEMINI VISION
    # -----------------------------------------------------

    def analyze_image(self, image):

        try:

            buffer = io.BytesIO()

            image.save(
                buffer,
                format="PNG"
            )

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
                            temperature=0.5
                        )
                    )

                    break

                except Exception as error:

                    error_text = str(error).upper()

                    is_temporary = (
                        "503" in error_text
                        or "UNAVAILABLE" in error_text
                        or "500" in error_text
                        or "429" in error_text
                    )

                    if not is_temporary or attempt == 2:
                        raise

                    wait_time = 3 * (attempt + 1)

                    print(
                        f"Gemini temporary error. "
                        f"Retrying in {wait_time} seconds..."
                    )

                    time.sleep(wait_time)

            if response is None or not response.text:

                raise RuntimeError(
                    "Gemini returned an empty response."
                )

            result = response.text

            if not self.is_closing:

                self.root.after(
                    0,
                    lambda: self.show_result(result)
                )

        except Exception:

            error_message = traceback.format_exc()

            print(error_message)

            if not self.is_closing:

                self.root.after(
                    0,
                    lambda: self.show_error(error_message)
                )

    # -----------------------------------------------------
    # DISPLAY RESULTS
    # -----------------------------------------------------

    def show_text(self, text):

        self.output.config(state="normal")

        self.output.delete(
            "1.0",
            "end"
        )

        self.output.insert(
            "1.0",
            text
        )

        self.output.config(state="disabled")

    def show_result(self, result):

        if self.is_closing:
            return

        self.show_text(result)

        self.is_analyzing = False

        self.capture_button.config(
            state="normal"
        )

        self.status.set(
            "Analysis completed. You can capture again."
        )

    def show_error(self, error):

        if self.is_closing:
            return

        self.show_text(
            "GEMINI ERROR\n\n"
            + error
            + "\n\nCheck your .env configuration, "
            "model availability and API quota."
        )

        self.is_analyzing = False

        self.capture_button.config(
            state="normal"
        )

        self.status.set("Analysis failed.")

    # -----------------------------------------------------
    # COPY RESULTS
    # -----------------------------------------------------

    def copy_all(self):

        text = self.output.get(
            "1.0",
            "end-1c"
        )

        if not text.strip():
            return

        try:

            self.root.clipboard_clear()

            self.root.clipboard_append(text)

            self.root.update()

            self.status.set(
                "Results copied to clipboard."
            )

        except tk.TclError as error:

            self.status.set(
                f"Clipboard error: {error}"
            )

    # -----------------------------------------------------
    # CLEAR RESULTS
    # -----------------------------------------------------

    def clear_results(self):

        if self.is_analyzing:
            return

        self.show_text("")

        self.status.set("Results cleared.")

    # -----------------------------------------------------
    # CLOSE APPLICATION
    # -----------------------------------------------------

    def close_app(self):

        if self.is_closing:
            return

        self.is_closing = True

        try:
            keyboard.unhook_all()
        except Exception:
            pass

        self.root.destroy()


# =========================================================
# 4. START APPLICATION
# =========================================================

if __name__ == "__main__":

    print("[1] Starting LevelUp AI Assistant...", flush=True)

    try:

        root = tk.Tk()

        print("[2] Tkinter initialized.", flush=True)

        app = LevelUpAssistant(root)

        print("[3] Application initialized.", flush=True)

        root.mainloop()

        print("[4] Application closed.", flush=True)

    except Exception:

        print("\nAPPLICATION ERROR:", flush=True)

        traceback.print_exc()

        input("\nPress Enter to exit...")
