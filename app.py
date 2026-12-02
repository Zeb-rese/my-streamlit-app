import streamlit as st
import pandas as pd
from google import genai
from google.genai import types
import json

API_KEY = "AQ.Ab8RN6LeyZx6_M087KN80dne1F6jhaJ5k4cLVa194tQKq_0TQw"
client = genai.Client(api_key=API_KEY)

MODEL = "gemini-3.5-flash-lite"


def recommend_songs(word, x, y, hidden_gem=False):
    if hidden_gem:

        prompt = f"""
        You are an expert music curator specializing in
        underground, obscure, and lesser-known music.

        The user will provide a word, phrase, or sentence:
        "{word}"

        Interpret the input as a theme, mood, atmosphere,
        emotion, concept, or situation.

        Find {x} songs from each of these genres:
        {y}

        SPECIAL INSTRUCTIONS:
        - Prioritize obscure, underground, underrated,
        and lesser-known songs.
        - Explore independent artists, underground scenes,
        experimental music, and lesser-known releases.
        - Avoid mainstream hits, chart-topping songs,
        and overly obvious recommendations.
        - Do not simply recommend songs with titles
        containing the user's input.
        - Choose songs that genuinely capture the mood,
        atmosphere, or meaning of the user's input.
        - Consider lyrics, instrumentation, production,
        and overall emotional atmosphere.
        - Prioritize musical quality and relevance over
        obscurity alone.
        - Avoid repeating songs.

        Return valid JSON containing a list of objects.
        Each object must have:
        genre, song, artist, release_year, fun_fact.

        The fun_fact field should contain a brief, interesting
        fact about the song, preferably 1-2 sentences.

        Only provide facts you are reasonably confident are accurate.
        Do not invent recording stories, collaborations, or trivia.

        Do not include additional explanations.
        """

    else:
        prompt = f"""
        You are a music recommendation expert.

        The user will provide a word, phrase, or sentence:
        "{word}"

        Interpret the input as a theme, mood, atmosphere, emotion,
        concept, or situation.

        Find {x} songs for each of the following genres:
        {y}

        IMPORTANT INSTRUCTIONS:
        - Recommend songs that capture the meaning, mood, atmosphere,  or feeling of the user's input.
        - Do NOT simply search for songs whose titles contain the user's exact words.
        - The song title does not need to have any connection to the literal wording of the input.
        - Consider the song's lyrics, instrumentation, production, atmosphere, and overall emotional feeling.
        - Prioritize songs that genuinely fit the theme rather than songs that merely share similar words.
        - Each recommendation must belong to its specified genre.
        - Avoid repeating songs.
        - Imagine the user is creating a playlist based on the feeling of the input, not searching for songs about the literal words themselves.

        Return valid JSON containing a list of objects.
        Each object must have:
        genre, song, artist, release_year, fun_fact.

        The fun_fact field should contain a brief, interesting
        fact about the song, preferably 1-2 sentences.

        Only provide facts you are reasonably confident are accurate.
        Do not invent recording stories, collaborations, or trivia.

        Do not include any additional explanations.
        """

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.7,
            response_mime_type="application/json"
        )
    )

    data = response.text

    data = json.loads(data)

    df = pd.DataFrame(data)

    return df

def reroll_song(word, genre, artist, previous_song, hidden_gem=False):

    prompt = f"""
    You are a music recommendation expert.

    The user's original theme or phrase is: {word}

    Find ONE different song by this exact artist:
    {artist}

    Genre: {genre}

    Previous recommendation: {previous_song}

    Instructions:
    - Recommend another song by the SAME artist.
    - Do not recommend the previous song again.
    - The new song must fit the user's original theme.
    - If Hidden Gem Mode is enabled, prioritize obscure,
    underrated, and lesser-known songs by this artist.
    - Provide an interesting and accurate fun fact
    about the recommended song.
    - Do not invent facts.

    Return valid JSON containing:
    genre, song, artist, release_year, fun_fact.

    Do not include additional explanations.
    """

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.9,
            response_mime_type="application/json"
        )
    )

    data = json.loads(response.text)

    return data


st.set_page_config(
    page_title="Song Recommendation Generator",
    page_icon="🎵",
    layout="wide"
)

col1, col2 = st.columns(2)

with col1:
    hidden_gem = st.checkbox("Hidden Gem Mode(Find more obscure songs!)")

with col2:
    show_fun_facts = st.checkbox(
        "Show Fun Facts",
        value=True
    )


# Dark mode CSS
if hidden_gem:

    st.markdown("""
        <style>

        /* Smooth transitions */
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stHeader"],
        [data-testid="stMain"],
        [data-testid="stWidgetLabel"],
        p, h1, h2, h3, label,
        input, button,
        [data-baseweb="select"] > div,
        [data-testid="stVerticalBlockBorderWrapper"] {

            transition:
                background-color 0.5s ease,
                color 0.5s ease,
                border-color 0.5s ease,
                box-shadow 0.5s ease;
        }

        /* Dark background */
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"] {
            background-color: #101010;
            color: #FFFFFF;
        }

        [data-testid="stHeader"] {
            background-color: #101010;
        }

        /* Input boxes */
        .stTextInput input {
            background-color: #252525;
            color: white;
            border: 1px solid #555555;
        }

        /* Dropdowns */
        div[data-baseweb="select"] > div {
            background-color: #252525;
            color: white;
        }

        /* Buttons */
        .stButton button {
            background-color: #292929;
            color: white;
            border: 1px solid #555555;
            transition: all 0.3s ease;
        }

        .stButton button:hover {
            background-color: #444444;
            border-color: #888888;
            transform: translateY(-2px);
        }

        /* Song cards */
        [data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #1C1C1C;
            border-color: #444444;
            border-radius: 12px;
        }

        /* Fade-in animation */
        @keyframes fadeIn {
            from {
                opacity: 0;
                transform: translateY(8px);
            }

            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        .stApp {
            animation: fadeIn 0.6s ease;
        }

        </style>
    """, unsafe_allow_html=True)


st.title("🎵 Song Recommendation Generator")

st.write(
    "Find songs based on a word, phrase, or sentence."
)

word = st.text_input("Insert word or phrases")



x = st.selectbox(
    "Number of songs per genre",
    options=list(range(1, 6))
)


st.write("Select genres")

genres = [
    "Rock",
    "Pop",
    "Hip-Hop",
    "Jazz",
    "R&B",
    "Electronic",
    "Indie",
    "Metal",
    "Classical",
    "Country"
]

col1, col2 = st.columns(2)

selected_genres = []

for i, genre in enumerate(genres):

    if i % 2 == 0:
        with col1:
            checked = st.checkbox(genre, key=genre)

    else:
        with col2:
            checked = st.checkbox(genre, key=genre)

    if checked:
        selected_genres.append(genre)



if st.button("Generate"):

    if word.strip() == "":
        st.warning("Please enter a word or phrase.")

    elif len(selected_genres) == 0:
        st.warning("Please select at least one genre.")

    else:

        with st.spinner("Searching for songs..."):

            try:

                df = recommend_songs(
                    word,
                    x,
                    selected_genres,
                    hidden_gem
                )

                st.session_state.recommendations = df
                st.session_state.search_word = word
                st.session_state.hidden_gem = hidden_gem
                st.session_state.selected_genres = selected_genres.copy()
                st.session_state.show_fun_facts = show_fun_facts

            except Exception as e:
                st.error(f"An error occurred: {e}")


# -----------------------------
# Display Recommendations
# -----------------------------

if "recommendations" in st.session_state:

    st.subheader("Your Recommendations")

    df = st.session_state.recommendations

    # Use saved genres instead of current checkbox selections
    genres_to_display = st.session_state.selected_genres

    columns = st.columns(len(genres_to_display))

    for i, genre in enumerate(genres_to_display):

        with columns[i]:

            st.subheader(genre)

            genre_songs = df[
                df["genre"].str.lower() == genre.lower()
            ]

            for index, song in genre_songs.iterrows():

                with st.container(border=True):

                    st.markdown(f"**{song['song']}**")

                    st.caption(song["artist"])

                    st.caption(
                        f"Released: {song['release_year']}"
                    )

                    if show_fun_facts:

                        st.divider()

                        st.markdown("💡 **Did you know?**")

                        st.write(song["fun_fact"])

                    # Reroll button
                    if st.button(
                        "🔄 Reroll",
                        key=f"reroll_{index}_{genre}"
                    ):

                        with st.spinner("Finding another song..."):

                            try:

                                new_song = reroll_song(
                                    st.session_state.search_word,
                                    genre,
                                    song["artist"],
                                    song["song"],
                                    st.session_state.hidden_gem
                                )

                                # Update only the selected song
                                for key, value in new_song.items():

                                    st.session_state.recommendations.loc[
                                        index, key
                                    ] = value

                                st.rerun()

                            except Exception as e:

                                st.error(f"Reroll failed: {e}")
