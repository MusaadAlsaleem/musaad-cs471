from django.http import HttpResponse
from django.shortcuts import render

from django.db.models import Avg, Count, Max, Min, Q, Sum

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
