from django import forms

from catalog.models import Movie


class MovieSearchForm(forms.Form):
    q = forms.CharField(
        required=False,
        label="Название содержит",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "например, Матр",
            },
        ),
    )
    genre = forms.ChoiceField(
        required=False,
        label="Жанр",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    min_rating = forms.DecimalField(
        required=False,
        min_value=0,
        max_value=10,
        label="Средняя оценка не ниже",
        widget=forms.NumberInput(
            attrs={
                "class": "form-control",
                "min": "0",
                "max": "10",
                "step": "0.5",
            },
        ),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        genres = (
            Movie.objects.order_by("genre")
            .values_list("genre", flat=True)
            .distinct()
        )
        self.fields["genre"].choices = [("", "Любой")] + [
            (genre, genre) for genre in genres
        ]


class MovieForm(forms.ModelForm):
    class Meta:
        model = Movie
        fields = ("title", "year", "genre", "director", "poster")
        labels = {
            "title": "Название",
            "year": "Год выпуска",
            "genre": "Жанр",
            "director": "Режиссёр",
            "poster": "Постер",
        }
        help_texts = {
            "poster": "Необязательное изображение. Файл сохранится в media/.",
            "director": "Можно оставить пустым.",
        }
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "year": forms.NumberInput(
                attrs={"class": "form-control", "min": 1888},
            ),
            "genre": forms.TextInput(attrs={"class": "form-control"}),
            "director": forms.TextInput(attrs={"class": "form-control"}),
            "poster": forms.ClearableFileInput(
                attrs={"class": "form-control"},
            ),
        }
