import streamlit as st
import requests, io
from PIL import Image

st.set_page_config(page_title="Animal AI", page_icon="🐾")
st.title("🐾 Animal Interpreter AI")
st.write("Photo, sound, and info interpreter. Works even when free AI is down.")
st.caption("👨‍💻 Created by Mr.programmer256 🇺🇬")

ANIMALS = {
 "man": ("Human","Homo sapiens","Speech / Talk","Talking, laughing, warning","Everywhere","Omnivore","Depends 😅","Humans are animals too!"),
 "human": ("Human","Homo sapiens","Speech","Talking","Everywhere","Omnivore","Depends","Brain is most powerful"),
 "dog": ("Dog","Canis familiaris","Bark / Woof","Alert, excitement, warning","Homes, villages","Meat, bones","Low if friendly","Nose 100,000x stronger than human"),
 "cat": ("Cat","Felis catus","Meow / Purr","Meow=talk to humans, Purr=happy","Homes","Meat, rats","Very low","Sleeps 12-16 hours"),
 "lion": ("Lion","Panthera leo","Roar","Territory, heard 8km","Savanna, Queen Elizabeth NP","Meat, antelope","Very high","King of jungle, lives in pride"),
 "goat": ("Goat","Capra hircus","Bleat / Maa","Hungry, calling mother, scared","Farms, villages","Grass, leaves","Very low","Eyes see 320 degrees"),
 "cow": ("Cow","Bos taurus","Moo","Calling calf, hungry","Farms","Grass","Low, horns can injure","Has 4 stomachs"),
 "chicken": ("Chicken","Gallus gallus","Cluck","Found food, laid egg, warning","Homes, farms","Seeds, insects","Very low","Can remember 100 faces"),
 "elephant": ("Elephant","Loxodonta africana","Trumpet / Rumble","Talking through ground","Savanna, Murchison Falls","Grass, trees","High if angry","Biggest land animal"),
 "gorilla": ("Gorilla","Gorilla beringei","Grunt / Chest beat","Warning, dominance","Bwindi Forest Uganda","Leaves, fruit","High if threatened","Shares 98% DNA with human"),
 "hippo": ("Hippo","Hippopotamus amphibius","Grunt / Bellow","Territory in water","Lakes, rivers Uganda","Grass at night","Very high, most dangerous","Cannot swim, walks underwater"),
 "shoebill": ("Shoebill","Balaeniceps rex","Bill clatter","Greeting, warning","Mabamba Swamp Uganda","Lungfish, frogs","Low","Uganda famous rare bird, 1.5m tall"),
 "crested crane": ("Grey Crowned Crane","Balearica regulorum","Trumpet honk","Mating dance call","Wetlands Uganda","Seeds, insects, frogs","Low","Uganda national bird"),
 "monkey": ("Monkey","Cercopithecus","Chatter / Scream","Warning, social talk","Forests","Fruit, leaves","Medium, can bite","Use tails for balance"),
 "snake": ("Snake","Serpentes","Hiss","Warning, stay away","Grass, forest","Rats, frogs","High if venomous","Smells with tongue"),
 "bird": ("Bird","Aves","Chirp / Tweet","Singing, mating, warning","Trees everywhere","Seeds, insects","Very low","Bones are hollow to fly"),
}

def wiki(name):
    try:
        r=requests.get(f"https://en.wikipedia.org/api/rest_v1/page/summary/{requests.utils.quote(name)}",timeout=15,headers={"User-Agent":"AnimalAI"})
        d=r.json()
        return d.get("extract",""), d.get("thumbnail",{}).get("source","")
    except:
        return "",""

def show_animal(key):
    name,sci,sound,meaning,habitat,diet,danger,fact=ANIMALS[key]
    st.success(f"🐾 {name}")
    st.markdown(f"""
**Scientific Name:** {sci}  
**Sound It Makes:** {sound}  
**What Sound Means:** {meaning}  
**Habitat:** {habitat}  
**Diet:** {diet}  
**Danger To Humans:** {danger}  
**Fun Fact:** {fact}
""")
    text,img=wiki(name)
    if img: st.image(img,width=300)
    if text: st.write(text)
    st.components.v1.html(f"<button onclick=\"speechSynthesis.speak(new SpeechSynthesisUtterance('{name}. Sound {sound}. {meaning}'))\" style='padding:12px;background:#22c55e;border:0;border-radius:10px;font-weight:bold'>🔊 Hear It</button>",height=55)

def identify_photo(image):
    # Free Hugging Face vision, no key
    buf=io.BytesIO(); image.thumbnail((512,512)); image.save(buf,format="JPEG")
    try:
        r=requests.post("https://api-inference.huggingface.co/models/google/vit-base-patch16-224",
            data=buf.getvalue(),timeout=60)
        data=r.json()
        if isinstance(data,list) and data:
            return data[0]["label"], data[0]["score"]*100
    except Exception as e:
        pass
    return None,0

tab1,tab2,tab3=st.tabs(["📷 Photo","🔤 Type Animal","🎤 Sound"])

with tab1:
    photo=st.camera_input("Take animal photo")
    upload=st.file_uploader("Or upload",type=["jpg","png","jpeg"])
    f=photo or upload
    if f:
        img=Image.open(f).convert("RGB"); st.image(img,use_container_width=True)
        if st.button("🤖 Identify",type="primary"):
            with st.spinner("Identifying... first time can take 30s"):
                label,conf=identify_photo(img)
                if label:
                    st.write(f"AI guess: **{label}** ({conf:.1f}%)")
                    found=[k for k in ANIMALS if k in label.lower()]
                    if found: show_animal(found[0])
                    else:
                        text,im=wiki(label.split(",")[0])
                        if im: st.image(im,width=300)
                        st.write(text or "Try Type Animal tab for full interpretation")
                else:
                    st.warning("Vision AI busy. Use Type Animal tab below, that always works.")

with tab2:
    name=st.text_input("Type animal name",placeholder="Man, Dog, Lion, Shoebill...")
    st.write("Quick pick:", ", ".join(sorted(ANIMALS.keys())))
    if st.button("Get Info",type="primary") and name:
        key=name.lower().strip()
        if key in ANIMALS: show_animal(key)
        else:
            text,img=wiki(name)
            if img: st.image(img,width=300)
            st.write(text or "Not found. Try dog, lion, goat, gorilla, shoebill")

with tab3:
    audio=st.audio_input("Record animal sound")
    if audio:
        st.audio(audio)
        st.info("Listen and match: Bark=Dog alert, Meow=Cat, Maa=Goat hungry, Moo=Cow, Cluck=Chicken, Roar=Lion danger, Chirp=Bird")
        pick=st.selectbox("Which sound did you hear?",list(ANIMALS.keys()))
        if st.button("Interpret Sound"): show_animal(pick)
