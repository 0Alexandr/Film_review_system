from django import forms
from django.utils import timezone

from catalog.models import Movie
from reviews.models import Review, User


class ReviewFilterForm(forms.Form):
    movie = forms.ModelChoiceField(
        queryset=Movie.objects.order_by("title"),
        required=False,
        label="Фильм",
        empty_label="Все фильмы",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    user = forms.ModelChoiceField(
        queryset=User.objects.order_by("name"),
        required=False,
        label="Автор",
        empty_label="Все авторы",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    recommended = forms.ChoiceField(
        required=False,
        label="Вердикт",
        choices=(
            ("", "Все"),
            ("1", "Рекомендуют"),
            ("0", "Не рекомендуют"),
        ),
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    publication_date = forms.DateField(
        required=False,
        label="Дата публикации",
        widget=forms.DateInput(
            format="%Y-%m-%d",
            attrs={"type": "date", "class": "form-control"},
        ),
    )
    sort = forms.ChoiceField(
        required=False,
        label="Сортировка",
        choices=(
            ("date", "Сначала новые"),
            ("rating", "Сначала высокие оценки"),
        ),
        initial="date",
        widget=forms.Select(attrs={"class": "form-select"}),
    )


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = (
            "movie",
            "user",
            "rating",
            "publication_date",
            "recommended",
            "text",
        )
        labels = {
            "movie": "Фильм",
            "user": "Автор",
            "rating": "Оценка",
            "publication_date": "Дата публикации",
            "recommended": "Рекомендует фильм",
            "text": "Текст отзыва",
        }
        help_texts = {
            "rating": "Целое число от 1 до 10.",
            "publication_date": "Нельзя выбрать прошедшую дату.",
            "text": "Можно оставить пустым и поставить только оценку.",
        }
        widgets = {
            "movie": forms.Select(attrs={"class": "form-select"}),
            "user": forms.Select(attrs={"class": "form-select"}),
            "rating": forms.NumberInput(
                attrs={"class": "form-control", "min": 1, "max": 10},
            ),
            "publication_date": forms.DateInput(
                format="%Y-%m-%d",
                attrs={"type": "date", "class": "form-control"},
            ),
            "recommended": forms.CheckboxInput(
                attrs={"class": "form-check-input"},
            ),
            "text": forms.Textarea(
                attrs={"class": "form-control", "rows": 4},
            ),
        }

    def clean_publication_date(self):
        publication_date = self.cleaned_data.get("publication_date")
        if publication_date is None:
            return publication_date
        unchanged = (
            self.instance.pk
            and self.instance.publication_date == publication_date
        )
        if publication_date < timezone.localdate() and not unchanged:
            raise forms.ValidationError(
                "Нельзя опубликовать отзыв прошедшей датой.",
            )
        return publication_date

    def clean(self):
        cleaned = super().clean()
        movie = cleaned.get("movie")
        user = cleaned.get("user")
        if movie is None or user is None:
            return cleaned
        conflict = Review.objects.active().filter(movie=movie, user=user)
        if self.instance.pk:
            conflict = conflict.exclude(pk=self.instance.pk)
        if conflict.exists():
            raise forms.ValidationError(
                "У этого автора уже есть опубликованный отзыв "
                "на выбранный фильм. Отменённый отзыв место не занимает.",
            )
        return cleaned
