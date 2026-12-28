---
tags: [databases, dynamo-db]
created: 2015-04-18T10:56
place: Phuket, Thailand
---

# DynamoDB in examples, Example 3.1: Does DynamoDB fit my requirements?

I'll start by explaining why I used DynamoDB for the previous 3 examples:

1. User wallet
    - Very simple structure, only set/get operations are required
    - Needs scaling as the number of users increases
2. Unique page views
    - We may have a great amount of page views
    - Needs to scale (size and throughput) the database with the number of pages/users we have
3. Toys store orders
    - A toy store may have periods when it is much more popular than usual (Christmas, Saint Valentine's day, etc) and we will need more resources for this time, although at other times we won't

When I'd better use DynamoDB:

- when the load on my database may increase significantly and I know when it will happen (flash sales, holidays, etc.)
- when I have a significant amount of data and don't want to deal with servers/databases administration and want Amazon to do it for me

When I'd better not use DynamoDB:

- if I have a constant amount of data (a list of product categories, a list of cities, etc.)
- when the load is unpredictable (you'll need to hold higher throughput than you really use)
