---
tags: [blog, django, databases]
created: 2013-10-02T00:00
place: Starobilsk, Ukraine
---

# [Django] Database transactions

Today I found that the Django database transactions feature may be very useful in some applications:

- change/add many records in one place in the code
- skip changes on an exception
- add all records or nothing - atomic behavior

Example:
```python
# this code produces 100 requests to database
from .models import MyModel


def my_view(request):
    for i in range(100):
        m = MyModel(number=i)
        m.save()
```

```python
# this code produces only 1 request to database
from django.db import transaction

from .models import MyModel

@transaction.commit_on_success
def my_view(request):
    for i in range(100):
        m = MyModel(number=i)
        m.save()
```

```python
# this will add only one record to database
from .models import MyModel

def my_view(request):
    for i in range(100):
        m = MyModel(number=i)
        m.save()
        raise Exception('Some error')
```

```python
# this will add no records to database
from django.db import transaction

from .models import MyModel

@transaction.commit_on_success
def my_view(request):
    for i in range(100):
        m = MyModel(number=i)
        m.save()
        raise Exception('Some error')
```

See more examples in [the documentation](https://docs.djangoproject.com/en/1.5/topics/db/transactions/).

My mistake: It appears that MySQL MyISAM does not support transactions (or maybe this feature should be enabled somehow; anyway, it seems like InnoDB is a better choice).

If you use MySQL, enable InnoDB:

```python
DATABASES = {
    'default': {
    'ENGINE': 'django.db.backends.mysql',
        ...
        'OPTIONS': {
            'init_command': 'SET storage_engine=INNODB',
        },
    }
}
```

Links:

- [https://docs.djangoproject.com/en/1.5/topics/db/transactions/](https://docs.djangoproject.com/en/1.5/topics/db/transactions/)
