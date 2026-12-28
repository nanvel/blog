---
tags: [software-development, api, blog]
created: 2016-02-14T08:59
modified: 2017-06-11T21:26
place: New York, USA
---

# RESTful API design conventions

[TOC]

## REST

**RE**presentational **S**tate **T**ransfer is the software architectural style of the World Wide Web.
The term representational state transfer was introduced and defined in 2000 by Roy Fielding in his doctoral dissertation at UC Irvine.

REST is a set of principles built on top of HTTP (request/reply protocol). Each URL path points to a specific resource (thing). The HTTP method for an incoming request determines what kind of action the server should take on the resource indicated in the URL.

Goals:

- Performance
- Scalability
- Simplicity
- Modifiability
- Visibility
- Portability
- Reliability

REST vs SOAP: REST is simpler and more lightweight than SOAP.

## Semantic versioning

Pattern: ```major.minor.patch```.

Example:

```1.0.0``` - initial version.
```1.0.1``` - minor bug fixes, no new features were added and the interface is exactly the same as in the previous version.
```1.1.0``` - some new features were added, the interface was extended. The API is fully compatible with the previous version.
```2.0.0``` - there are changes in the API interface that make it incompatible with the previous version.

Major version increment == backward incompatibility.
Minor version increment == extended but fully compatible.
Patch version increment == bug fixes.

See [Semantic Versioning 2.0.0](http://semver.org/) (authored by Tom Preston-Werner, inventor of Gravatars and cofounder of GitHub) for details.

## Semantic methods

Use ```POST``` to create an object.
Use ```PUT``` to modify an object.
Use ```DELETE``` to delete an object.
Use ```GET``` to retrieve data.
Use ```HEAD``` to check that an object exists.

The body for ```DELETE```, ```GET``` and ```HEAD``` must be empty because it is not supported by a lot of clients and proxies.
But it can be used; for instance, the Elasticsearch API accepts a body in ```GET``` requests, and it looks more semantic and easier than using ```POST``` or complex URL parameter encoding.

## URL

The URL must represent a path to the object we are going to modify or retrieve.

For example:
```
/accounts/123
/store/123/products
/store/123/products/123
```

It may be useful for large applications to prefix the URL with the module name:
```
/mymodule/myobjects/objid
```

### Underscore, dash or CamelCase

There are a lot of ways to split words in a URL to make it more readable that can be found on the Internet:
```
/products/myFavouriteProduct
/products/my_vavourite_product
/products/my-favourite-product
```

You can use even a colon as a splitter.
Using a dash looks like the best practice. You are allowed to use what you think is right, but mixing them is a bad decision.

Here are a few points in favor of the dashes ([source](https://stackoverflow.com/questions/119312/urls-dash-vs-underscore)):

- dashes are recommended by Google over underscores
- dashes are more familiar to the end user
- dashes are easier to write on a standard keyboard (no need to Shift)
- dashes don't hide behind underlines
- dashes feel more native in the context of URLs as they are allowed in domain names

## Request body format

HTML forms use ```application/x-www-form-urlencoded``` (or ```multipart/form-data``` if it contains binary data), a request body looks like:
```
parameter=value&also=another
```

Using Python, we can encode data into this format using urllib:
```bash
>>> from urllib.parse import urlencode
>>> urlencode({'parameter': 'value', 'also': 'another'})
'parameter=value&also=another'
```

The JSON format is also popular for both request bodies and responses. Use the proper content type:
```
Content-Type: 'application/json; charset=UTF-8'
```

## Response

If you use the JSON format for the response, **the response must be an object**, not a list. An object may be extended any time you need: you'll be able to add ```total```, ```next``` or other fields.
In case you need to return a list of results, use a ```results``` node:
```json
{
   "results": [
      {
         "attr": 1
      },
      {
         "attr": 2
      }
   ]
}
```

### Status codes

```200``` - Success
```201``` - Created
```400``` - Error
```401``` - Unauthorized
```403``` - Forbidden
```404``` - Not found
```500``` - Unknown error
```503``` - Service unavailable

See more: [List of HTTP status codes](https://en.wikipedia.org/wiki/List_of_HTTP_status_codes).

### Empty response

An empty response must be empty. Bad practice:
```json
{
   "success": true,
   "code": 0
}
```

Use status codes to show that the transaction succeeded.

### Error response

May contain a ```title``` (to show as the alert view title), ```message```, ```code```, ```errors``` and ```traceback``` nodes.

Example:
```json
{
   "title": "Some error",
   "message": "Error details",
   "code": 10,
   "errors": [
      {
         "field": "email",
         "message": "Invalid email address."
      }
   ]
}
```

## Pagination

Don't mix offset and cursor pagination; it is better to use cursor pagination everywhere.

## Vocabulary

### Semantic

Relating to meaning in language or logic.

## Links

[Representational state transfer](https://en.wikipedia.org/wiki/Representational_state_transfer)
[How to do stuff RESTful](http://restcookbook.com/) ([source](https://github.com/restcookbook/restcookbook))
