from django import forms

from .models import Book, Member, Borrow, Review


# ModelForm: Django builds the form fields from the model for us
class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ['title', 'isbn', 'author', 'category', 'publisher',
                  'published_date', 'total_copies']
        widgets = {
            'published_date': forms.DateInput(attrs={'type': 'date'}),
        }

    # clean_<fieldname> = custom validation for one field
    def clean_isbn(self):
        isbn = self.cleaned_data['isbn']
        if not isbn.isdigit():
            raise forms.ValidationError("ISBN must contain only digits.")
        if len(isbn) not in (10, 13):
            raise forms.ValidationError("ISBN must be 10 or 13 digits long.")
        return isbn


class MemberForm(forms.ModelForm):
    class Meta:
        model = Member
        fields = ['name', 'email', 'phone']


class BorrowForm(forms.ModelForm):
    class Meta:
        model = Borrow
        fields = ['book', 'member', 'borrow_date', 'due_date']
        widgets = {
            'borrow_date': forms.DateInput(attrs={'type': 'date'}),
            'due_date': forms.DateInput(attrs={'type': 'date'}),
        }

    # clean() = validation that uses more than one field
    def clean(self):
        cleaned_data = super().clean()
        book = cleaned_data.get('book')
        borrow_date = cleaned_data.get('borrow_date')
        due_date = cleaned_data.get('due_date')

        if book and book.available_copies < 1:
            raise forms.ValidationError("Sorry, no copies of this book are available.")
        if borrow_date and due_date and due_date <= borrow_date:
            raise forms.ValidationError("Due date must be after the borrow date.")
        return cleaned_data


class ReviewForm(forms.ModelForm):
    rating = forms.IntegerField(min_value=1, max_value=5)

    class Meta:
        model = Review
        fields = ['member', 'rating', 'comment']


# A normal Form (not tied to a model) - used for searching books
class BookSearchForm(forms.Form):
    query = forms.CharField(required=False, label='Search',
                            widget=forms.TextInput(attrs={'placeholder': 'Title or author...'}))
