from fastapi import FastAPI, Body, Query, Path, HTTPException

app = FastAPI(
    title="Movie Explorer API",
    description="Backend API for Movie Explorer",
    version="1.0"
)

movies = [
    {
        "id": 1,
        "movie_name": "Inception",
        "genre": "Sci-Fi",
        "language": "English",
        "rating": 9
    },
    {
        "id": 2,
        "movie_name": "RRR",
        "genre": "Action",
        "language": "Telugu",
        "rating": 8
    },
    {
        "id": 3,
        "movie_name": "Baahubali",
        "genre": "Action",
        "language": "Telugu",
        "rating": 9
    },
    {
        "id": 4,
        "movie_name": "Pushpa",
        "genre": "Action",
        "language": "Telugu",
        "rating": 8
    },
    {
        "id": 5,
        "movie_name": "Interstellar",
        "genre": "Sci-Fi",
        "language": "English",
        "rating": 9
    },
    {
        "id": 6,
        "movie_name": "3 Idiots",
        "genre": "Comedy",
        "language": "Hindi",
        "rating": 9
    }
]

@app.get("/")
def home():
    return {
        "message": "Movie Explorer API is running",
        "total_movies": len(movies)
    }

@app.get("/movies")
def get_movies():
    return movies

@app.get("/movies/filter")
def filter_movies(
    genre: str | None = Query(default=None),
    language: str | None = Query(default=None),
    rating: int | None = Query(default=None, ge=1, le=10)
):

    result = movies.copy()

    # Filter by genre
    if genre:
        result = [
            movie for movie in result
            if movie["genre"].lower() == genre.lower()
        ]

    # Filter by language
    if language:
        result = [
            movie for movie in result
            if movie["language"].lower() == language.lower()
        ]

    # Filter by minimum rating
    if rating is not None:
        result = [
            movie for movie in result
            if movie["rating"] >= rating
        ]

    return result


@app.get("/movies/{movie_id}")
def get_movie(
    movie_id: int = Path(..., description="Movie ID")
):

    for movie in movies:
        if movie["id"] == movie_id:
            return movie

    raise HTTPException(
        status_code=404,
        detail="Movie not found"
    )


@app.post("/movies")
def add_movie(
    movie: dict = Body(...)
):

    # Basic validation
    required_fields = [
        "movie_name",
        "genre",
        "language",
        "rating"
    ]

    for field in required_fields:
        if field not in movie:
            raise HTTPException(
                status_code=400,
                detail=f"{field} is required"
            )

    # Generate new ID
    if len(movies) == 0:
        new_id = 1
    else:
        new_id = max(movie["id"] for movie in movies) + 1

    new_movie = {
        "id": new_id,
        "movie_name": movie["movie_name"],
        "genre": movie["genre"],
        "language": movie["language"],
        "rating": movie["rating"]
    }

    movies.append(new_movie)

    return {
        "message": "Movie added successfully",
        "movie": new_movie
    }


@app.put("/movies/{movie_id}")
def update_movie(
    movie_id: int,
    movie: dict = Body(...)
):

    for index, existing_movie in enumerate(movies):

        if existing_movie["id"] == movie_id:

            updated_movie = {
                "id": movie_id,
                "movie_name": movie.get(
                    "movie_name",
                    existing_movie["movie_name"]
                ),
                "genre": movie.get(
                    "genre",
                    existing_movie["genre"]
                ),
                "language": movie.get(
                    "language",
                    existing_movie["language"]
                ),
                "rating": movie.get(
                    "rating",
                    existing_movie["rating"]
                )
            }

            movies[index] = updated_movie

            return {
                "message": "Movie updated successfully",
                "movie": updated_movie
            }

    raise HTTPException(
        status_code=404,
        detail="Movie not found"
    )


# =========================================================
# DELETE MOVIE
# =========================================================

@app.delete("/movies/{movie_id}")
def delete_movie(
    movie_id: int = Path(..., description="Movie ID")
):

    for index, movie in enumerate(movies):

        if movie["id"] == movie_id:

            deleted_movie = movies.pop(index)

            return {
                "message": "Movie deleted successfully",
                "movie": deleted_movie
            }

    raise HTTPException(
        status_code=404,
        detail="Movie not found"
    )
