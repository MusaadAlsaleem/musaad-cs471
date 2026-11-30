from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from django.db.models import Avg, Count, F, Max, Min, OuterRef, Q, Subquery, Sum

from apps.usermodule.models import Book as Lab9Book, Publisher

from .forms import BookForm
from .models import Address, Book


def index(request):
    return render(request, "bookmodule/index.html")


def index2(request, val1=0):
    try:
        val1 = int(val1)
    except (TypeError, ValueError):
        return HttpResponse("error, expected val1 to be integer")
    return HttpResponse("value1 = " + str(val1))


def list_books(request):
    return render(request, 'bookmodule/list_books.html')


def viewbook(request, bookId):
    return render(request, 'bookmodule/one_book.html')


def aboutus(request):
    return render(request, 'bookmodule/aboutus.html')


def links(request):
    return render(request, 'bookmodule/html5/links.html')


def formatting(request):
    return render(request, 'bookmodule/html5/text_formatting.html')


def listing(request):
    return render(request, 'bookmodule/html5/listing.html')


def tables(request):
    return render(request, 'bookmodule/html5/tables.html')


def __getBooksList():
    book1 = {'id': 12344321, 'title': 'Continuous Delivery', 'author': 'J.Humble and D. Farley'}
    book2 = {'id': 56788765, 'title': 'Reversing: Secrets of Reverse Engineering', 'author': 'E. Eilam'}
    book3 = {'id': 43211234, 'title': 'The Hundred-Page Machine Learning Book', 'author': 'Andriy Burkov'}
    return [book1, book2, book3]


def search(request):
    if request.method == "POST":
        string = (request.POST.get('keyword') or '').lower()
        isTitle = request.POST.get('option1')
        isAuthor = request.POST.get('option2')
        # now filter
        books = __getBooksList()
        newBooks = []
        for item in books:
            contained = False
            if isTitle and string in item['title'].lower(): contained = True
            if not contained and isAuthor and string in item['author'].lower(): contained = True

            if contained: newBooks.append(item)
        return render(request, 'bookmodule/bookList.html', {'books': newBooks, 'keyword': string})
    return render(request, 'bookmodule/search.html')


def simple_query(request):
    mybooks = Book.objects.filter(title__icontains='and')  # <- multiple objects
    return render(request, 'bookmodule/bookList.html', {'books': mybooks})


def complex_query(request):
    mybooks = (Book.objects.filter(author__isnull=False)
               .filter(title__icontains='and')
               .filter(edition__gte=2)
               .exclude(price__lte=100)[:10])
    if len(mybooks) >= 1:
        return render(request, 'bookmodule/bookList.html', {'books': mybooks})
    else:
        return render(request, 'bookmodule/index.html')


# ---------- Lab 8 ----------

def lab8_task1(request):
    books = Book.objects.filter(Q(price__lte=80))
    return render(request, 'bookmodule/lab8/books.html',
                  {'books': books, 'heading': 'Task 1: Books with price <= 80'})


def lab8_task2(request):
    books = Book.objects.filter(
        Q(edition__gt=3) & (Q(title__icontains='qu') | Q(author__icontains='qu')))
    return render(request, 'bookmodule/lab8/books.html',
                  {'books': books, 'heading': 'Task 2: Edition > 3 and "qu" in title or author'})


def lab8_task3(request):
    books = Book.objects.filter(
        ~Q(edition__gt=3) & (~Q(title__icontains='qu') | ~Q(author__icontains='qu')))
    return render(request, 'bookmodule/lab8/books.html',
                  {'books': books, 'heading': 'Task 3: Edition not > 3 and "qu" not in title or author'})


def lab8_task4(request):
    books = Book.objects.order_by('title')
    return render(request, 'bookmodule/lab8/books.html',
                  {'books': books, 'heading': 'Task 4: Books ordered by title'})


def lab8_task5(request):
    stats = Book.objects.aggregate(
        count=Count('id'),
        total=Sum('price'),
        average=Avg('price'),
        maximum=Max('price'),
        minimum=Min('price'),
    )
    return render(request, 'bookmodule/lab8/stats.html', {'stats': stats})


def lab8_task7(request):
    cities = Address.objects.annotate(students_count=Count('student')).order_by('city')
    return render(request, 'bookmodule/lab8/students_per_city.html', {'cities': cities})


# ---------- Lab 9 (models in apps/usermodule/models.py) ----------

def lab9_task1(request):
    total = Lab9Book.objects.aggregate(total=Sum('quantity'))['total'] or 0
    books = (Lab9Book.objects.select_related('publisher').prefetch_related('authors')
             .annotate(availability=F('quantity') * 100.0 / total if total else F('quantity') * 0.0)
             .order_by('-availability'))
    return render(request, 'bookmodule/lab9/task1.html', {'books': books, 'total': total})


def lab9_task2(request):
    publishers = Publisher.objects.annotate(total_stock=Sum('book__quantity', default=0)).order_by('name')
    return render(request, 'bookmodule/lab9/task2.html', {'publishers': publishers})


def lab9_task3(request):
    oldest = Lab9Book.objects.filter(publisher=OuterRef('pk')).order_by('pubdate')
    publishers = (Publisher.objects
                  .annotate(oldest_pubdate=Min('book__pubdate'),
                            oldest_title=Subquery(oldest.values('title')[:1]))
                  .order_by('name'))
    return render(request, 'bookmodule/lab9/task3.html', {'publishers': publishers})


def lab9_task4(request):
    publishers = (Publisher.objects
                  .annotate(avg_price=Avg('book__price'),
                            min_price=Min('book__price'),
                            max_price=Max('book__price'))
                  .order_by('name'))
    return render(request, 'bookmodule/lab9/task4.html', {'publishers': publishers})


def lab9_task5(request):
    # "highly rated" = rating of 4 or 5 (out of 5)
    publishers = (Publisher.objects
                  .annotate(high_rated=Count('book', filter=Q(book__rating__gte=4)))
                  .order_by('-high_rated', 'name'))
    return render(request, 'bookmodule/lab9/task5.html', {'publishers': publishers})


def lab9_task6(request):
    condition = Q(book__price__gt=50) & Q(book__quantity__lt=5) & Q(book__quantity__gte=1)
    publishers = (Publisher.objects
                  .annotate(books_count=Count('book', filter=condition))
                  .order_by('name'))
    return render(request, 'bookmodule/lab9/task6.html', {'publishers': publishers})


# ---------- Lab 10 - Part 1: CRUD without Django forms ----------

def _read_book_post(request):
    """Read and validate the book fields from a submitted HTML form by hand."""
    data = {
        'title': request.POST.get('title', '').strip(),
        'author': request.POST.get('author', '').strip(),
        'price': request.POST.get('price', '').strip(),
        'edition': request.POST.get('edition', '').strip(),
    }
    errors = []
    if not data['title']:
        errors.append('Title is required.')
    elif len(data['title']) > 50:
        errors.append('Title must be at most 50 characters.')
    if not data['author']:
        errors.append('Author is required.')
    elif len(data['author']) > 50:
        errors.append('Author must be at most 50 characters.')
    try:
        data['price'] = float(data['price'] or 0)
        if data['price'] < 0:
            errors.append('Price cannot be negative.')
    except ValueError:
        errors.append('Price must be a number.')
    try:
        data['edition'] = int(data['edition'] or 1)
        if data['edition'] < 1:
            errors.append('Edition must be at least 1.')
    except ValueError:
        errors.append('Edition must be a whole number.')
    return data, errors


def part1_listbooks(request):
    books = Book.objects.order_by('id')
    return render(request, 'bookmodule/lab10/part1/listbooks.html', {'books': books})


def part1_addbook(request):
    data, errors = {}, []
    if request.method == 'POST':
        data, errors = _read_book_post(request)
        if not errors:
            Book.objects.create(**data)
            return redirect('books.part1_listbooks')
    return render(request, 'bookmodule/lab10/part1/bookform.html',
                  {'book': data, 'errors': errors, 'heading': 'Add a new book'})


def part1_editbook(request, id):
    book = get_object_or_404(Book, id=id)
    errors = []
    if request.method == 'POST':
        data, errors = _read_book_post(request)
        if not errors:
            for field, value in data.items():
                setattr(book, field, value)
            book.save()
            return redirect('books.part1_listbooks')
        book = data
    return render(request, 'bookmodule/lab10/part1/bookform.html',
                  {'book': book, 'errors': errors, 'heading': f'Edit book #{id}'})


def part1_deletebook(request, id):
    book = get_object_or_404(Book, id=id)
    if request.method == 'POST':
        book.delete()
        return redirect('books.part1_listbooks')
    return render(request, 'bookmodule/lab10/confirm_delete.html',
                  {'book': book, 'cancel_url': 'books.part1_listbooks'})


# ---------- Lab 10 - Part 2: CRUD with Django forms ----------

def part2_listbooks(request):
    books = Book.objects.order_by('id')
    return render(request, 'bookmodule/lab10/part2/listbooks.html', {'books': books})


def part2_addbook(request):
    form = BookForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('books.part2_listbooks')
    return render(request, 'bookmodule/lab10/part2/bookform.html',
                  {'form': form, 'heading': 'Add a new book'})


def part2_editbook(request, id):
    book = get_object_or_404(Book, id=id)
    form = BookForm(request.POST or None, instance=book)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('books.part2_listbooks')
    return render(request, 'bookmodule/lab10/part2/bookform.html',
                  {'form': form, 'heading': f'Edit book #{id}'})


def part2_deletebook(request, id):
    book = get_object_or_404(Book, id=id)
    if request.method == 'POST':
        book.delete()
        return redirect('books.part2_listbooks')
    return render(request, 'bookmodule/lab10/confirm_delete.html',
                  {'book': book, 'cancel_url': 'books.part2_listbooks'})
