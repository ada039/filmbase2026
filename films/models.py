from django.db import models
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.contrib.auth.models import User
import datetime
from django.utils import timezone


class MyModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Country(MyModel):
    name = models.CharField("Название", max_length=200, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Страна"
        verbose_name_plural = "Страны"

    def __str__(self):
        return self.name


class Genre(MyModel):
    name = models.CharField("Название", max_length=200, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Жанр"
        verbose_name_plural = "Жанры"

    def __str__(self):
        return self.name


def validate_not_future(value):
    if value > datetime.date.today():
        raise ValidationError("Дата рождения не может быть в будущем.")


class Person(MyModel):
    name = models.CharField("Имя", max_length=400)
    origin_name = models.CharField("Имя в оригинале", max_length=400,
                                   blank=True, null=True)
    birthday = models.DateField("Дата рождения", blank=True, null=True,
                                validators=[validate_not_future])
    photo = models.ImageField(
        "Фото", upload_to='photos/', blank=True, null=True)
    kinopoisk_id = models.PositiveIntegerField(
        "Kinopoisk ID", blank=True, null=True)

    def age(self):
        if not self.birthday:
            return None
        today = datetime.date.today()
        return today.year - self.birthday.year \
            - ((today.month, today.day) < (self.birthday.month,
                                           self.birthday.day))

    class Meta:
        ordering = ["name"]
        verbose_name = "Персона"
        verbose_name_plural = "Персоны"

    def __str__(self):
        return self.name


class Film(MyModel):
    name = models.CharField("Имя", max_length=1024)
    origin_name = models.CharField(
        "Название (в оригинале)", max_length=1024, blank=True, null=True)
    slogan = models.CharField("Девиз", max_length=2048, blank=True, null=True)
    country = models.ForeignKey(
        Country, on_delete=models.CASCADE, verbose_name="Страна")
    genres = models.ManyToManyField(Genre, verbose_name="Жанр")
    director = models.ForeignKey(
        Person, on_delete=models.CASCADE, verbose_name="Режиссер",
        related_name="directed_films")
    length = models.PositiveIntegerField(
        "Продолжительность", blank=True, null=True)
    year = models.PositiveIntegerField("Год выпуска", blank=True, null=True,
                                       validators=[MinValueValidator(
                                           limit_value=1885)])
    cover = models.ImageField(
        "Постер", upload_to='covers/', blank=True, null=True)
    description = models.TextField("Описание", blank=True, null=True)
    people = models.ManyToManyField(Person, verbose_name="Актеры")
    kinopoisk_id = models.PositiveIntegerField(
        "Kinopoisk ID", blank=True, null=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Фильм"
        verbose_name_plural = "Фильмы"

    def __str__(self):
        return self.name

class Publisher(MyModel):
    name = models.CharField("Название", max_length=1024, unique=True)
    city = models.CharField("Город", max_length=1024, blank=True)
    website = models.URLField("Сайт", max_length=1024, blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Издательство"
        verbose_name_plural = "Издательства"

    def __str__(self):
        return self.name

class Book(MyModel):
    name = models.CharField("Название", max_length=1024)
    authors = models.ManyToManyField(
        Person, verbose_name="Авторы", related_name="written_books")
    films = models.ManyToManyField(
        Film, verbose_name="Фильмы", related_name="books")
    publisher = models.ForeignKey(
        Publisher, on_delete=models.PROTECT,
        verbose_name="Издательство", related_name="books")
    year = models.PositiveIntegerField(
        "Год издания", null=True, blank=True,
        validators=[MinValueValidator(1)])
    isbn = models.CharField("ISBN", max_length=1024, unique=True)
    pages = models.PositiveIntegerField(
        "Количество страниц", validators=[MinValueValidator(1)])
    description = models.TextField("Описание", blank=True)
    cover = models.ImageField("Обложка", upload_to="books/", blank=True)
    price = models.DecimalField(
        "Цена", max_digits=10, decimal_places=2,
        validators=[MinValueValidator(0)])
    language = models.CharField("Язык", max_length=1024)
    deleted_at = models.DateTimeField(
    "Дата снятия с продажи", null=True, blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Книга"
        verbose_name_plural = "Книги"

    @property
    def is_available(self):
        return self.deleted_at is None or self.deleted_at > timezone.now()

    def __str__(self):
        return self.name

class Cart(MyModel):
    user = models.ForeignKey(
        User, on_delete=models.PROTECT,
        verbose_name="Пользователь", related_name="cart")
    status = models.PositiveIntegerField(
        "Статус",
        choices=[(0, "Активна"), (1, "Оплачена"), (2, "Доставлена")],
        default=0
    )
    payment_method = models.PositiveIntegerField(
        "Способ оплаты",
        choices=[
            (0, "Оплата не произведена"),
            (1, "Карта"),
            (2, "Криптовалюта Bitcoin"),
            (3, "Перевод по СБП")
        ],
        default=0
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Корзина"
        verbose_name_plural = "Корзины"
        constraints = [
            models.UniqueConstraint(
                fields=['user'],
                condition=models.Q(status=0),
                name='unique_active_cart_per_user')
        ]

    def __str__(self):
        return str(self.id)

class CartItem(MyModel):
    cart = models.ForeignKey(
        Cart, on_delete=models.CASCADE,
        verbose_name="Корзина", related_name="items")
    book = models.ForeignKey(
        Book, on_delete=models.PROTECT,
        verbose_name="Книга", related_name="cart_items")
    quantity = models.PositiveIntegerField(
        "Количество", default=1, validators=[MinValueValidator(1)])
    price = models.DecimalField(
        "Цена", max_digits=10, decimal_places=2, default=0,
        validators=[MinValueValidator(0)])

    class Meta:
        ordering = ["id"]
        verbose_name = "Позиция в корзине"
        verbose_name_plural = "Позиции в корзине"
        unique_together = ("cart", "book")

    def __str__(self):
        return self.book.name