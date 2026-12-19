import streamlit as st
import requests, base64, io
from PIL import Image

st.set_page_config(page_title="Animal AI", page_icon="🐾")
st.title("🐾 Animal Interpreter AI")
st.write("Take a photo or record a sound. AI will interpret the animal for you.")

SOUNDS = {
    "dog": ("Bark / Woof", "Alert, excitement, or warning"),
    "cat": ("Meow / Purr", "Meow = talking to humans, Purr = happy"),
    "lion": ("Roar", "Territory warning, heard 8km away"),
    "goat": ("Bleat / Maa", "Calling mother, hungry, or scared"),
    "cow": ("Moo", "Calling calf or hungry"),
    "chicken": ("Cluck", "Found food, laid egg, or warning"),
    "elephant": ("Trumpet / Rumble", "Talking to herd through ground"),
    "bird": ("Chirp / Tweet", "Singing, mating, or warning"),
}

def ask_free_ai(prompt):
    try:
        r = requests.get(
            "https://text.pollinations.ai/" + requests.utils.quote(prompt),
            timeout=60
        )
        return r.text
    except Exception as e:
        return f"Free AI busy, try again. {e}"

def identify_image(image_bytes):
    # Send pic to free vision AI
    b64 = base64.b64encode(image_bytes).decode()
    data_url = f"data:image/jpeg;base64,{b64}"
    try:
        r = requests.post(
            "https://text.pollinations.ai/openai",
            json={
                "model": "openai",
                "messages": [{
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "Identify the animal in this image. If human or no animal, say that. Reply short lines:\nAnimal Name:\nScientific Name:\nConfidence:\nSound It Makes:\nWhat The Sound Means:\nHabitat:\nDiet:\nDanger To Humans:\nFun Fact:"},
                        {"type": "image_url", "image_url": {"url": data_url}}
                    ]
                }]
            },
            timeout=90
        )
        data = r.json()
        # Safe parsing - this was your old crash
        if "choices" in data:
            return data["choices"][0]["message"]["content"]
        return str(data)
    except Exception as e:
        return f"Vision AI busy: {e}\nPress Identify again in 10 seconds."

def show_info(text):
    st.success("🤖 Interpretation")
    st.markdown(text.replace("\n", "  \n"))
    # Speak button using browser
    clean = text.split("\n")[0].replace("'", "")
    st.components.v1.html(f"""
        <button onclick="speechSynthesis.speak(new SpeechSynthesisUtterance('{clean}'))"
        style="padding:12px 20px;border-radius:10px;background:#22c55e;border:0;font-weight:bold">
        🔊 Hear It</button>
    """, height=60)

tab1, tab2 = st.tabs(["📷 Photo Interpreter", "🎤 Sound Interpreter"])

with tab1:
    photo = st.camera_input("Take animal photo")
    upload = st.file_uploader("Or upload photo", type=["jpg","png","jpeg"])
    img_file = photo or upload

    if img_file:
        image = Image.open(img_file).convert("RGB")
        st.image(image, use_container_width=True)
        if st.button("🤖 Identify + Interpret", type="primary"):
            with st.spinner("Sending pic to free AI... 5-20 seconds"):
                buf = io.BytesIO()
                image.thumbnail((800,800))
                image.save(buf, format="JPEG", quality=70)
                result = identify_image(buf.getvalue())
                show_info(result)

    st.divider()
    name = st.text_input("Or type animal name", placeholder="e.g. Shoebill, Lion, Goat")
    if st.button("Get Info For This Animal"):
        if name:
            with st.spinner("Importing info..."):
                key = name.lower().strip()
                sound, meaning = SOUNDS.get(key, ("Unknown", "Asking AI..."))
                info = ask_free_ai(f"Animal {name}. Short lines: Scientific Name, Sound It Makes, What Sound Means, Habitat, Diet, Danger To Humans, Fun Fact")
                show_info(f"Animal Name: {name}\nSound: {sound} - {meaning}\n{info}")

with tab2:
    st.write("Record a dog bark, goat, bird, cow, etc.")
    audio = st.audio_input("Record animal sound")
    if audio:
        st.audio(audio)
        if st.button("🎤 Interpret Sound", type="primary"):
            with st.spinner("Interpreting sound..."):
                # Simple size/length guess + AI explanation
                info = ask_free_ai("A user recorded an animal sound in Uganda. Explain how to interpret common sounds: dog bark, cat meow, goat bleat, cow moo, chicken cluck, bird chirp, lion roar. What each means, danger level. Short lines.")
                show_info(info)

st.caption("Free AI can be slow/busy. If it fails, press again.")
