from django.http import HttpResponse
from django.shortcuts import render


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
