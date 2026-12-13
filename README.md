# Library Management - Simple Django Project

A small Django project with 8 models, forms, function-based views,
class-based views (CBV) and pagination.

## Run it

    pip install -r requirements.txt
    python manage.py migrate
    python manage.py createsuperuser   # optional, for /admin/
    python manage.py runserver

Open http://127.0.0.1:8000/

## Files to read (in this order)

1. library/models.py     - the 8 tables
2. library/forms.py      - forms + validation
3. library/views.py      - function-based views (book_list has pagination)
4. library/cbv_views.py  - the same book pages as class-based views
5. library/urls.py       - URL -> view mapping
6. library/templates/    - the HTML pages

## Run the tests

    python manage.py test
