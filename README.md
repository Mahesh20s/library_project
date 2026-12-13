# Library Management System

A small, beginner-friendly Django project for managing a library: books, members, borrowing, returns and late fines.

The code is kept simple and commented on purpose, so it works well as a learning project. It covers models, forms, function-based views, class-based views, pagination, the admin panel and automated tests.

## Features

- Add, edit, delete and search books (by title or author)
- Paginated book list (5 books per page)
- Add members
- Issue a book to a member (available copies go down automatically)
- Return a book (copy goes back on the shelf)
- Automatic late fine: Rs. 5 per late day
- Mark fines as paid
- Rate and review books, with an average rating on each book page
- Dashboard with totals (books, members, borrowed books, unpaid fines)
- Django admin panel for all models
- The book pages are written twice, as function-based views and as class-based views, so you can compare the two styles

## Tech stack

- Python 3.10 or newer
- Django 5.2 or newer
- SQLite (Django's default database)
- Plain HTML templates, no JavaScript

## Database models

| # | Model | Purpose | Relationships |
|---|-------|---------|---------------|
| 1 | `Category` | Book category, e.g. Fiction | |
| 2 | `Author` | Person who writes books | |
| 3 | `Publisher` | Company that publishes books | |
| 4 | `Book` | A book in the library | ForeignKey to Author, Category, Publisher |
| 5 | `Member` | Person who can borrow books | |
| 6 | `Borrow` | Which member borrowed which book, and when | ForeignKey to Book, Member |
| 7 | `Review` | A member's rating and comment on a book | ForeignKey to Book, Member |
| 8 | `Fine` | Money owed for a late return | OneToOne with Borrow |

## Getting started

### 1. Get the code

```
git clone https://github.com/Mahesh20s/library_project.git
cd library_project
```

### 2. Create a virtual environment

Windows (PowerShell):
```
python -m venv venv
venv\Scripts\activate
```

macOS / Linux:
```
python3 -m venv venv
source venv/bin/activate
```

### 3. Install the requirements

```
python -m pip install -r requirements.txt
```

### 4. Create the database

```
python manage.py migrate
```

### 5. (Optional) Create an admin user

```
python manage.py createsuperuser
```

### 6. Start the server

```
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser. The admin panel is at http://127.0.0.1:8000/admin/.

### Add some data first

A book needs an author, a category and a publisher to exist, so add those in the admin panel first. Then you can add books, members and borrows from the main site.

## Pages

| URL | What it does |
|-----|--------------|
| `/` | Dashboard |
| `/books/` | Book list with search and pagination |
| `/books/add/` | Add a book |
| `/books/<id>/` | Book details, reviews and the review form |
| `/books/<id>/edit/` | Edit a book |
| `/books/<id>/delete/` | Delete a book (asks for confirmation) |
| `/members/` | Member list |
| `/members/add/` | Add a member |
| `/borrows/` | All borrow records |
| `/borrows/issue/` | Issue a book |
| `/borrows/<id>/return/` | Return a book |
| `/fines/` | Fine list, with a "Mark as Paid" button |
| `/cbv/books/` | Book list as a class-based view |
| `/cbv/books/add/` | Add a book (class-based) |
| `/cbv/books/<id>/` | Book details (class-based) |
| `/cbv/books/<id>/edit/` | Edit a book (class-based) |
| `/cbv/books/<id>/delete/` | Delete a book (class-based) |
| `/admin/` | Django admin |

## How the main rules work

- **Adding a book:** all copies start as available.
- **Issuing a book:** the due date must be after the borrow date, and at least one copy must be available. Issuing reduces `available_copies` by 1.
- **Returning a book:** `available_copies` goes up by 1. If the book is returned after the due date, a `Fine` is created: number of late days x Rs. 5. The rate is the `FINE_PER_DAY` constant at the top of `library/views.py`.
- **ISBN:** must be digits only and 10 or 13 digits long.
- **Review rating:** must be between 1 and 5.

## Project structure

```
library_project/
├── manage.py
├── requirements.txt
├── config/                  # project settings and main urls
└── library/                 # the app
    ├── models.py            # the 8 database tables
    ├── forms.py             # forms and validation
    ├── views.py             # function-based views (book list has pagination)
    ├── cbv_views.py         # the book pages as class-based views
    ├── urls.py              # URL to view mapping
    ├── admin.py             # registers the models in the admin panel
    ├── tests.py             # automated tests
    ├── migrations/          # database migration files
    └── templates/library/   # HTML pages
```

## Suggested reading order

If you are learning from this project, read the files in this order:

1. `library/models.py`: the tables and how they connect
2. `library/forms.py`: how forms validate input
3. `library/views.py`: how a request becomes a page
4. `library/cbv_views.py`: the same book pages as class-based views
5. `library/urls.py`: how a URL finds its view
6. `library/templates/library/`: how data reaches the HTML

## Running the tests

```
python manage.py test
```

The tests cover the page loads, ISBN validation, issuing and returning a book, the late fine, reviews, search, pagination and the class-based views.

## Ideas for next steps

- Add login and permissions (only staff can add or delete books)
- Build a REST API with Django REST Framework
- Switch the database to PostgreSQL
- Add email reminders for due dates
- Deploy the project online

## Author

Mahesh Shinde ([@Mahesh20s](https://github.com/Mahesh20s))