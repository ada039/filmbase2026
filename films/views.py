from dal import autocomplete
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.decorators import user_passes_test
from .models import Country, Film, Genre, Person, Publisher, Book, Cart, CartItem
from .forms import CountryForm, GenreForm, FilmForm, PersonForm, PublisherForm, BookForm, PaymentForm, CartItemFormSet, CartItemForm
from .helpers import paginate
from django.contrib import messages
from django.db.models import ProtectedError
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from django.contrib.auth.models import User

def check_admin(user):
    return user.is_superuser


def country_list(request):
    countries = Country.objects.all()
    return render(request, 'films/country/list.html', {'countries': countries})


def country_detail(request, id):
    country = get_object_or_404(Country, id=id)
    films = Film.objects.filter(country=country)

    films = paginate(request, films)
    context = {'country': country, 'films': films,
               'is_paginated': films.has_other_pages()}
    return render(request, 'films/country/detail.html', context)


@user_passes_test(check_admin)
def country_create(request):
    if request.method == 'POST':
        form = CountryForm(request.POST)
        if form.is_valid():
            country = form.save()
            messages.success(request, 'Страна добавлена')
            return redirect('films:country_detail', id=country.id)
    else:
        form = CountryForm()
    return render(request, 'films/country/create.html', {'form': form})


@user_passes_test(check_admin)
def country_update(request, id):
    country = get_object_or_404(Country, id=id)
    if request.method == 'POST':
        form = CountryForm(request.POST, instance=country)
        if form.is_valid():
            form.save()
            messages.success(request, 'Страна изменена')
            return redirect('films:country_detail', id=country.id)
    else:
        form = CountryForm(instance=country)
    return render(request, 'films/country/update.html',
                  {'form': form})


@user_passes_test(check_admin)
def country_delete(request, id):
    country = get_object_or_404(Country, id=id)
    if request.method == 'POST':
        country.delete()
        messages.success(request, 'Страна удалена')
        return redirect('films:country_list')
    return render(request, 'films/country/delete.html',
                  {'country': country})


def genre_list(request):
    genres = Genre.objects.all()
    return render(request, 'films/genre/list.html', {'genres': genres})


def genre_detail(request, id):
    genre = get_object_or_404(Genre, id=id)
    films = Film.objects.filter(genres=genre)
    films = paginate(request, films)
    context = {'genre': genre, 'films': films,
               'is_paginated': films.has_other_pages()}
    return render(request, 'films/genre/detail.html', context)


@user_passes_test(check_admin)
def genre_create(request):
    if request.method == 'POST':
        form = GenreForm(request.POST)
        if form.is_valid():
            genre = form.save()
            messages.success(request, 'Жанр добавлен')
            return redirect('films:genre_detail', id=genre.id)
    else:
        form = GenreForm()
    return render(request, 'films/genre/create.html', {'form': form})


@user_passes_test(check_admin)
def genre_update(request, id):
    genre = get_object_or_404(Genre, id=id)
    if request.method == 'POST':
        form = GenreForm(request.POST, instance=genre)
        if form.is_valid():
            form.save()
            messages.success(request, 'Жанр изменён')
            return redirect('films:genre_detail', id=genre.id)
    else:
        form = GenreForm(instance=genre)
    return render(request, 'films/genre/update.html',
                  {'form': form})


@user_passes_test(check_admin)
def genre_delete(request, id):
    genre = get_object_or_404(Genre, id=id)
    if request.method == 'POST':
        genre.delete()
        messages.success(request, 'Жанр удалён')
        return redirect('films:genre_list')
    return render(request, 'films/genre/delete.html',
                  {'genre': genre})


def film_list(request):
    films = Film.objects.all()
    query = request.GET.get('query', '')
    if query:
        films = films.filter(name__icontains=query)
    films = paginate(request, films)
    context = {'films': films, 'query': query,
               'is_paginated': films.has_other_pages()}
    return render(request, 'films/film/list.html', context)


def film_detail(request, id):
    queryset = Film.objects.select_related(
        'country', 'director').prefetch_related("genres", "people")
    film = get_object_or_404(queryset, id=id)
    books = film.books.all()
    if not request.user.is_superuser:
        books = books.filter(
            Q(deleted_at__isnull=True) |
            Q(deleted_at__gt=timezone.now()))
    return render(request, 'films/film/detail.html',
                  {'film': film, 'books': books})


@user_passes_test(check_admin)
def film_create(request):
    if request.method == 'POST':
        form = FilmForm(request.POST, request.FILES)
        if form.is_valid():
            film = form.save()
            messages.success(request, 'Фильм добавлен')
            return redirect('films:film_detail', id=film.id)
    else:
        form = FilmForm()
    return render(request, 'films/film/create.html', {'form': form})


@user_passes_test(check_admin)
def film_update(request, id):
    film = get_object_or_404(Film, id=id)
    if request.method == 'POST':
        form = FilmForm(request.POST, request.FILES, instance=film)
        if form.is_valid():
            form.save()
            messages.success(request, 'Фильм изменён')
            return redirect('films:film_detail', id=film.id)
    else:
        form = FilmForm(instance=film)
    return render(request, 'films/film/update.html',
                  {'form': form})


@user_passes_test(check_admin)
def film_delete(request, id):
    film = get_object_or_404(Film, id=id)
    if request.method == 'POST':
        film.delete()
        messages.success(request, 'Фильм удалён')
        return redirect('films:film_list')
    return render(request, 'films/film/delete.html',
                  {'film': film})


def person_list(request):
    people = Person.objects.all()
    query = request.GET.get('query', '')
    if query:
        people = people.filter(name__icontains=query)
    people = paginate(request, people)
    context = {'people': people, 'query': query,
               'is_paginated': people.has_other_pages()}
    return render(request, 'films/person/list.html', context)


def person_detail(request, id):
    queryset = Person.objects.prefetch_related("film_set", "directed_films")
    person = get_object_or_404(queryset, id=id)
    books = person.written_books.all()
    if not request.user.is_superuser:
        books = books.filter(
            Q(deleted_at__isnull=True) |
            Q(deleted_at__gt=timezone.now()))
    return render(request, 'films/person/detail.html',
                  {'person': person, 'books': books})


@user_passes_test(check_admin)
def person_create(request):
    if request.method == 'POST':
        form = PersonForm(request.POST, request.FILES)
        if form.is_valid():
            person = form.save()
            messages.success(request, 'Персона добавлена')
            return redirect('films:person_detail', id=person.id)
    else:
        form = PersonForm()
    return render(request, 'films/person/create.html', {'form': form})


@user_passes_test(check_admin)
def person_update(request, id):
    person = get_object_or_404(Person, id=id)
    if request.method == 'POST':
        form = PersonForm(request.POST, request.FILES, instance=person)
        if form.is_valid():
            form.save()
            messages.success(request, 'Персона изменена')
            return redirect('films:person_detail', id=person.id)
    else:
        form = PersonForm(instance=person)
    return render(request, 'films/person/update.html',
                  {'form': form})


@user_passes_test(check_admin)
def person_delete(request, id):
    person = get_object_or_404(Person, id=id)
    if request.method == 'POST':
        person.delete()
        messages.success(request, 'Персона удалена')
        return redirect('films:person_list')
    return render(request, 'films/person/delete.html',
                  {'person': person})


class PersonAutocomplete(autocomplete.AlightQuerySetView):
    def get_queryset(self):
        people = Person.objects.all()
        if self.q:
            people = people.filter(name__istartswith=self.q)
        return people


class CountryAutocomplete(autocomplete.AlightQuerySetView):
    def get_queryset(self):
        countries = Country.objects.all()
        if self.q:
            countries = countries.filter(name__istartswith=self.q)
        return countries

def publisher_list(request):
    publishers = Publisher.objects.all()
    return render(request, 'films/publisher/list.html',
                  {'publishers': publishers})


def publisher_detail(request, id):
    publisher = get_object_or_404(Publisher, id=id)
    books = publisher.books.filter(
            Q(deleted_at__isnull=True) |
            Q(deleted_at__gt=timezone.now()))
    return render(request, 'films/publisher/detail.html',
                  {'publisher': publisher, 'books': books})

@user_passes_test(check_admin)
def publisher_create(request):
    if request.method == 'POST':
        form = PublisherForm(request.POST)
        if form.is_valid():
            publisher = form.save()
            messages.success(request, 'Издательство добавлено')
            return redirect('films:publisher_detail', id=publisher.id)
    else:
        form = PublisherForm()
    return render(request, 'films/publisher/create.html', {'form': form})

@user_passes_test(check_admin)
def publisher_update(request, id):
    publisher = get_object_or_404(Publisher, id=id)
    if request.method == 'POST':
        form = PublisherForm(request.POST, instance=publisher)
        if form.is_valid():
            form.save()
            messages.success(request, 'Издательство изменено')
            return redirect('films:publisher_detail', id=publisher.id)
    else:
        form = PublisherForm(instance=publisher)
    return render(request, 'films/publisher/update.html',
                  {'form': form})

@user_passes_test(check_admin)
def publisher_delete(request, id):
    publisher = get_object_or_404(Publisher, id=id)
    if request.method == 'POST':
        try:
            publisher.delete()
            messages.success(request, 'Издательство удалено')
            return redirect('films:publisher_list')
        except ProtectedError:
            messages.error(request, 'Нельзя удалить издательство, связанное с книгами')
            return redirect('films:publisher_detail', id=publisher.id)
    return render(request, 'films/publisher/delete.html',
                  {'publisher': publisher})

def book_list(request):
    books = Book.objects.all()

    if not request.user.is_superuser:
        books = books.filter(
            Q(deleted_at__isnull=True) |
            Q(deleted_at__gt=timezone.now()))

    query = request.GET.get('query', '')
    if query:
        books = books.filter(name__icontains=query)

    books = paginate(request, books)
    context = {
        'books': books,
        'query': query,
        'is_paginated': books.has_other_pages()
    }
    return render(request, 'films/book/list.html', context)

def book_detail(request, id):
    books = Book.objects.all()
    if not request.user.is_superuser:
        books = books.filter(
            Q(deleted_at__isnull=True) |
            Q(deleted_at__gt=timezone.now()))
    book = get_object_or_404(books, id=id)
    return render(request, 'films/book/detail.html', {'book': book})

@user_passes_test(check_admin)
def book_create(request):
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES)
        if form.is_valid():
            book = form.save()
            messages.success(request, 'Книга добавлена')
            return redirect('films:book_detail', id=book.id)
    else:
        form = BookForm()
    return render(request, 'films/book/create.html', {'form': form})

@user_passes_test(check_admin)
def book_update(request, id):
    book = get_object_or_404(Book, id=id)
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES, instance=book)
        if form.is_valid():
            form.save()
            messages.success(request, 'Книга изменена')
            return redirect('films:book_detail', id=book.id)
    else:
        form = BookForm(instance=book)
    return render(request, 'films/book/update.html',
                  {'form': form})

@user_passes_test(check_admin)
def book_delete(request, id):
    book = get_object_or_404(Book, id=id)

    if request.method == 'POST':
        if book.is_available:
            book.deleted_at = timezone.now()
        else:
            book.deleted_at = None
        book.save()

    return redirect('films:book_detail', id=book.id)

@login_required
def cart_detail(request):
    cart, created = Cart.objects.get_or_create(
        user=request.user, status=0)
    cart.items.filter(book__deleted_at__lte=timezone.now()).delete()
    items = cart.items.all()
    total = sum(item.book.price * item.quantity for item in items)

    context = {
        'cart': cart,
        'items': items,
        'total': total
    }
    return render(request, 'films/cart/detail.html', context)

@login_required
def order_list(request):
    orders = Cart.objects.filter(
        user=request.user, status__in=[1, 2])
    return render(request, 'films/cart/orders.html',
                  {'orders': orders})

@login_required
def order_detail(request, id):
    order = get_object_or_404(
        Cart, id=id, user=request.user, status__in=[1, 2])
    items = order.items.all()
    total = sum(item.price * item.quantity for item in items)

    context = {
        'order': order,
        'items': items,
        'total': total
    }
    return render(request, 'films/cart/order_detail.html', context)

@login_required
def cart_add(request, id):
    if request.method == 'POST':
        book = get_object_or_404(
            Book,
            Q(deleted_at__isnull=True) |
            Q(deleted_at__gt=timezone.now()),
            id=id)
        cart, created = Cart.objects.get_or_create(
            user=request.user, status=0)
        item, created = CartItem.objects.get_or_create(
            cart=cart, book=book)
        if not created:
            item.quantity += 1
            item.save()
        messages.success(request, 'Книга добавлена в корзину')
    return redirect('films:cart_detail')

@login_required
def cart_increase(request, id):
    if request.method == 'POST':
        item = get_object_or_404(
            CartItem, id=id, cart__user=request.user, cart__status=0)
        if item.book.is_available:
            item.quantity += 1
            item.save()
    return redirect('films:cart_detail')


@login_required
def cart_decrease(request, id):
    if request.method == 'POST':
        item = get_object_or_404(
            CartItem, id=id, cart__user=request.user, cart__status=0)
        if item.quantity > 1:
            item.quantity -= 1
            item.save()
    return redirect('films:cart_detail')


@login_required
def cart_remove(request, id):
    if request.method == 'POST':
        item = get_object_or_404(
            CartItem, id=id, cart__user=request.user, cart__status=0)
        item.delete()
    return redirect('films:cart_detail')

@login_required
@transaction.atomic
def cart_checkout(request):
    cart = get_object_or_404(
        Cart, user=request.user, status=0)
    items = cart.items.all()

    if not items.exists():
        messages.error(request, 'Корзина пуста')
        return redirect('films:cart_detail')

    if items.filter(book__deleted_at__lte=timezone.now()).exists():
        messages.error(request, 'Удалите из корзины книги, снятые с продажи')
        return redirect('films:cart_detail')

    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            for item in items:
                item.price = item.book.price
                item.save()

            cart.payment_method = form.cleaned_data['payment_method']
            cart.status = 1
            cart.save()

            messages.success(request, 'Заказ успешно оформлен')
            return redirect('films:order_detail', id=cart.id)
    else:
        form = PaymentForm()

    total = sum(item.book.price * item.quantity for item in items)

    return render(request, 'films/cart/checkout.html',
                  {'form': form, 'total': total})

class FilmAutocomplete(autocomplete.AlightQuerySetView):
    def get_queryset(self):
        films = Film.objects.all()
        if self.q:
            films = films.filter(name__istartswith=self.q)
        return films

@user_passes_test(check_admin)
def all_orders(request):
    orders = Cart.objects.filter(status__in=[1, 2]).select_related('user').prefetch_related('items')
    selected_user = None

    user_id = request.GET.get('user')

    if user_id:
        selected_user = get_object_or_404(User, id=user_id)
        orders = orders.filter(user=selected_user)

    for order in orders:
        order.total = sum(
            item.price * item.quantity
            for item in order.items.all())

    context = {
        'orders': orders,
        'selected_user': selected_user
    }

    return render(request, 'films/cart/all_orders.html', context)

@user_passes_test(check_admin)
def all_order_detail(request, id):
    order = get_object_or_404(Cart, id=id, status__in=[1, 2])
    items = order.items.all()
    total = sum(item.price * item.quantity for item in items)

    context = {
        'order': order,
        'items': items,
        'total': total,
        'all_orders_mode': True
    }

    return render(request, 'films/cart/order_detail.html', context)

@user_passes_test(check_admin)
@transaction.atomic
def order_update(request, id):
    order = get_object_or_404(Cart, id=id, status__in=[1, 2])

    if request.method == 'POST':
        formset = CartItemFormSet(
            request.POST,
            instance=order,
            error_messages={
                'too_few_forms': 'Нельзя удалить последнюю позицию заказа. '
                                'Заказ должен содержать хотя бы одну книгу.'
            }
        )

        if formset.is_valid():
            formset.save()
            messages.success(request, 'Заказ изменен')
            return redirect('films:all_order_detail', id=order.id)
    else:
        formset = CartItemFormSet(instance=order)

    return render(request, 'films/cart/order_update.html',
                  {'order': order, 'formset': formset})

@user_passes_test(check_admin)
def order_delete(request, id):
    order = get_object_or_404(Cart, id=id, status__in=[1, 2])

    if request.method == 'POST':
        order.delete()
        messages.success(request, 'Заказ удален')
        return redirect('films:all_orders')

    return render(request, 'films/cart/order_delete.html',
                  {'order': order})

@user_passes_test(check_admin)
def order_item_add(request, id):
    order = get_object_or_404(Cart, id=id, status__in=[1, 2])

    if request.method == 'POST':
        form = CartItemForm(request.POST)

        if form.is_valid():
            item = form.save(commit=False)
            item.cart = order

            if order.items.filter(book=item.book).exists():
                form.add_error('book', 'Эта книга уже есть в заказе')
            else:
                item.save()
                messages.success(request, 'Позиция добавлена в заказ')
                return redirect('films:all_order_detail', id=order.id)
    else:
        form = CartItemForm()

    return render(request, 'films/cart/order_item_add.html',
                  {'order': order, 'form': form})

class BookAutocomplete(autocomplete.AlightQuerySetView):
    def get_queryset(self):
        if not self.request.user.is_superuser:
            return Book.objects.none()

        books = Book.objects.all()
        if self.q:
            books = books.filter(name__istartswith=self.q)
        return books

    def get_result_label(self, book):
        if not book.is_available:
            return f"(Снята с продажи) {book.name}"
        return book.name