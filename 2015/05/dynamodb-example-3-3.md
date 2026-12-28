---
tags: [databases, dynamo-db]
created: 2015-05-10T23:08
place: Chiang Mai, Thailand
---

# DynamoDB in examples, Example 3.3: Mark an item as deleted

Sometimes we need to delete an item but don't want to remove it permanently. For example - comments. If a comment contains inappropriate content, we need to remove it, but we may still have references to this comment. Or a user may change their mind and want to restore a removed comment.

I have a few ideas on how to handle item removal:

- remove permanently and remove all references (we may run into problems if we have a lot of references)
- copy the content to another table -> update the references -> remove the content from the table
- copy the comment content with its meta to another storage and remove all the references and the comment
- mark the comment as removed

The last option looks best to me for comments.

The way it has to work here is similar to Example 3.2. We can't just add a field ```is_removed``` or similar. We need the RANGE key to start with an is_deleted marker, so we will be able to use a Query request to get all items except the deleted ones. An even better idea is to use a status marker instead, so we will be able to mark the comment as ```live```, ```deleted_by_author``` or ```deleted_due_to_inappropriate```.

Index example:

```python
GLOBAL_SECONDARY_INDEXES = [{
    'IndexName': 'for_item_id',
    'KeySchema': [{
            'AttributeName': 'item_id',
            'KeyType': 'HASH'
        }, {
            'AttributeName': 'deleted_created',
            'KeyType': 'RANGE'
        }
    ],
}]
# 'deleted_created' -> '{deleted}_{created}'.format(deleted=1 if deleted else 0, created=created)
```
