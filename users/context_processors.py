def navigation_context(request):
    """Признак менеджера отзывов для навигации."""
    user = request.user
    return {
        "is_manager": user.is_authenticated and user.has_perm(
            "reviews.change_review",
        ),
    }
