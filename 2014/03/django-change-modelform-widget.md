---
tags: [blog, django]
created: 2014-03-24T00:00
place: Starobilsk, Ukraine
---

# Three ways to change a widget in a Django ModelForm

The problem: replace a TextInput with a Textarea.

```models.py```:
```python
from django.db import models


class MyModel(models.model):
    title = models.CharField(max_length=1000)
    description = models.CharField(
        max_length=5000, help_text='Your amazing description')
```

```forms.py```:
```python
from django import forms

from .models import MyModel


class MyForm(forms.ModelForm):

    description = forms.CharField(widget=forms.Textarea)

    class Meta:
        model = MyModel
```

This is the worst one. Why? The help text specified in the model field will not be visible in the form.

A better way:
```python
from django import forms

from .models import MyModel


class MyForm(forms.ModelForm):

    class Meta:
        model = MyModel

    def __init__(self, *args, **kwargs):
        super(MyForm, self).__init__(*args, **kwargs)
        self.fields['description'].widget = forms.Textarea
```

And the best one:
```python
from django import forms

from .models import MyModel


class MyForm(forms.ModelForm):

    class Meta:
        model = MyModel
        widgets = {
            'description': forms.Textarea,
        }
```
