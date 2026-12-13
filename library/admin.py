from django.contrib import admin
from .models import Category, Author, Publisher, Book, Member, Borrow, Review, Fine

admin.site.register(Category)
admin.site.register(Author)
admin.site.register(Publisher)
admin.site.register(Book)
admin.site.register(Member)
admin.site.register(Borrow)
admin.site.register(Review)
admin.site.register(Fine)
