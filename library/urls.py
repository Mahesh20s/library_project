from django.urls import path
from . import views, cbv_views

urlpatterns = [
    path('', views.home, name='home'),

    path('books/', views.book_list, name='book_list'),
    path('books/add/', views.book_create, name='book_create'),
    path('books/<int:pk>/', views.book_detail, name='book_detail'),
    path('books/<int:pk>/edit/', views.book_update, name='book_update'),
    path('books/<int:pk>/delete/', views.book_delete, name='book_delete'),

    # Same book pages again, written as Class-Based Views
    path('cbv/books/', cbv_views.BookListView.as_view(), name='cbv_book_list'),
    path('cbv/books/add/', cbv_views.BookCreateView.as_view(), name='cbv_book_create'),
    path('cbv/books/<int:pk>/', cbv_views.BookDetailView.as_view(), name='cbv_book_detail'),
    path('cbv/books/<int:pk>/edit/', cbv_views.BookUpdateView.as_view(), name='cbv_book_update'),
    path('cbv/books/<int:pk>/delete/', cbv_views.BookDeleteView.as_view(), name='cbv_book_delete'),

    path('members/', views.member_list, name='member_list'),
    path('members/add/', views.member_create, name='member_create'),

    path('borrows/', views.borrow_list, name='borrow_list'),
    path('borrows/issue/', views.borrow_book, name='borrow_book'),
    path('borrows/<int:pk>/return/', views.return_book, name='return_book'),

    path('fines/', views.fine_list, name='fine_list'),
    path('fines/<int:pk>/pay/', views.fine_pay, name='fine_pay'),
]
