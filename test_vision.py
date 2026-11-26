from PIL import Image, ImageDraw
from dotenv import load_dotenv
from google import genai
from google.genai import types
import os

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

model = os.getenv("GEMINI_MODEL")

# Create a test image
image = Image.new("RGB", (900, 350), "white")
draw = ImageDraw.Draw(image)

draw.text(
    (30, 40),
    "Discord Test Conversation",
    fill="black"
)

draw.text(
    (30, 120),
    "Player A: Who is the king of NU World?",
    fill="black"
)

draw.text(
    (30, 190),
    "Player B: I think nobody has claimed the crown yet.",
    fill="black"
)

image.save("test_discord.png")

with open("test_discord.png", "rb") as f:
    image_bytes = f.read()

response = client.models.generate_content(
    model=model,
    contents=[
        "Read the text in this image and summarize the conversation.",
        types.Part.from_bytes(
            data=image_bytes,
            mime_type="image/png"
        )
    ]
)

print("\n=== GEMINI RESPONSE ===\n")
print(response.text)
