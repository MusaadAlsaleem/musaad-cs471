from django.test import TestCase
from django.urls import reverse

from .models import Book


class Lab10CrudTests(TestCase):
    def setUp(self):
        self.book = Book.objects.create(title='Clean Code', author='Robert C. Martin', price=99.5, edition=1)

    def _check_crud(self, part):
        # list
        r = self.client.get(reverse(f'books.part{part}_listbooks'))
        self.assertContains(r, 'Clean Code')
        self.assertContains(r, reverse(f'books.part{part}_editbook', args=[self.book.id]))
        self.assertContains(r, reverse(f'books.part{part}_deletebook', args=[self.book.id]))

        # add (valid)
        r = self.client.post(reverse(f'books.part{part}_addbook'),
                             {'title': 'Refactoring', 'author': 'Martin Fowler', 'price': '45', 'edition': '2'})
        self.assertRedirects(r, reverse(f'books.part{part}_listbooks'))
        self.assertTrue(Book.objects.filter(title='Refactoring', edition=2).exists())

        # add (invalid) -> no new row, form shown again
        before = Book.objects.count()
        r = self.client.post(reverse(f'books.part{part}_addbook'),
                             {'title': '', 'author': 'X', 'price': 'abc', 'edition': '0'})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Book.objects.count(), before)

        # edit
        url = reverse(f'books.part{part}_editbook', args=[self.book.id])
        self.assertContains(self.client.get(url), 'Clean Code')
        r = self.client.post(url, {'title': 'Clean Code 2', 'author': 'Uncle Bob', 'price': '10', 'edition': '3'})
        self.assertRedirects(r, reverse(f'books.part{part}_listbooks'))
        self.book.refresh_from_db()
        self.assertEqual((self.book.title, self.book.author, self.book.price, self.book.edition),
                         ('Clean Code 2', 'Uncle Bob', 10.0, 3))

        # delete: GET only asks for confirmation, POST deletes
        url = reverse(f'books.part{part}_deletebook', args=[self.book.id])
        self.assertContains(self.client.get(url), 'Are you sure')
        self.assertTrue(Book.objects.filter(id=self.book.id).exists())
        r = self.client.post(url)
        self.assertRedirects(r, reverse(f'books.part{part}_listbooks'))
        self.assertFalse(Book.objects.filter(id=self.book.id).exists())

        # missing book -> 404
        self.assertEqual(self.client.get(reverse(f'books.part{part}_editbook', args=[9999])).status_code, 404)

    def test_part1_crud_without_django_forms(self):
        self._check_crud(1)

    def test_part2_crud_with_django_forms(self):
        self._check_crud(2)

    def test_part2_shows_field_errors(self):
        r = self.client.post(reverse('books.part2_addbook'),
                             {'title': '', 'author': 'X', 'price': '-5', 'edition': '0'})
        self.assertContains(r, 'This field is required.')
        self.assertContains(r, 'Price cannot be negative.')
        self.assertContains(r, 'Edition must be at least 1.')
