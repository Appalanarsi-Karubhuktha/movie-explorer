import streamlit as st
import requests


API_URL = "http://127.0.0.1:8000"


st.set_page_config(
    page_title="Movie Explorer",
    page_icon="🎬",
    layout="wide"
)

st.title("🎬 Movie Explorer")
st.write("Explore, search, filter and manage movies using FastAPI.")



def check_response(response):
    """Handle API response errors safely."""

    if response.status_code == 200:
        return True

    if response.status_code == 201:
        return True

    try:
        error = response.json()
        st.error(error)
    except:
        st.error(
            f"API Error: {response.status_code} - {response.text}"
        )

    return False


st.sidebar.title("🎬 Movie Explorer")

menu = st.sidebar.radio(
    "Choose an option",
    [
        "🏠 Home",
        "🎞️ All Movies",
        "🔍 Search / Filter",
        "➕ Add Movie",
        "✏️ Update Movie",
        "🗑️ Delete Movie"
    ]
)


# =========================================================
# HOME
# =========================================================

if menu == "🏠 Home":

    st.header("🏠 Welcome to Movie Explorer")

    st.write(
        "This application uses:"
    )

    col1, col2 = st.columns(2)

    with col1:
        st.info("🐍 Python + FastAPI\n\nBackend API")

    with col2:
        st.success("🎨 Streamlit\n\nFrontend UI")

    st.divider()

    try:

        response = requests.get(
            f"{API_URL}/",
            timeout=5
        )

        if response.status_code == 200:

            data = response.json()

            st.success("✅ FastAPI backend is connected!")

            st.metric(
                "Total Movies",
                data.get("total_movies", 0)
            )

        else:
            st.error("FastAPI is not responding correctly.")

    except requests.exceptions.RequestException:

        st.error(
            "❌ Cannot connect to FastAPI.\n\n"
            "Start the backend using:\n\n"
            "`python -m uvicorn main:app --reload`"
        )


elif menu == "🎞️ All Movies":

    st.header("🎞️ All Movies")

    try:

        response = requests.get(
            f"{API_URL}/movies",
            timeout=5
        )

        if check_response(response):

            movies = response.json()

            if len(movies) == 0:

                st.warning("No movies available.")

            else:

                st.success(
                    f"{len(movies)} movies found."
                )

                for movie in movies:

                    with st.container(border=True):

                        col1, col2, col3, col4, col5 = st.columns(
                            [1, 3, 2, 2, 1]
                        )

                        with col1:
                            st.write(
                                f"**ID:** {movie['id']}"
                            )

                        with col2:
                            st.write(
                                f"### 🎬 {movie['movie_name']}"
                            )

                        with col3:
                            st.write(
                                f"Genre: {movie['genre']}"
                            )

                        with col4:
                            st.write(
                                f"Language: {movie['language']}"
                            )

                        with col5:
                            st.write(
                                f"⭐ {movie['rating']}"
                            )

    except requests.exceptions.RequestException:

        st.error(
            "❌ Cannot connect to FastAPI."
        )

elif menu == "🔍 Search / Filter":

    st.header("🔍 Search / Filter Movies")

    st.write(
        "Filter movies using genre, language and minimum rating."
    )

    try:

        response = requests.get(
            f"{API_URL}/movies",
            timeout=5
        )

        if response.status_code != 200:

            st.error("Unable to load movies.")
            st.stop()

        movies = response.json()

    except requests.exceptions.RequestException:

        st.error(
            "❌ Cannot connect to FastAPI.\n\n"
            "Start FastAPI first."
        )

        st.stop()

    genres = sorted(
        set(
            movie["genre"]
            for movie in movies
        )
    )

    languages = sorted(
        set(
            movie["language"]
            for movie in movies
        )
    )

    col1, col2 = st.columns(2)

    with col1:

        genre = st.selectbox(
            "Genre",
            ["All"] + genres
        )

    with col2:

        language = st.selectbox(
            "Language",
            ["All"] + languages
        )

    min_rating = st.slider(
        "Minimum Rating",
        min_value=1,
        max_value=10,
        value=1,
        step=1
    )


    st.write(
        f"Selected minimum rating: **{min_rating}**"
    )



    if st.button(
        "🔍 Search",
        type="primary"
    ):

        params = {}

        # Only send genre if user selected one
        if genre != "All":
            params["genre"] = genre

        # Only send language if user selected one
        if language != "All":
            params["language"] = language

        # Send rating
        params["rating"] = min_rating


        try:

            response = requests.get(
                f"{API_URL}/movies/filter",
                params=params,
                timeout=5
            )


            if response.status_code == 200:

                result = response.json()


                if len(result) == 0:

                    st.warning(
                        "No movies found for the selected filters."
                    )

                else:

                    st.success(
                        f"{len(result)} movie(s) found."
                    )


                    for movie in result:

                        with st.container(border=True):

                            col1, col2, col3, col4, col5 = st.columns(
                                [1, 3, 2, 2, 1]
                            )

                            with col1:
                                st.write(
                                    f"**ID:** {movie['id']}"
                                )

                            with col2:
                                st.write(
                                    f"### 🎬 {movie['movie_name']}"
                                )

                            with col3:
                                st.write(
                                    movie["genre"]
                                )

                            with col4:
                                st.write(
                                    movie["language"]
                                )

                            with col5:
                                st.write(
                                    f"⭐ {movie['rating']}"
                                )

            else:

                try:
                    st.error(response.json())
                except:
                    st.error(response.text)


        except requests.exceptions.RequestException:

            st.error(
                "❌ Search failed. "
                "Make sure FastAPI is running."
            )


elif menu == "➕ Add Movie":

    st.header("➕ Add Movie")

    movie_name = st.text_input(
        "Movie Name"
    )

    genre = st.text_input(
        "Genre"
    )

    language = st.text_input(
        "Language"
    )

    rating = st.number_input(
        "Rating",
        min_value=1,
        max_value=10,
        value=8,
        step=1
    )


    if st.button(
        "➕ Add Movie",
        type="primary"
    ):

        if not movie_name.strip():

            st.warning(
                "Please enter movie name."
            )

        elif not genre.strip():

            st.warning(
                "Please enter genre."
            )

        elif not language.strip():

            st.warning(
                "Please enter language."
            )

        else:

            movie_data = {

                "movie_name": movie_name,

                "genre": genre,

                "language": language,

                "rating": rating

            }


            try:

                response = requests.post(
                    f"{API_URL}/movies",
                    json=movie_data,
                    timeout=5
                )


                if response.status_code == 200:

                    data = response.json()

                    st.success(
                        "✅ Movie added successfully!"
                    )

                    st.json(
                        data["movie"]
                    )

                else:

                    try:
                        st.error(
                            response.json()
                        )
                    except:
                        st.error(
                            response.text
                        )


            except requests.exceptions.RequestException:

                st.error(
                    "❌ Cannot connect to FastAPI."
                )


# =========================================================
# UPDATE MOVIE
# =========================================================

elif menu == "✏️ Update Movie":

    st.header("✏️ Update Movie")


    movie_id = st.number_input(
        "Movie ID",
        min_value=1,
        step=1,
        value=1
    )


    movie_name = st.text_input(
        "New Movie Name"
    )

    genre = st.text_input(
        "New Genre"
    )

    language = st.text_input(
        "New Language"
    )

    rating = st.number_input(
        "New Rating",
        min_value=1,
        max_value=10,
        value=8,
        step=1
    )


    if st.button(
        "✏️ Update Movie",
        type="primary"
    ):


        movie_data = {

            "movie_name": movie_name,

            "genre": genre,

            "language": language,

            "rating": rating

        }


        try:

            response = requests.put(
                f"{API_URL}/movies/{movie_id}",
                json=movie_data,
                timeout=5
            )


            if response.status_code == 200:

                data = response.json()

                st.success(
                    "✅ Movie updated successfully!"
                )

                st.json(
                    data["movie"]
                )

            else:

                try:
                    st.error(
                        response.json()
                    )
                except:
                    st.error(
                        response.text
                    )


        except requests.exceptions.RequestException:

            st.error(
                "❌ Cannot connect to FastAPI."
            )
elif menu == "🗑️ Delete Movie":

    st.header("🗑️ Delete Movie")


    movie_id = st.number_input(
        "Movie ID to delete",
        min_value=1,
        step=1,
        value=1
    )


    st.warning(
        f"You are going to delete movie ID {movie_id}."
    )


    if st.button(
        "🗑️ Delete Movie",
        type="primary"
    ):


        try:

            response = requests.delete(
                f"{API_URL}/movies/{movie_id}",
                timeout=5
            )


            if response.status_code == 200:

                data = response.json()

                st.success(
                    "✅ Movie deleted successfully!"
                )

                st.write(
                    "Deleted movie:"
                )

                st.json(
                    data["movie"]
                )

            else:

                try:
                    st.error(
                        response.json()
                    )
                except:
                    st.error(
                        response.text
                    )
        except requests.exceptions.RequestException:

            st.error(
                "❌ Cannot connect to FastAPI."
            )
st.sidebar.divider()

st.sidebar.caption(
    "Movie Explorer | FastAPI + Streamlit"
)
