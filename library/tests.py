from datetime import date, timedelta

from django.test import TestCase
from django.urls import reverse

from .models import Author, Category, Book, Member, Borrow, Fine


class LibraryFlowTest(TestCase):
    def setUp(self):
        self.author = Author.objects.create(name="R. K. Narayan")
        self.category = Category.objects.create(name="Fiction")
        self.book = Book.objects.create(
            title="Malgudi Days", isbn="9780143039655", author=self.author,
            category=self.category, total_copies=2, available_copies=2)
        self.member = Member.objects.create(name="Mahesh", email="m@example.com")

    def test_pages_load(self):
        for name in ['home', 'book_list', 'book_create', 'member_list',
                     'member_create', 'borrow_list', 'borrow_book', 'fine_list']:
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)

    def test_invalid_isbn_rejected(self):
        response = self.client.post(reverse('book_create'), {
            'title': 'X', 'isbn': 'abc', 'author': self.author.pk,
            'category': self.category.pk, 'total_copies': 1})
        self.assertContains(response, "ISBN must contain only digits")

    def test_borrow_and_late_return_creates_fine(self):
        today = date.today()
        self.client.post(reverse('borrow_book'), {
            'book': self.book.pk, 'member': self.member.pk,
            'borrow_date': today - timedelta(days=20),
            'due_date': today - timedelta(days=6)})
        self.book.refresh_from_db()
        self.assertEqual(self.book.available_copies, 1)

        borrow = Borrow.objects.get()
        self.client.post(reverse('return_book', args=[borrow.pk]))
        self.book.refresh_from_db()
        self.assertEqual(self.book.available_copies, 2)
        self.assertEqual(Fine.objects.get().amount, 30)  # 6 days x Rs.5

    def test_review_and_search(self):
        self.client.post(reverse('book_detail', args=[self.book.pk]),
                         {'member': self.member.pk, 'rating': 4, 'comment': 'Nice'})
        self.assertEqual(self.book.reviews.count(), 1)
        response = self.client.get(reverse('book_list'), {'query': 'narayan'})
        self.assertContains(response, "Malgudi Days")


class PaginationAndCBVTest(TestCase):
    def setUp(self):
        self.author = Author.objects.create(name="Test Author")
        self.category = Category.objects.create(name="Fiction")
        for i in range(7):  # 7 books -> page 1 has 5, page 2 has 2
            Book.objects.create(title=f"Book {i}", isbn=f"97800000000{i:02d}",
                                author=self.author, category=self.category,
                                total_copies=1, available_copies=1)

    def test_function_view_pagination(self):
        page1 = self.client.get(reverse('book_list'))
        self.assertEqual(len(page1.context['page_obj']), 5)
        page2 = self.client.get(reverse('book_list'), {'page': 2})
        self.assertEqual(len(page2.context['page_obj']), 2)

    def test_cbv_list_pagination_and_search(self):
        page2 = self.client.get(reverse('cbv_book_list'), {'page': 2})
        self.assertEqual(len(page2.context['page_obj']), 2)
        found = self.client.get(reverse('cbv_book_list'), {'query': 'Book 3'})
        self.assertEqual(len(found.context['page_obj']), 1)

    def test_cbv_create_update_delete(self):
        self.client.post(reverse('cbv_book_create'), {
            'title': 'New Book', 'isbn': '9781111111111', 'author': self.author.pk,
            'category': self.category.pk, 'total_copies': 3})
        book = Book.objects.get(title='New Book')
        self.assertEqual(book.available_copies, 3)

        self.client.post(reverse('cbv_book_update', args=[book.pk]), {
            'title': 'Renamed', 'isbn': '9781111111111', 'author': self.author.pk,
            'category': self.category.pk, 'total_copies': 3})
        book.refresh_from_db()
        self.assertEqual(book.title, 'Renamed')

        self.assertEqual(self.client.get(reverse('cbv_book_detail', args=[book.pk])).status_code, 200)
        self.client.post(reverse('cbv_book_delete', args=[book.pk]))
        self.assertFalse(Book.objects.filter(pk=book.pk).exists())
