---
tags: [blog, django]
created: 2014-05-11T00:00
place: Kyiv, Ukraine
---

# [Django] Where to store host-specific variables

## 1. ```settings/local.py```

```text
myproject/
    - settings/
        - __init__.py
        - default.py
        - local.py
```

```__init__.py```:
```python
from .default import *


try:
    from .local import *
except ImportError:
    import logging
    logger = logging.get_logger(__name__)
    logger.error("settings/local.py was not found!")
```

```local.py``` shouldn't be in the git index.

It is a useful practice to add a few templates of local.py for different hosts:

- ```settings/local.py.development```
- ```settings/local.py.staging```
- ```settings/local.py.production```

Keep in mind, don't store sensitive information in files in the git index.

## 2. ```~/.bashrc```

The Unix shell, when starting, reads the ```.bashrc``` file and executes the commands it contains.
First, it reads the file ```/etc/.bashrc``` and then ```~/.bashrc```.
My ```.bashrc``` on my dev laptop looks like:
```bash
export VIRTUALENV_DISTRIBUTE=true
export PIP_REQUIRE_VIRTUALENV=true
export PIP_DOWNLOAD_CACHE=$HOME/.pip/cache
export SOME_VAR=someval
```

To make ```SOME_VAR``` available in ```django.conf.settings```:
```python
# settings.py
from sys import environ

...

SOME_VAR = getattr(environ, 'SOME_VAR', <default value>)
```
