from catalog.models import Movie


def site_context(request):
    return {
        "site_name": "КиноОтзыв",
        "movies_count": Movie.objects.count(),
    }
