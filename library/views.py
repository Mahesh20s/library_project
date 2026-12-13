from datetime import date
from decimal import Decimal

from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Avg, Q
from django.shortcuts import render, redirect, get_object_or_404

from .forms import BookForm, MemberForm, BorrowForm, ReviewForm, BookSearchForm
from .models import Book, Member, Borrow, Fine

FINE_PER_DAY = Decimal('5.00')  # Rs. 5 for every late day
BOOKS_PER_PAGE = 5  # how many books to show on one page


# ---------- Home ----------
def home(request):
    context = {
        'total_books': Book.objects.count(),
        'total_members': Member.objects.count(),
        'books_borrowed': Borrow.objects.filter(is_returned=False).count(),
        'unpaid_fines': Fine.objects.filter(is_paid=False).count(),
    }
    return render(request, 'library/home.html', context)


# ---------- Books ----------
def book_list(request):
    books = Book.objects.select_related('author', 'category').order_by('title')
    form = BookSearchForm(request.GET)  # GET form, so search shows in the URL

    if form.is_valid():
        query = form.cleaned_data['query']
        if query:
            # Q lets us write "this OR that"
            books = books.filter(Q(title__icontains=query) | Q(author__name__icontains=query))

    # Pagination: split the books into pages of 5
    paginator = Paginator(books, BOOKS_PER_PAGE)
    page_obj = paginator.get_page(request.GET.get('page'))  # ?page=2 in the URL

    return render(request, 'library/book_list.html', {'page_obj': page_obj, 'form': form})


def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    reviews = book.reviews.select_related('member')
    average_rating = reviews.aggregate(avg=Avg('rating'))['avg']

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)  # don't save yet, we need to set the book
            review.book = book
            review.save()
            messages.success(request, "Review added!")
            return redirect('book_detail', pk=book.pk)
    else:
        form = ReviewForm()

    context = {'book': book, 'reviews': reviews, 'average_rating': average_rating, 'form': form}
    return render(request, 'library/book_detail.html', context)


def book_create(request):
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            book = form.save(commit=False)
            book.available_copies = book.total_copies  # new book: all copies are available
            book.save()
            messages.success(request, "Book added!")
            return redirect('book_list')
    else:
        form = BookForm()
    return render(request, 'library/form.html', {'form': form, 'title': 'Add Book'})


def book_update(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if request.method == 'POST':
        form = BookForm(request.POST, instance=book)  # instance = edit existing row
        if form.is_valid():
            form.save()
            messages.success(request, "Book updated!")
            return redirect('book_detail', pk=book.pk)
    else:
        form = BookForm(instance=book)
    return render(request, 'library/form.html', {'form': form, 'title': 'Edit Book'})


def book_delete(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if request.method == 'POST':
        book.delete()
        messages.success(request, "Book deleted.")
        return redirect('book_list')
    return render(request, 'library/confirm_delete.html', {'book': book})


# ---------- Members ----------
def member_list(request):
    members = Member.objects.all()
    return render(request, 'library/member_list.html', {'members': members})


def member_create(request):
    if request.method == 'POST':
        form = MemberForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Member added!")
            return redirect('member_list')
    else:
        form = MemberForm()
    return render(request, 'library/form.html', {'form': form, 'title': 'Add Member'})


# ---------- Borrow / Return ----------
def borrow_list(request):
    borrows = Borrow.objects.select_related('book', 'member').order_by('is_returned', '-borrow_date')
    return render(request, 'library/borrow_list.html', {'borrows': borrows})


def borrow_book(request):
    if request.method == 'POST':
        form = BorrowForm(request.POST)
        if form.is_valid():
            borrow = form.save()
            # one copy less is available now
            borrow.book.available_copies -= 1
            borrow.book.save()
            messages.success(request, "Book issued!")
            return redirect('borrow_list')
    else:
        form = BorrowForm(initial={'borrow_date': date.today()})
    return render(request, 'library/form.html', {'form': form, 'title': 'Issue a Book'})


def return_book(request, pk):
    borrow = get_object_or_404(Borrow, pk=pk, is_returned=False)

    if request.method == 'POST':
        borrow.return_date = date.today()
        borrow.is_returned = True
        borrow.save()

        # give the copy back
        borrow.book.available_copies += 1
        borrow.book.save()

        # late? then create a Fine
        days_late = (borrow.return_date - borrow.due_date).days
        if days_late > 0:
            Fine.objects.create(borrow=borrow, amount=days_late * FINE_PER_DAY)
            messages.warning(request, f"Returned {days_late} day(s) late. Fine added.")
        else:
            messages.success(request, "Book returned on time. Thank you!")
        return redirect('borrow_list')

    return render(request, 'library/confirm_return.html', {'borrow': borrow})


# ---------- Fines ----------
def fine_list(request):
    fines = Fine.objects.select_related('borrow__member', 'borrow__book')
    return render(request, 'library/fine_list.html', {'fines': fines})


def fine_pay(request, pk):
    fine = get_object_or_404(Fine, pk=pk)
    if request.method == 'POST':
        fine.is_paid = True
        fine.save()
        messages.success(request, "Fine marked as paid.")
    return redirect('fine_list')
