---
tags: [blog, html]
created: 2013-03-05T00:00
place: Starobilsk, Ukraine
---

# HTML5 link relations

Regular links simply point to another page. Relations are a way to explain why it is pointing to another page.

**rel=stylesheet**

Link to a stylesheet file.
```html
<link rel="stylesheet" href="style.css" />
```

**rel=alternate**

Link to an RSS or Atom feed.
```html
<link rel="alternate" type="application/atom+xml" title="My weblog feed" href="/feed/" />
```

**rel=archives**

Previous blog posts, etc.

**rel=author**

mailto or a link to a contact form.

**rel=external**

Links left by commenters, etc.

**rel=start, rel=prev, rel=next**

The next blog post, etc.

**rel=icon**

```html
<link rel="shortcut icon" href="/favicon.ico">
```

**rel=license**

A reference document that provides copyright license terms under which the current document is provided.

**rel=nofollow**

**rel=noreferrer**

**rel=pingback**

**rel=prefetch**

**rel=search**

**rel=sidebar**

**rel=tag**

Links:

- [http://blog.whatwg.org/the-road-to-html-5-link-relations](http://blog.whatwg.org/the-road-to-html-5-link-relations)
- [HTML5: Up and Running by Mark Pilgrim](http://shop.oreilly.com/product/9780596806033.do)
