def test_review_creation(review):
    """Проверяет создание опубликованного отзыва."""
    assert review.pk is not None
    assert review.publication_date is not None
    assert review.status == "published"
    assert review.rating == 9
    assert review.user.username == "test_user"
    assert review.movie.title == "Интерстеллар"


def test_review_relations(review, user, movie):
    """Проверяет связи отзыва с автором и фильмом."""
    assert review.user == user
    assert review.movie == movie
    assert review.movie_title == movie.title
    assert review.user_name == user.name
