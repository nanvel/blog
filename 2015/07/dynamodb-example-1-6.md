---
tags: [databases, dynamo-db, cassandra]
created: 2015-07-05T17:32
modified: 2016-06-11T09:35
place: Kyiv, Ukraine
---

# DynamoDB in examples, Example 1.6: DynamoDB alternatives

A list of databases that allow storing data so huge that it doesn't fit on one server.

I have worked only with DynamoDB and Cassandra; information about all other databases was taken from the internet (not verified).

## [DynamoDB](http://aws.amazon.com/documentation/dynamodb/)

License: Proprietary

Interface: HTTP/REST/JSON, console, web interface

Written in: Java

The biggest advantage of DynamoDB is that it is easy to maintain for the end user; in fact, you only need to configure the table structure in the DynamoDB web interface or using the API and to set the provisioned throughput. And instead of spinning up more servers, you only need to increase the provisioned throughput; it takes less than a minute.

Features:

- Master-less replication
- Replication across data centers
- Schema-less (except primary key fields)
- Pay for storage + provisioned throughput
- Secondary indexes (limited)
- Strong consistency (optional)
- AWS management console
- Integration with Amazon Elastic MapReduce, Lambda and other Amazon services

## [Cassandra](http://cassandra.apache.org/)

License: Apache

Interface: CQL (similar to SQL)

Written in: Java

Features:

- Tunable trade-offs for distribution and replication (consistency)
- Time to live
- Blazing fast writes
- Reliable cross-datacenter replication
- Counter datatype
- Secondary index
- Master-less replication (peer-to-peer architecture)
- Efficient compaction
- Static fields as a join replacement (efficient denormalization)
- Compound key implementation
- List, map, set, time UUID, custom object data types

## [MongoDB](https://www.mongodb.org/)

License: AGPL (Drivers: Apache)

Interface: Custom, binary (BSON)

Written in: C++

Features:

- Master/slave replication + built-in sharding
- Server-side javascript functions
- Integrated text search
- Geospatial indexing
- Allows executing complex queries (uses map/reduce tasks on each node)

## [CouchDB](http://couchdb.apache.org/)

License: Apache

Interface: HTTP/REST

Written in: Erlang

Features:

- Master-master replication
- Embedded mapreduce

JS is used for mapreduce functions:
```js
module.exports = {
  /* let us find items by a particular author */
  by_author: {
    map: function(doc) {
      if ('author' in doc) {
        doc.authors.forEach(emit)
      }
    }
  }.toString(),
  reduce: '_count'
}
```

## [HBase](http://hbase.apache.org/)

License: Apache

Interface: HTTP/REST

Written in: Java

Features:

- Hadoop's HDFS as the storage
- Mapreduce with Hadoop
- A cluster consists of several different types of nodes

## [Riak](http://docs.basho.com/riak/latest/)

License: Apache

Interface: HTTP/REST or custom binary

Written in: Erlang & C, some JavaScript

Features:

- Tunable trade-offs for distribution and replication
- Pre- and post-commit hooks in JavaScript or Erlang, for validation and security
- Mapreduce in JavaScript or Erlang
