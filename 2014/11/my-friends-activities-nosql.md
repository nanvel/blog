---
tags: [blog, databases, lua]
created: 2014-11-09T00:00
modified: 2015-09-24T00:00
place: Kyiv, Ukraine
---

# Select my friends' activities, the NoSQL way

Related to: [http://stackoverflow.com/questions/26820983/get-my-friends-activities-using-redis-redis-join-alternative](http://stackoverflow.com/questions/26820983/get-my-friends-activities-using-redis-redis-join-alternative)

Goal: understand whether it makes sense to use redis here or whether continuing to use postgres is the right choice.

## The task

We have two tables:

- Activities (user_id, activity_id, timestamp)
- Friends (user_id, friend_id)

We need to get a paginated list of friends' activities for a specified user_id. In SQL it looks like:
```sql
SELECT act.activity_id, act.timestamp from activities act
JOIN friends fr ON fr.friend_id=act.user_id AND fr.user_id='{user_id}'
WHERE act.timestamp < {last}
ORDER BY act.timestamp DESC
LIMIT {limit};
```

Let's try to use redis for this task. The simplified plan is as follows:

- we fill a set of the user's friends in the redis database (```friends:{user_id}```)
- and a zset of user_ids sorted by last activity (```activities```)
- and user activities sorted by timestamp (```activities:{user_id}```)
- interstore ```test:activities``` and ```test:friends:{user_id}``` -> friends
- ```tmp:{user_id} = []```
- for friend_id, timestamp in friends:
- zunionstore ```tmp:{user_id}``` and ```activities:{friend_id}``` -> ```tmp:{user_id}```
- if len(zrzngebyscore ```tmp:{user_id}``` timestamp, last) >= limit: break
- endfor
- return zrange ```tmp:{user_id}```, 0, limit
- del ```tmp:{user_id}```

To do all these things on the redis side, I wrote a lua script:
```python
def search(self, user, last, limit):
    SCRIPT = """
    redis.call("ZINTERSTORE", "test:tmp:" .. ARGV[1], 2, "test:last_user_activity", "test:friends:" .. ARGV[1], "AGGREGATE", "MAX")
    local users = redis.call("ZREVRANGE", "test:tmp:" .. ARGV[1], 0, -1, "WITHSCORES")
    if users == nil then
        return {}
    end
    redis.call("DEL", "test:tmp:" .. ARGV[1])
    local counter = 0
    local lastval = users[1]
    for k, v in pairs(users) do
        if (counter % 2 == 0) then
            lastval = v
        else
            redis.call("ZUNIONSTORE", "test:tmp:" .. ARGV[1], 2, "test:tmp:" .. ARGV[1], "test:user_activities:" .. lastval, "AGGREGATE", "MAX")
            redis.call("ZREMRANGEBYSCORE", "test:tmp:" .. ARGV[1], ARGV[2], ARGV[3])
            if redis.call("ZCOUNT", "test:tmp:" .. ARGV[1], v, ARGV[2]) >= tonumber(ARGV[4]) then break end
        end
        counter = counter + 1
    end
    local users = redis.call("ZREVRANGE", "test:tmp:" .. ARGV[1], 0, ARGV[4] - 1)
    redis.call("DEL", "test:tmp:" .. ARGV[1])
    return users
    """
    return self.conn.eval(SCRIPT, 0, user, last, get_timestamp(), limit)
```

See the full script and its output in the gist: [https://gist.github.com/nanvel/8725b9c71c0040b0472b](https://gist.github.com/nanvel/8725b9c71c0040b0472b)

## Briefly about results

Redis vs Postgresql, both were running on my laptop.

The Postgres tables and indexes:
```sql
DROP TABLE IF EXISTS activities;
DROP TABLE IF EXISTS friends;
CREATE TABLE activities (
    id SERIAL,
    user_id VARCHAR(100),
    activity_id VARCHAR(100),
    timestamp BIGSERIAL
);
CREATE TABLE friends (
    id SERIAL,
    user_id VARCHAR(100),
    friend_id VARCHAR(100)
);
CREATE INDEX activities_user_id_index ON activities (user_id);
CREATE INDEX activities_timestamp_index ON activities (timestamp);
CREATE INDEX friends_user_id_index ON friends (user_id);
CREATE INDEX friends_friend_id_index ON friends (friend_id);
```

Activity count: 30000
Friend count: 25000
My friend count: 15000
Activities per page: 10
Page 1: 0.161883 s for postgres vs 0.025598 s for redis.
Page 2: 0.203902 s for postgres vs 0.026051 s for redis.
Page 10: 0.149319 s for postgres vs 0.048609 s for redis.

How do you solve problems similar to the one described above? Is redis good for this task?
Can a graph database solve the problem?

**UPD 2015-09-24**

Each user needs its own stream.
Examples:

- [Stream-Framework](https://github.com/tschellenbach/Stream-Framework)
- [The Architecture Twitter Uses To Deal With 150M Active Users, 300K QPS, A 22 MB/S Firehose, And Send Tweets In Under 5 Seconds](http://highscalability.com/blog/2013/7/8/the-architecture-twitter-uses-to-deal-with-150m-active-users.html)
- [Facebook’s Instagram: Making the Switch to Cassandra from Redis, a 75% ‘Insta’ Savings](http://www.planetcassandra.org/blog/interview/facebooks-instagram-making-the-switch-to-cassandra-from-redis-a-75-insta-savings/)
