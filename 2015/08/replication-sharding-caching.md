---
tags: [blog, databases]
created: 2015-08-08T23:40
place: Kyiv, Ukraine
---

#Thoughts on replication, sharding and caching

## Replication

Pros:

- we have copies of data, so backups are not required
- easy to scale as the number of reads grows
- even if the master node fails, the system may still operate
- in the case of master/slave replication, we can switch one of our slaves to the master mode

Cons:

- caching may be more efficient and faster
- as the data grows, we need to scale vertically, i.e. we need more expensive hardware, and we need it for every replica
- eventual consistency (data propagation from the master to slaves takes some time)

## Sharding

Pros:

- allows scaling horizontally for reads/writes

Cons:

- data rebalancing is hard and may require downtime
- no data replication by default (chances of losing part of data)
- hard to execute complex queries

## Caching

We can cache writes as well as reads. For example: write data that changes frequently into memory and copy it to persistent storage at a much lower rate.

Pros:

- fast
- works best if we have a part of the data that is much more popular than the rest and we can put it all into memory
- memory is becoming cheaper

Cons:

- complex and error-prone cache invalidation/synchronization logic
