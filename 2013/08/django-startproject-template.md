---
tags: [blog, django]
created: 2013-08-28T00:00
place: Starobilsk, Ukraine
---

# Django startproject template

The Django project template I use:
```text
.
├── myproject
│   ├── apps
│   │   ├── core
│   │   │   ├── __init__.py
│   │   │   ├── models.py
│   │   │   ├── tests.py
│   │   │   └── views.py
│   │   ├── myapp
│   │   │   ├── __init__.py
│   │   │   ├── models.py
│   │   │   ├── tests.py
│   │   │   └── views.py
│   │   └── __init__.py
│   ├── settings
│   │   ├── __init__.py
│   │   ├── admins.py
│   │   ├── apps.py
│   │   ├── db.py
│   │   ├── default.py
│   │   ├── local.py
│   │   ├── logs.py
│   │   └── media.py
│   ├── static
│   │   ├── css
│   │   ├── img
│   │   └── js
│   ├── templates
│   │   ├── base.html
│   │   ├── core
│   │   └── myapp
│   ├── __init__.py
│   ├── urls.py
│   └── wsgi.py
├── .gitignore
├── Makefile
├── manage.py
└── requirements.txt
```

It's tiring to change the standard Django project structure every time I start a new project, so I created my own project template:

[https://github.com/nanvel/django-project-template](https://github.com/nanvel/django-project-template)

Apply it:
```bash
django-admin.py startproject --template https://github.com/nanvel/django-project-template/archive/master.zip myproject
```

Differences from the original project template:

- split settings
- an apps directory
- Makefile
- default base.html, a templates directory
- default configurations for the database and media paths
- error pages
- south included by default
- requirements.txt
