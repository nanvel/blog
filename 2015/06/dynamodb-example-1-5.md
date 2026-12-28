---
tags: [databases, dynamo-db, cassandra, distributed]
created: 2015-06-28T18:48
modified: 2019-05-27T18:13
place: Kyiv, Ukraine
---

# DynamoDB in examples, Example 1.5: Distributed system terms

[TOC]

## CAP theorem

> Despite your best efforts, your system will experience enough faults that it will have to make a choice between reducing yield (i.e., stop answering requests) and reducing harvest (i.e., giving answers based on incomplete data). This decision should be based on business requirements.
>
> [Coda Hale](http://codahale.com/you-cant-sacrifice-partition-tolerance)

[The CAP theorem](https://en.wikipedia.org/wiki/CAP_theorem) (Eric A. Brewer's theorem).

CAP is an acronym for the three characteristics of a distributed system:

- Consistency: all the nodes in a cluster see the same data at any point of time
- Availability: every request that is received by a non-failing node in the cluster must result in a response
- Partition-tolerance: a node can still function when communication with other groups of nodes is lost

The theorem states that in a distributed system, only two out of the three characteristics can be attained at most. For example:

- BigTable: -Availability
- DynamoDB, Cassandra: -Consistency

A distributed system without Partition-tolerance makes no sense. So we have two choices: CP, AP.

## Compound (aka composite) key

If the primary key contains only one column, the row is a skinny row.
If the primary key contains more than one column, it is called a compound primary key and the row is a wide row.

For example, if we need to filter by status and timestamp at the same time:
```text
Table: activities
Hash key: user_id
Range key: status:created
# get all account activities
SELECT activity_id FROM activities where status = 'account' AND created > '2015-01-01';
```

Or if we need to store user relationships:
```text
Table: relations
Hash key: user0_id:user1_id
# get users relation
SELECT relation FROM relations WHERE user0_id = '...' AND user1_id = '...';
```

## Denormalization

[Denormalization](https://en.wikipedia.org/wiki/Denormalization) is the process of attempting to optimize the read performance of a database by adding redundant data or by grouping data.

As joins in distributed databases usually cost much more than for single-instance databases, it may be more efficient to duplicate data to avoid them.

## Eventual consistency

It is a weaker form of consistency than the typical Atomic-Consistency-Isolation-Durability ([ACID](https://en.wikipedia.org/wiki/ACID)) type of consistency found in the relational databases. It implies that there can be short intervals of inconsistency among the replicated nodes during which the data gets updated among these nodes. In other words, the replicas are updated asynchronously.

## Global secondary index (DynamoDB)

Every [global secondary index](http://docs.aws.amazon.com/amazondynamodb/latest/developerguide/GSI.html) must have a hash key, and can have an optional range key.

Think about it as a copy of the original table with different hash/range key.

This index has no limitation on size.

## Hash

> A digital fingerprint of some binary input.

A small change in the hash function argument leads to a drastic change in the hash function output. The length of the hash function output is fixed and doesn't depend on the input.

Employing the analogy of the human fingerprint, given a single fingerprint, we would find it impossible to identify the person who left it unless that person had been fingerprinted beforehand.

```python
>>> import hashlib
>>> m = hashlib.md5()
>>> m = hashlib.md5('input1')
>>> m.hexdigest()
'da853c5826b798b82320e42024d97837'
>>> m = hashlib.md5('input2')
>>> m.hexdigest()
'3eaa25d43fac6e39a12c3936942b72c8'
```

It is applied to the hash key data, and the result determines the target database instance.

## Hash key

Or ```Partition key``` for Cassandra.
Data can't be sorted and retrieved for a specified range. We can only get an item for a specified key or iterate through all items.
The hash key has to be selected with the intention to avoid hot spots.

## Hot spots

If the application tends to write or update a sequential block of rows at a time, the writes will not be distributed across the cluster.
Also happens if the application tends to read or update a single item of data at a high rate.

## Idempotent

Idempotent was originally a term in mathematics. But in computer science, idempotent is used more comprehensively to describe an operation that will produce the same result if executed once or multiple times.
For example: blind writes in Cassandra.

## Index

A [database index](https://en.wikipedia.org/wiki/Database_index) is a data structure that improves the speed of data retrieval operations on a database table at the cost of additional writes and storage space to maintain the index data structure. Indexes are used to quickly locate data without having to search every row in a database table every time a database table is accessed.
Indexes in distributed databases are more complex compared to classic relational databases.
Usually we have at least one index (primary key index, or Hash key/Partition primary key for distributed databases).
In addition to primary key indexes, databases may have a few additional indexes - secondary indexes. Behind the scenes, each is implemented as a separate hidden table that is maintained automatically by an internal database process.
Indexes allow us to retrieve data faster, using less database resources. But writes become heavier and the database size increases with every new index. It is better to think twice about which indexes we really need.
DynamoDB has 2 types of secondary indexes: ```Global``` and ```Local```. [Limitation on indexes count](http://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Limits.html): 5 local and 5 global indexes maximum.
Secondary indexes may contain a copy of some or all of the attributes from the table. Which fields to include in a secondary index is another great question developers have to ask themselves when designing a new database structure.

## Local secondary index (DynamoDB)

A [local secondary index](http://docs.aws.amazon.com/amazondynamodb/latest/developerguide/LSI.html) maintains an alternate range key for a given hash key.
For a table with local secondary indexes, there is a [limit on item collection sizes](http://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Limits.html): for every distinct hash key value, the total sizes of all table and index items cannot exceed 10 GB.
This may be useful to store sparse data.

## Low cardinality

A low cardinality field (relational database terminology) has many rows that contain fewer unique values.
The secondary index is best on a low cardinality field (for Cassandra).

## OLTP

An online transaction processing (OLTP) application is focused primarily on single row transactions, inserts, and updates.

## Range key

Or ```Clustering key``` for Cassandra.
Can't be used without a hash key specified. Keys are sorted for the specified hash key.
Allows getting a bunch of data for a specific key range. For example:
```text
Table: activities
Hash key: user_id
Range key: created
# returns all user activities created since 2015 year
SELECT activity_id FROM activities WHERE user_id='123' AND created > '2015-01-01';
```

## Sparse field

A field that contains a small number of values different from null. For example: is_manager in the accounts table.

## Static column (Cassandra)

A [static column](http://docs.datastax.com/en/cql/3.1/cql/cql_reference/refStaticCol.html) stores only a single instance of a value per hash key, although the table may have thousands of records belonging to one hash key. It allows implementing behavior similar to a join in relational databases.

## TTL

Time-To-Live in Cassandra (looks like DynamoDB doesn't have this feature) is set on columns only. The unit is in seconds. When set on a column, it automatically counts down and will then be expired on the server side without any intervention of the client application.
Typical use cases are for the generation of security tokens and one-time tokens, automatic purging of outdated columns, and so on.

## Unnecessary network traffic between physical nodes

In distributed databases, we should minimize unnecessary network traffic as much as possible. In other words, the smaller the number of nodes the query needs to work with, the better the performance of the data model (select keys and indexes that best match the database purposes, use effective queries).

## UUID

Universal Unique ID.

Universal Unique ID is an Internet Engineering Task Force (IETF) standard, Request for Comments (RFC) 4122, with the intent of enabling distributed systems to uniquely identify information without significant central coordination. It is a 128-bit number represented by 32 lowercase hexadecimal digits, displayed in five groups separated by hyphens, for example: ```76fcf499-9685-44e3-80fb-965123967b35```.

There are [different methods](https://docs.python.org/2/library/uuid.html) to generate a UUID, for example:

```python
>>> import uuid
# Generate a UUID from a host ID, sequence number, and the current time.
>>> uuid.uuid4()
UUID('e646341c-b4df-4ef3-a26b-3f4ff93ecd32')
# Generate a random UUID from host ID and random value.
>>> uuid.uuid1()
UUID('738edea6-1dae-11e5-9188-283737190a60')
```

A UUID is a replacement for an auto-incremental field in distributed databases.
