---
tags: [blog, tornado, django]
created: 2015-07-04T14:07
place: Kyiv, Ukraine
---

# Django or Tornado?

It depends on ...

## Project size

Django is an MVC (MTV) framework, while Tornado is just the basics needed to build a service (it includes a controller, a simple template processing engine and no ORM by default). Django has a strict, well-described project structure, while developers working with Tornado must invent their own.
For bigger projects, Django is a better choice because of easier code maintenance.

## Testing

Django has its own test runner that makes writing and running tests smooth, especially if you use the Django ORM.
Testing asynchronous code in Tornado is a bit more complicated compared to ordinary synchronous code.
Be ready to spend some extra time on writing tests if you choose Tornado.

## Project growth

When a project is growing, we may need to extend the team in order to support it; finding a developer who has experience with Django is much easier than one with Tornado experience. Although Tornado is easy to start with, a new team member will need some time to get comfortable with asynchronous code and the new project structure.
Django uses a project structure that is proven by years of usage and makes project development easier.

## Technology stack

Django has a much bigger community compared to Tornado. As a result, we have a lot of ready to use solutions, great documentation, and a huge knowledge base on StackOverflow and other resources.
Tornado works great when code runs asynchronously, but there is a big chance that the library you want to use doesn't work asynchronously, so you'll need to search for alternatives, patch the library, or write your own.

## Performance

Tornado works faster and requires fewer resources (if you use it properly).

## Summary

If the project is small, and we can make the code work asynchronously: choose Tornado.
If the project is big (you need more than a month to rewrite it): split it into microservices (see the [Building Microservices](http://www.amazon.com/Building-Microservices-Sam-Newman-ebook/dp/B00T3N7XB4/) book by Sam Newman) and select the language/framework that best suits each microservice.

If a project is time-driven: choose Django.
