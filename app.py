import streamlit as st
import requests

# ---------------- PAGE SETTINGS ----------------
st.set_page_config(
    page_title="Language Translator",
    page_icon="🌍",
    layout="centered"
)

# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #eef2ff, #f8fafc);
}

.main .block-container {
    max-width: 950px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

.hero {
    text-align: center;
    padding: 28px 15px;
    background: linear-gradient(120deg, #4338ca, #2563eb);
    border-radius: 18px;
    color: white;
    margin-bottom: 25px;
}

.hero h1 {
    color: white;
    font-size: 34px;
}

.hero p {
    color: #e0e7ff;
    font-size: 16px;
}

div.stButton > button {
    border-radius: 10px;
    font-weight: 600;
    min-height: 43px;
}

textarea {
    border-radius: 12px !important;
}

.footer {
    text-align: center;
    color: #64748b;
    font-size: 13px;
    padding-top: 25px;
}
</style>
""", unsafe_allow_html=True)


# ---------------- SUPPORTED LANGUAGES ----------------
languages = {
    "English": "en",
    "Tamil": "ta",
    "Hindi": "hi",
    "Telugu": "te",
    "Malayalam": "ml",
    "Kannada": "kn",
    "French": "fr",
    "German": "de",
    "Spanish": "es",
    "Japanese": "ja",
    "Arabic": "ar",
    "Italian": "it",
    "Portuguese": "pt",
    "Russian": "ru"
}


# ---------------- TRANSLATION FUNCTION ----------------
def translate_text(text, source, target):

    url = "https://api.mymemory.translated.net/get"

    # Trim extra spaces without changing capitalization
    clean_text = text.strip()

    params = {
        "q": clean_text,
        "langpair": f"{source}|{target}",
        "mt": "1"
    }

    response = requests.get(
        url,
        params=params,
        timeout=20
    )

    response.raise_for_status()

    data = response.json()

    if data.get("responseStatus") != 200:
        raise ValueError(
            data.get("responseDetails", "Translation failed.")
        )

    if data.get("quotaFinished"):
        raise ValueError(
            "Daily translation quota has been reached."
        )

    translated_text = data.get(
        "responseData", {}
    ).get("translatedText", "")

    # Prefer Tamil-script translation matches
    if target == "ta":

        matches = data.get("matches", [])

        tamil_matches = []

        for match in matches:

            candidate = match.get("translation", "")

            if candidate and any(
                "\u0B80" <= char <= "\u0BFF"
                for char in candidate
            ):
                tamil_matches.append(candidate)

        if tamil_matches:
            translated_text = tamil_matches[0]

    if not translated_text:
        raise ValueError("No translation was returned.")

    return translated_text


# ---------------- HEADER ----------------
st.markdown("""
<div class="hero">
    <h1>🌍 Language Translator</h1>
    <p>Break language barriers with simple and fast translation.</p>
</div>
""", unsafe_allow_html=True)


# ---------------- LANGUAGE SELECTION ----------------
st.subheader("🌐 Select Languages")

col1, col2, col3 = st.columns([5, 1, 5])

with col1:
    source_name = st.selectbox(
        "From",
        list(languages.keys()),
        index=0,
        key="source"
    )

with col3:
    target_name = st.selectbox(
        "To",
        list(languages.keys()),
        index=1,
        key="target"
    )

with col2:
    st.write("")
    st.write("")

    if st.button("⇄", help="Swap languages"):
        st.session_state.source, st.session_state.target = (
            st.session_state.target,
            st.session_state.source
        )
        st.rerun()


# ---------------- TEXT INPUT ----------------
st.subheader("✍️ Enter Your Text")

input_text = st.text_area(
    "Source Text",
    placeholder="Type or paste your text here...",
    height=160,
    max_chars=500,
    label_visibility="collapsed",
    key="input_text"
)

st.caption(f"Characters: {len(input_text)} / 500")


# ---------------- ACTION BUTTONS ----------------
button1, button2 = st.columns(2)

with button1:
    translate_clicked = st.button(
        "🌐 Translate Now",
        type="primary",
        use_container_width=True
    )

with button2:
    clear_clicked = st.button(
        "🗑️ Clear Text",
        use_container_width=True
    )


if clear_clicked:
    st.session_state.input_text = ""
    st.session_state.pop("translation_result", None)
    st.rerun()


# ---------------- TRANSLATION PROCESS ----------------
if translate_clicked:

    if not input_text.strip():

        st.warning("Please enter some text.")

    elif source_name == target_name:

        st.warning("Please select two different languages.")

    elif len(input_text.encode("utf-8")) > 500:

        st.warning("Text exceeds the 500-byte API limit.")

    else:

        try:
            with st.spinner("Translating your text..."):

                result = translate_text(
                    input_text,
                    languages[source_name],
                    languages[target_name]
                )

            st.session_state.translation_result = result

            st.success("Translation completed successfully!")

        except requests.exceptions.Timeout:

            st.error("Translation service timed out.")

        except requests.exceptions.ConnectionError:

            st.error("Connection failed. Check your internet.")

        except requests.exceptions.HTTPError as error:

            st.error(f"HTTP error: {error}")

        except ValueError as error:

            st.error(str(error))

        except requests.exceptions.RequestException as error:

            st.error(f"Request failed: {error}")


# ---------------- TRANSLATION RESULT ----------------
if st.session_state.get("translation_result"):

    st.markdown("---")

    st.subheader("📄 Translation Result")

    result = st.session_state.translation_result

    st.text_area(
        "Translated Text",
        value=result,
        height=160,
        disabled=True
    )

    st.code(result, language=None)

    st.caption("Use the copy icon on the code block to copy the result.")


# ---------------- SUPPORTED LANGUAGES ----------------
with st.expander("🌍 View Supported Languages"):

    st.write(", ".join(languages.keys()))


# ---------------- FOOTER ----------------
st.markdown("""
<div class="footer">
    <p>🌍 Language Translation Tool</p>
    <p>Developed by Madhesh B | CodeAlpha AI Internship</p>
    <p>Powered by MyMemory Translation API</p>
</div>
""", unsafe_allow_html=True)