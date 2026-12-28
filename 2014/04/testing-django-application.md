---
tags: [blog, django, testing]
created: 2014-04-03T00:00
modified: 2016-04-27T20:58
place: Starobilsk, Ukraine
---

# Testing Django applications

![Tests results in console](tests_console.png)

> Code without tests is broken by design.
>
> [Jacob Kaplan-Moss](http://jacobian.org/)

[TOC]

## TDD (Test Driven Development)?

![Test Drived Development on image](tests_tdd.jpg)

The most efficient way is to write tests and features in parallel, part by part. For example: create a url entry, add a view and then write a test that checks access rights, fix the view, extend the test to check what the view returns, extend the view, ...

## Do I need 100% test coverage?

> Extreme reliability comes at a cost: maximizing stability limits how quickly products can be delivered to users, and dramatically increases their cost, which in turn reduces the numbers of features a team can afford to offer.
>
> Mark Alvidrez, Site Reliability Engineering: How Google Runs Production Systems

## Place for test code

Split tests into files by entity type:
```text
myapp
- __init__.py
- models.py
- forms.py
- views.py
- tests
-- __init__.py
-- test_models.py
-- test_forms.py
-- test_views.py
```

The ```test_``` prefix is useful when I try to find files with tests in Sublime Text using fuzzy search. It also separates tests from test utils and factories files.

```tests/__init__.py``` has to look like:
```python
from .test_models import *
from .test_forms import *
from .test_views import *
```

Here I want to strongly recommend using relative imports to refer to files from the current app:
```diff
+ from ..models import MyModel
- from myproject.myapp.models import MyModel
```

This one simple thing may make your app reusable.

## Names for tests and TestCases

I like to use names like this:
```python
from django.test import TestCase


class MyAppModelsTestCase(TestCase):

    def test_unicode(self):
        ...

    def test_some_method(self):
        ...

class MyAppTagsTestCase(TestCase):

    def test_my_templatetag(self):
        ...
```

So, if I want to run tests for certain app models, I enter in the shell:
```bash
python manage.py test myapp.MyAppModelsTestCase
```

I don't have to remember complex names or open the tests file to see the name of the TestCase; I just remember the rule for building names.

## Inside a TestCase

A single test has to assert the behavior of a single view, model, form, middleware, templatetag or function.
If particular code migrates from one test case to another, then we have to use a base ```TestCase``` class or ```factories/utils```.
For example, create a user and log in using their credentials. We can place this code into a helper function:

```python
from django.contrib.auth.models import User
from django.test import TestCase


class MyAppBaseTestCase(TestCase):

    def create_user(self):
        return User.objects.create_user(
            username='kanata', email='kanata@mail.com',
            password='kanata')
```

The bad thing here is that we hard-coded the username and password. But a trick is to use password == username, so the password is always available:
```python
class MyViewTestCase(BaseTestCase):

    def test_my_view(self):
        user = self.create_user()
        self.client.login(
            username=user.username,
            password=user.username)
```

## Factories

Factories allow us to fill models with automatically generated data.

factory_boy is a good choice for large projects.
Another one - django-any.

An example of a test without and with django-any:

```python
# example models

class Genre(models.Model):
    caption = models.CharField(max_length=50)
    description = models.TextField()

class Anime(models.Model):
    caption = models.CharField(max_length=50)
    slag = models.CharField(max_length=50)
    genre = models.ForeignKey(Genre)
    year = model.PositiveIntegerField()
    studio = models.CharField(max_length=50)
    last_update = models.DateTimeField(auto_now=True)
    added_by = models.ForeignKey(User)

def __unicode__(self):
    return u'{captions} ({year})'.format(
        captions=self.caption, year=self.year)

# without django-any

class AnimeModelsTest(TestCase):

    def test_anime_save(self):
        user = User.objects.create(username='user', password='password')
        user.save()
        genre = Genre(caption='new_genre', description='description')
        ganre.save()
        anime = Anime(
            caption='new_anime', slag='anime', genre=genre,
            year='2012', studio='Sunrise', added_by=user)
        anime.save()
        self.assertEqual(Anime.objects.count(), 1)
        self.assertEqual(
            unicode(Anime.objects.last()), 'anime (2012)')

# using django-any

class AnimeModelsTest(TestCase):

    def test_anime_save(self):
        anime = any_model(Anime, year=2012, caption='anime')
        self.assertEqual(Anime.objects.count(), 1)
        self.assertEqual(Anime.objects.count(), 1)
        self.assertEqual(
            unicode(Anime.objects.last()), 'anime (2012)')
```

django-any fills the fields with valid data automatically:
```text
slag = ltqltDNuEhBOEiFMmPCsdFTIhQOCiocoOykr
ganre.caption = hbgZlPrrXMCQjYhxJZqKAoZCSwbboh
ganre.description = ['Lorem ipsum dolor sit amet,
...
, natus iste explicabo aperiam laudantium?']
studio = JNVXNYwSVpuQiAyQl
image = images/anime_1.jpg
last_update = 2012-04-28 14:03:31.859193
added_by = XGiY
```

Or create your own factory:
```python
from django.contrib.auth.models import User


class UserFactory(object):

    counter = 0

    @classmethod
    def create(self):
        """
        Returns new user.
        """
        self.counter += 1
        return User.objects.create_user(
            username='kanata%d' % self.counter,
            password='kanata%d' % self.counter,
            email='kanata%d@mail.com' % self.counter,
            first_name='Kanata', last_name='Izumi')
```

Usage:
```python
user = UserFactory.create()
```

I store the factories code inside the ```tests/factories.py``` file.

One more way to fill models with the necessary data is fixtures. But using fixtures is a bad practice. You'll need to edit/regenerate the fixtures after every schema migration; this is annoying.

## Using the Client

Use it only if there are no other alternatives. The Client executes a lot of code we don't want to test in this particular test. Template tags and filters, context processors, middlewares are examples of things to test where the Client is absolutely redundant.

Don't do it like this:
```python
from django.test import TestCase
from django.test.client import Client


class MyTestCase(TestCase):

    def setUp(self):
        self.c = Client()
```

```self.client``` is already available in the Django TestCase!

Sometimes the Client can't be used and we have to find alternative ways to test our code, for example, my test for error pages:
```python
# urls.py

handler500 = 'project.apps.core.views.handler500'
handler404 = 'project.apps.core.views.handler404'

# views.py

from django.template.loader import get_template
from django.template import Context
from django.http import HttpResponseServerError, HttpResponseNotFound


def handler500(request, template_name='500.html'):
    t = get_template(template_name)
    ctx = Context({})
    return HttpResponseServerError(t.render(ctx))


def handler404(request, template_name='404.html'):
    t = get_template(template_name)
    ctx = Context({})
    return HttpResponseNotFound(t.render(ctx))

# tests.py

from django.test import TestCase
from django.test.client import RequestFactory

from project import urls

from ..views import handler404, handler500


class TestErrorPages(TestCase):

    def test_error_handlers(self):
        self.assertTrue(urls.handler404.endswith('.handler404'))
        self.assertTrue(urls.handler500.endswith('.handler500'))
        factory = RequestFactory()
        request = factory.get('/')
        response = handler404(request)
        self.assertEqual(response.status_code, 404)
        self.assertIn('404 Not Found!!', unicode(response))
        response = handler500(request)
        self.assertEqual(response.status_code, 500)
        self.assertIn('500 Internal Server Error', unicode(response))
```

## ImageField with null == False in tests

Many times I have seen developers save an image inside the project folder, open it and pass it to a form. But a better way is to generate the image.

This is a factory for images that I use:
```python
import Image

from StringIO import StringIO


class ImageFactory(object):

    counter = 0

    @classmethod
    def create(self, width=200, height=200):
        """
        Returns image file with specified size.
        """
        self.counter += 1
        image = Image.new(
            'RGBA', size=(width, height), color=(256, 0, 0))
        f = StringIO()
        image.save(f, 'png')
        f.name = 'testimage%d.png' % self.counter
        f.seek(0)
        return f
```

Or an even easier way:
```python
imgfile = StringIO('GIF87a\x01\x00\x01\x00\x80\x01\x00\x00\x00\x00ccc,\x00'
    '\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;')
imgfile.name = 'img.gif'
```

Don't forget to remove saved files from the media folder:
```python
path = my_mode_instance.image.path
os.remove(path)
```

## Patch/Mock

Briefly:

- to Patch == replace some code with some other code
- to Mock == replace some code with a mock object

A mock is a black box that has (roughly) every method and every property we ask for. If a method does not exist, the mock just returns another mock instance instead of this method/property. Another feature of a mock is memory: it remembers all interactions with it. Example:

```python
>>> from mock import Mock
>>> mock = Mock()
>>> mock.some_method()
<Mock name='mock.some_method()' id='4367510224'>
>>> mock.some_propery
<Mock name='mock.some_propery' id='4367565008'>
>>> mock.some_method.call_count
1
>>> mock.some_another_method.call_count
0
>>> mock.my_method.return_value = 'Hello!'
>>> mock.my_method()
'Hello!'
# type help(Mock) to see all available features
```

In some tests it is not necessary to run particular parts of the code (because they were already tested by other tests), we just need:

- the method/property to return the value we expect without actually executing
- to know that the method was executed a specified number of times
- to know that the method was executed with the specified args

```mock.patch``` allows us to do patching with ease; there are two ways to use it: as a decorator and as a context manager:
```python
import datetime

from mock import patch

from django.utils import timezone

def test_some_feature(self):
    with patch.object(timezone, 'now', return_value=datetime.datetime(2013, 2, 27)) as mock_now:
        # do something
```

```python
@patch.object(timezone, 'now', return_value=datetime.datetime(2013, 2, 27)):
def test_some_feature(self, mock_now):
    # do something
```

Another example:
```python
from mock import patch

from google_analytics.models import GoogleAnalytics
from pyga import requests

from django.test import TestCase
from django.contrib.sites.models import Site

from .utils import ga_event


@patch('pyga.requests.Tracker')
def test_ga_event(self, TrackerMock):
    """
    Check that pyga.requests.Track cals with right arguments
    """
    analytics_code = 'UA-12345678-9'
    mobile_analytics_code = analytics_code.replace('UA', 'MO')
    sites = Site.objects.all()
    self.assertEqual(sites.count(), 1)
    site = sites[0]
    analytics = GoogleAnalytics.objects.create(
                            site=site, web_property_id=analytics_code)
    tracker_value = requests.Tracker(mobile_analytics_code, site.domain)
    # this function should call pyga.requests.Tracker once
    ga_event('a', 'b')
    TrackerMock.assert_called_once_with(mobile_analytics_code, site.domain)
```

It is not necessary to use ```mock.patch``` for patching, you can write your own context manager to patch your code:
```python
from contextlib import contextmanager

from mymodule import MyClass


@contextmanager
def my_patch(value=1):
    def f(*args, **kwargs):
        return value
    old_f = MyClass.my_method
    MyClass.my_method = f
    yield
    MyClass.my_method = old_f

# usage:
# with my_patch(value=10):
#     ...
```

<iframe width="480" height="270" src="https://www.youtube.com/embed/7XiArCSZc3g" frameborder="0" allowfullscreen></iframe>

## Testing models

First I test the ```__unicode__``` method (just to create an initial test case for the model), and then add a test for every new method.
Don't save data to the database when testing model methods:

```python
# Bad
mymodel = MyModel.objects.create(
    required_field1=value1, required_field2=valued2, field3=value3)
self.assertEqual(mymodel.some_method_uses_only_field3(), ...)

# Good
mymodel = MyModel(field3=value3)
self.assertEqual(mymodel.some_method_uses_only_field3(), ...)
```

## Testing forms

A form is a place where mistakes frequently appear, and finding them with tests costs much less than if users find them in production.
Form test example:
```python
from django.test import TestCase

from ..forms import ProfileForm


class ProfileFormTest(TestCase):

    bad_test_data = [{
        'phone': '+377777777777',
        'skype': 'tsukasa',
        'is_valid': True,
    }, {
        'phone': '+077777777777',
        'skype': 'tsukasa',
        'is_valid': False,
    }, {
        'phone': '+077777aaaa77',
        'skype': 'tsukasa',
        'is_valid': False,
    }, {
        'phone': '+077777aaaa77',
        'skype': 'tsukasa',
        'is_valid': False,
    }, {
        'phone': '+377777777777',
        'skype': 'ui',
        'is_valid': False,
    }, {
        'phone': '+377777777777',
        'skype': '1tsukasa',
        'is_valid': False,
    }, {
        'phone': '+377777777777',
        'skype': 'tsukasa!',
        'is_valid': False,
    }, {
        'phone': '+377777777777',
        'skype': 'tsukasa   ' * 6,
        'is_valid': False,
    }]

    def test_profile_form(self):
        """Phone number have to start from +3...
        Skype name must contains 6 to 32 characters,
        start from letter and contains only letters and numbers"""
        for data in self.bad_test_data:
            profile_form = ProfileForm(data)
            self.assertEqual(profile_form.is_valid(), data['is_valid'])
```

## Testing context processors

Use a RequestContext:
```python
from django.template import RequestContext
from django.test.client import RequestFactory


factory = RequestFactory()
request = factory.get('/')
context = RequestContext(request)

self.assertIn('MyVar', context)
```

## Testing middlewares

Create a request using RequestFactory and pass it to the middleware.
Or create a mock and pass it to the middleware instead of a request.

```python
from django.test.client import RequestFactory

from .middlewares import MyMiddleware


factory = RequestFactory()
request = factory.get('/')
middleware = MyMiddleware()
middleware.process_request(request)
```

You can also check that the middleware was included in the ```MIDDLEWARE_CLASSES``` settings variable.

## Testing template tags

```python
from django.template import Template, Context


template = Template('{% load 'myapp_tags' %}{% mytag %}')
context = Context({})
result = template.render(context)
self.assertEqual(result, ...)
```

## Testing template filters

Think about it like a function:
```python
from .templatetags.myapp_tags import myfilter


result = myfilter(somearg)
self.assertEqual(result, ...)
```

## Testing management commands

Use call_command to execute the command.
Use StringIO to obtain stdout/stderr.

```python
from StringIO import StringIO

from django.core.management import call_command


out = StringIO()
err = StringIO()
call_command('somecommandname', stdout=out, stderr=err)
...
```

Have fun writing tests!

> Tests are the Programmer's stone,
> transmuting fear into boredom.
>
> [Kent Beck](http://en.wikipedia.org/wiki/Kent_Beck)
