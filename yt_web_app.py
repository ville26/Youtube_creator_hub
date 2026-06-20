import streamlit as st
from openai import OpenAI
import os

# 1. Setup af appen
LOGO_FIL = "logo.png"
fane_ikon = LOGO_FIL if os.path.exists(LOGO_FIL) else "🎬"

st.set_page_config(
    page_title="YouTube Creator Hub", 
    page_icon=fane_ikon, 
    layout="wide"
)

# This pulls the key from a hidden settings file instead of hardcoding it
GROQ_API_KEY = st.secrets["GROQ_API_KEY"]
client = OpenAI(base_url="https://api.groq.com/openai/v1", api_key=GROQ_API_KEY)

# 2. Oversættelser og sprog
sprog = st.radio("🌐 Sprog / Language", ["Dansk 🇩🇰", "English 🇬🇧"], horizontal=True)

if sprog == "Dansk 🇩🇰":
    titel = "YouTube Creator Hub"
    undertitel = "Det ultimative værktøj til at strukturere dine videoer, visuelle effekter og manuskripter."
    label_emne, label_stil = "Hvad skal videoen handle om?", "Stilart"
    label_kategori, label_tid = "Kategori/Genre", "Forventet længde"
    knap_tekst, vent_tekst = "⚡ Generer Video-Strategi", "Arbejder på dit visuelle storyboard..."
    tab_navne = ["🏷️ Titler", "🖼️ Thumbnail", "⏳ Tidslinje", "📝 Beskrivelse", "🚪 Outro"]
    system_prompt = "Du er en professionel YouTube-producer. Du svarer altid på dansk."
else:
    titel = "YouTube Creator Hub"
    undertitel = "The ultimate tool for structuring your videos, visuals, and scripts."
    label_emne, label_stil = "What is the video about?", "Style"
    label_kategori, label_tid = "Category", "Expected duration"
    knap_tekst, vent_tekst = "⚡ Generate Video Strategy", "Working on your visual storyboard..."
    tab_navne = ["🏷️ Titles", "🖼️ Thumbnail", "⏳ Timeline", "📝 Description", "🚪 Outro"]
    system_prompt = "You are a professional YouTube producer. You ALWAYS answer in English."

# 3. Visuel overskrift
if os.path.exists(LOGO_FIL):
    col_logo, col_titel = st.columns([0.05, 0.95])
    with col_logo:
        st.image(LOGO_FIL, width=65)
    with col_titel:
        st.markdown(f"<h1 style='margin: 0; padding-top: 5px; line-height: 1;'>{titel}</h1>", unsafe_allow_html=True)
else:
    st.title(f"🎬 {titel}")

st.write(undertitel)
st.markdown("---")

# 4. Kontrolpanel (Input felter)
with st.container(border=True):
    col1, col2 = st.columns(2)
    with col1:
        video_emne = st.text_input(label_emne, placeholder="Indtast emne her...")
        video_stil = st.selectbox(label_stil, ["Forklarende / Educational", "Underholdning / Challenge", "Vlog", "Dokumentar"])
    with col2:
        video_laengde = st.select_slider(label_tid, ["1-3 min", "5-10 min", "10-20 min", "20+ min"])
        video_kategori = st.selectbox(label_kategori, ["Gaming 🎮", "Tech 💻", "Fitness 💪", "Business 📈", "Mad 🍳", "Rejser ✈️", "Andet ✨"])

st.markdown("<br>", unsafe_allow_html=True)

# 5. Logik og generering
if st.button(knap_tekst, use_container_width=True):
    if not video_emne:
        st.warning("Indtast venligst et emne først!")
    else:
        with st.spinner(vent_tekst):
            # Vi bygger den avancerede prompt baseret på valgt sprog
            if sprog == "Dansk 🇩🇰":
                ai_instruktion = f"""
                Lav en komplet YouTube-videoplan for 'YouTube Creator Hub' baseret på:
                - Emne: {video_emne}
                - Stil: {video_stil}
                - Længde: {video_laengde}
                - Kategori: {video_kategori}

                Du SKAL opdele dit svar præcist med disse tags:

                [SEKTION_TITEL]
                Giv 3 vilde og klikbare titler.

                [SEKTION_THUMBNAIL]
                Giv en detaljeret beskrivelse af thumbnail-designet.

                [SEKTION_TIDSLINJE]
                Lav en kronologisk tidslinje med ca. tidsstempler. Format:
                ⏱️ **[TID]**
                - 👁️ **Visuelt:** [Hvad sker der på skærmen?]
                - 🗣️ **Tale/Manus:** '[Hvad siges der?]'
                -------------------------------------

                [SEKTION_BESKRIVELSE]
                Skriv en SEO-beskrivelse.

                [SEKTION_OUTRO]
                ⏱️ **Sidste 15-30 sekunder**
                - 👁️ **Visuelt:** [End screen info]
                - 🗣️ **Tale/Manus:** '[Call to action]'
                """
            else:
                ai_instruktion = f"""
                Create a complete YouTube video plan for 'YouTube Creator Hub' based on:
                - Topic: {video_emne}
                - Style: {video_stil}
                - Length: {video_laengde}
                - Category: {video_kategori}

                You MUST split your response using these exact tags:

                [SEKTION_TITEL]
                Give 3 wild and clickable titles.

                [SEKTION_THUMBNAIL]
                Give a detailed description of the thumbnail design.

                [SEKTION_TIDSLINJE]
                Create a timeline with timestamps. Format:
                ⏱️ **[TIME]**
                - 👁️ **Visuals:** [What happens on screen?]
                - 🗣️ **Audio/Script:** '[What is said?]'
                -------------------------------------

                [SEKTION_BESKRIVELSE]
                Write an SEO description.

                [SEKTION_OUTRO]
                ⏱️ **Last 15-30 seconds**
                - 👁️ **Visuals:** [End screen visuals]
                - 🗣️ **Audio/Script:** '[Call to action]'
                """

            try:
                response = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[
                        {"role": "system", "content": system_prompt}, # Bruger nu det korrekte sprog-system
                        {"role": "user", "content": ai_instruktion}
                    ],
                    temperature=0.5
                )
                
                output = response.choices[0].message.content
                
                t_del = output.split("[SEKTION_TITEL]")[-1].split("[SEKTION_THUMBNAIL]")[0].strip()
                th_del = output.split("[SEKTION_THUMBNAIL]")[-1].split("[SEKTION_TIDSLINJE]")[0].strip()
                ti_del = output.split("[SEKTION_TIDSLINJE]")[-1].split("[SEKTION_BESKRIVELSE]")[0].strip()
                b_del = output.split("[SEKTION_BESKRIVELSE]")[-1].split("[SEKTION_OUTRO]")[0].strip()
                o_del = output.split("[SEKTION_OUTRO]")[-1].strip()
                
                st.markdown("### 🚀" + (" Din Video Strategi" if sprog == "Dansk 🇩🇰" else " Your Video Strategy"))
                with st.container(border=True):
                    tabs = st.tabs(tab_navne)
                    with tabs[0]: st.info(t_del)
                    with tabs[1]: st.info(th_del)
                    with tabs[2]: st.warning(ti_del)
                    with tabs[3]: st.success(b_del)
                    with tabs[4]: st.error(o_del)
                    
            except Exception as e:
                st.error(f"Der opstod en fejl: {e}")