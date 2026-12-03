from django import forms
from dal import autocomplete
from .models import Country, Genre, Film, Person, Publisher, Book, Cart, CartItem
from django.forms import inlineformset_factory
from django.core.validators import MinValueValidator

class CountryForm(forms.ModelForm):
    class Meta:
        model = Country
        fields = ['name']


class GenreForm(forms.ModelForm):
    class Meta:
        model = Genre
        fields = ['name']


class FilmForm(forms.ModelForm):
    class Meta:
        model = Film
        fields = ['name', 'origin_name', 'slogan', 'length', 'year', 'cover',
                  'description', 'country', 'genres', 'director', 'people']
        widgets = {
            'people': autocomplete.ModelAlightMultiple(
                url='films:person_autocomplete'),
            'director': autocomplete.ModelAlight(
                url='films:person_autocomplete'),
            'country': autocomplete.ModelAlight(
                url='films:country_autocomplete'),
        }


class PersonForm(forms.ModelForm):
    class Meta:
        model = Person
        fields = ['name', 'origin_name', 'birthday', 'photo']
        widgets = {
            "birthday": forms.DateInput(attrs={'type': 'date'},
                                        format="%Y-%m-%d")
        }

class PublisherForm(forms.ModelForm):
    class Meta:
        model = Publisher
        fields = ["name", "city", "website"]

class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ['name', 'authors', 'films', 'publisher', 'year',
                  'isbn', 'pages', 'description', 'cover', 'price',
                  'language']
        widgets = {
            'authors': autocomplete.ModelAlightMultiple(
                url='films:person_autocomplete'),
            'films': autocomplete.ModelAlightMultiple(
                url='films:film_autocomplete'),
        }

class PaymentForm(forms.Form):
    payment_method = forms.TypedChoiceField(
        label="Способ оплаты",
        choices=[
            (1, "Карта"),
            (2, "Криптовалюта Bitcoin"),
            (3, "Перевод по СБП")
        ],
        coerce=int
    )

class CartItemForm(forms.ModelForm):
    price = forms.DecimalField(
        label="Цена за экземпляр",
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )

    class Meta:
        model = CartItem
        fields = ['book', 'quantity', 'price']


CartItemFormSet = inlineformset_factory(
    Cart,
    CartItem,
    form=CartItemForm,
    extra=0,
    can_delete=True,
    edit_only=True,
    min_num=1,
    validate_min=True
)