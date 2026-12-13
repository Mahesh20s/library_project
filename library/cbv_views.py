# Class-Based Views (CBV) for books.
# These do the same job as the book functions in views.py, with less code.
# Django gives us ready-made classes: ListView, DetailView, CreateView, UpdateView, DeleteView.

from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView

from .forms import BookForm, BookSearchForm
from .models import Book


# Shows many books. paginate_by = 5 gives us pagination for free.
class BookListView(ListView):
    model = Book
    template_name = 'library/book_list.html'
    paginate_by = 5

    # Which rows should the list show?
    def get_queryset(self):
        books = super().get_queryset().select_related('author', 'category').order_by('title')
        query = self.request.GET.get('query')  # in a CBV the request is self.request
        if query:
            books = books.filter(Q(title__icontains=query) | Q(author__name__icontains=query))
        return books

    # Send extra data (the search form) to the template
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = BookSearchForm(self.request.GET)
        return context


# Shows one book. The pk comes from the URL.
class BookDetailView(DetailView):
    model = Book
    template_name = 'library/cbv_book_detail.html'


# Form to add a book
class BookCreateView(CreateView):
    model = Book
    form_class = BookForm
    template_name = 'library/form.html'
    success_url = reverse_lazy('cbv_book_list')  # where to go after saving
    extra_context = {'title': 'Add Book (CBV)'}  # extra data for the template

    # Runs when the form is valid, just before saving
    def form_valid(self, form):
        form.instance.available_copies = form.instance.total_copies
        return super().form_valid(form)


# Form to edit a book
class BookUpdateView(UpdateView):
    model = Book
    form_class = BookForm
    template_name = 'library/form.html'
    success_url = reverse_lazy('cbv_book_list')
    extra_context = {'title': 'Edit Book (CBV)'}


# Asks "are you sure?" on GET, deletes on POST
class BookDeleteView(DeleteView):
    model = Book
    template_name = 'library/confirm_delete.html'
    success_url = reverse_lazy('cbv_book_list')
