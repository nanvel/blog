---
tags: [blog, microservices, software-development, distributed]
created: 2015-08-09T14:28
modified: 2016-03-05T16:34
place: Kyiv, Ukraine
---

# Notes on microservices

[TOC]

Notes on the microservices pattern made after reading [Building Microservices](http://www.amazon.com/Building-Microservices-Sam-Newman-ebook/dp/B00T3N7XB4/) by Sam Newman.

> The need to change our system to deal with scale isn't a sign of failure. It is a sign of success.
>
> Building Microservices by [Sam Newman](http://samnewman.io)

## What is a microservice

![Modern application architecture](microservices.png)

A microservice can be rewritten in 2 weeks or less (Jon Eaves).

Each microservice inside an application infrastructure may be written in a language that is most suitable for the problem the microservice is solving, and use the libraries and instruments it needs even if other microservices use different ones.

A small team (see Two-pizza teams) can own one small microservice. Small teams working with small codebases are more efficient and can be easily distributed across the globe.

Microservices allow us to deliver new features faster. However, deployment and infrastructure may be a bit more sophisticated compared to a monolithic application.
Microservices allow us to use resources more efficiently and manage them in a more agile way.

How to share code between microservices:

1. Create packages (add them to requirements and install using pip, npm, etc.)
2. Copy/paste is also acceptable sometimes (be relaxed about violating DRY across all services)

Microservices are for organizations where developers have a lot of freedom.

It's possible that starting with a monolithic application is a better idea than using microservices, and if we need them in the future: see the quote at the beginning.

## Other

Single Responsibility Principle (Robert C. Martin): Gather together those things that change for the same reason, and separate those things that change for different reasons.

[The Twelve Factors](http://12factor.net/) by Heroku.


Orchestration vs Choreography:

- Orchestration: Something in the center drives the process
- Choreography: Each part of the system knows its role and tries to do its work well

Postel's Law (robustness principle): Be conservative in what you do, be liberal in what you accept from others (about communication between services).

Semantic versioning (major.minor.patch):

- The next major version is backward incompatible.
- The next minor version means that some functionality was added or optimized. The interface is still backward compatible.
- A patch version increment means that the new version contains bug fixes, with no changes in the interface.

Two-pizza teams by Amazon: no team should be so big that it could not be fed with two pizzas.

Google goes beyond simple tests to mimic server failure (including DiRT - Disaster Recovery Test, annually).
Netflix runs programs that cause failures on a daily basis (Chaos Monkey, Chaos Gorilla).

A nice idea is to temporarily disconnect a service if it starts producing an enormous number of errors.

## What else is in [the book](http://www.amazon.com/Building-Microservices-Sam-Newman-ebook/dp/B00T3N7XB4/)

- CI
- Security
- Deployment
- Docs
- Testing
- Logging
- The human factor
- Monitoring
- How to split a monolithic application into microservices
- Scaling databases (very clearly, and in simple words)
- ...

## Related

See [AWS Lambda](https://aws.amazon.com/documentation/lambda/).

## Links

[The Truth about Microservices](https://developers.redhat.com/blog/2017/05/04/the-truth-about-microservices/) by Brian Atkisson
