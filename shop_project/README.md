# Shop Project

This is a Django-based online store project.

## Installation

1. Clone the repository.
2. Create a virtual environment and activate it.
3. Install the dependencies:
   ```
   pip install -r requirements.txt
   ```
4. Create a `.env` file and add a `SECRET_KEY` to it.
5. Run the migrations:
   ```
   python manage.py migrate
   ```
6. Create a superuser:
   ```
   python manage.py createsuperuser
   ```

## Running the project

### Development

```
python manage.py runserver
```

### Production

```
gunicorn shop_project.wsgi:application
```
