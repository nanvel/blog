---
tags: [databases, dynamo-db]
created: 2015-02-22T00:50
place: Phuket, Thailand
---

# DynamoDB in examples, Example 1: User wallet table

Finally, I decided that I had spent enough time and made enough mistakes using DynamoDB to write my own small tutorial for it. I am going to show a few examples of DynamoDB usage because I didn't find good enough 'close to real life' examples. If you don't have any experience with DynamoDB, I recommend starting with the [DynamoDB documentation](http://aws.amazon.com/documentation/dynamodb/), or these books:

- [Mastering DynamoDB](http://www.amazon.com/Mastering-DynamoDB-Tanmay-Deshpande-ebook/dp/B00N1X691W/)
- [DynamoDB Applied Design Patterns](http://www.amazon.com/DynamoDB-Applied-Design-Patterns-Uchit-ebook/dp/B00NVDAWSS/)

and use these posts as a source of examples.

To run the example code locally, you need to install botocore and place your amazon access keys to ```~/.boto file```:
```conf
[Credentials]
aws_access_key_id=AK...
aws_secret_access_key=6t...
```

In the first example I use the Amazon DynamoDB API service, but later I'll show how to use a local DynamoDB instead. It may be useful for local development and tests.

Set up a virtual environment and install [botocore](https://github.com/boto/botocore):
```bash
virtualenv .env --no-site-packages -p /usr/local/bin/python3.3
source .env/bin/activate
pip install botocore
```

Don't forget to remove the tables after you finish experimenting with them; Amazon may charge you unexpectedly after a few months of service usage (even if you did not use them: we pay for throughput and storage, not usage).

This is the simplest example of DynamoDB usage I was able to come up with: a key/value user wallet table. We will have only one table with two columns: user_id and balance.

![First DynamoDB table item](first_table_row.png)

```python
import botocore.session
import logging
import uuid


logger = logging.getLogger()

TABLE_NAME = 'test_table'


if __name__ == '__main__':
    session = botocore.session.get_session()
    ddb = session.get_service(service_name='dynamodb')
    endpoint = ddb.get_endpoint('us-west-2')

    # check is table exists
    response, message = ddb.get_operation(operation_name='DescribeTable').call(
        endpoint=endpoint, TableName=TABLE_NAME)
    if 'Error' in message and message['Error']['Code'] == 'ResourceNotFoundException':
        logger.warning('Table does not exists.')
        # create table
        response, message = ddb.get_operation(operation_name='CreateTable').call(
            endpoint=endpoint,
            TableName=TABLE_NAME,
            AttributeDefinitions=[{
                'AttributeName': 'user_id',
                'AttributeType': 'S'}],
            KeySchema=[{
                'AttributeName': 'user_id',
                'KeyType': 'HASH',
            }],
            ProvisionedThroughput={
                'ReadCapacityUnits': 1,
                'WriteCapacityUnits': 1
        })
        logger.warning(message)
        """
        {
           'ResponseMetadata':{
              'HTTPStatusCode':200,
              'RequestId':'MK6Q0RMF6T3C88VR6A1GI8F95NVV4KQNSO5AEMVJF66Q9ASUAAJG'
           },
           'TableDescription':{
              'KeySchema':[
                 {
                    'AttributeName':'user_id',
                    'KeyType':'HASH'
                 }
              ],
              'ProvisionedThroughput':{
                 'WriteCapacityUnits':1,
                 'NumberOfDecreasesToday':0,
                 'ReadCapacityUnits':1
              },
              'AttributeDefinitions':[
                 {
                    'AttributeType':'S',
                    'AttributeName':'user_id'
                 }
              ],
              'ItemCount':0,
              'TableStatus':'CREATING',
              'CreationDateTime':datetime.datetime(2015, 2, 21, 23, 4, 27, 81000, tzinfo=tzlocal()),
              'TableSizeBytes':0,
              'TableName':'test_table'
           }
        }
        """
    else:
        # write a row
        user_id = uuid.uuid4()
        response, message = ddb.get_operation(operation_name='PutItem').call(
            endpoint=endpoint,
            TableName=TABLE_NAME,
            Item={
                'user_id': {
                    'S': str(user_id),
                },
                'balance': {
                    'N': str(100),
                }
        })
        logger.warning(message)
        """
        {'ResponseMetadata': {'RequestId': 'PPPUQPC05R6EUQFQ3V5HSNV6O3VV4KQNSO5AEMVJF66Q9ASUAAJG', 'HTTPStatusCode': 200}}
        """
        # and read
        response, message = ddb.get_operation(operation_name='GetItem').call(
            endpoint=endpoint,
            TableName=TABLE_NAME,
            Key={
                'user_id': {
                    'S': str(user_id),
                }
        })
        logger.warning(message)
        """
        {
           'Item':{
              'balance':{
                 'N':'100'
              },
              'user_id':{
                 'S':'126484a0-10bf-4e69-aaba-707fbf73a908'
              }
           },
           'ResponseMetadata':{
              'RequestId':'AUMGNQSHFK7RM8D39S1D6EDSRFVV4KQNSO5AEMVJF66Q9ASUAAJG',
              'HTTPStatusCode':200
           }
        }
        """
```

If you wonder how I know what arguments to pass to the ```call``` method, check out the [API reference](http://docs.aws.amazon.com/amazondynamodb/latest/APIReference/API_Operations.html).

A brief description of the arguments I passed to the CreateTable request:

- KeySchema: specify the list of fields that will be used as keys
- AttributeDefinitions: specify the types of the required fields (the ones used as keys)
- ProvisionedThroughput: see below

## Provisioned throughput [[Documentation](http://docs.aws.amazon.com/amazondynamodb/latest/developerguide/ProvisionedThroughputIntro.html)]

You should specify how many read/write requests you expect. Don't worry about the value you need on table creation; set it to 1. You can always edit the throughput using the [DynamoDB console](http://docs.aws.amazon.com/amazondynamodb/latest/developerguide/ConsoleDynamoDB.html) or using the [API](http://docs.aws.amazon.com/amazondynamodb/latest/APIReference/API_UpdateTable.html); it takes only a few minutes to update.

You pay for throughput, so it is better to keep it as small as possible:

- use caching
- increase throughput when you expect high activity
- if you don't have a permanent high load or your database is small and not growing - think about another storage
- use indexes wisely

I'll talk about all of these in more detail later.

For now, remember:

- read throughput 1 == one read request with a response up to 4KB per second
- write throughput 1 == one write request with an item size up to 1KB per second
