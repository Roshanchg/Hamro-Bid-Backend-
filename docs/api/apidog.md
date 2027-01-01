---
title: Default module
language_tabs:
  - shell: Shell
  - http: HTTP
  - javascript: JavaScript
  - ruby: Ruby
  - python: Python
  - php: PHP
  - java: Java
  - go: Go
toc_footers: []
includes: []
search: true
code_clipboard: true
highlight_theme: darkula
headingLevel: 2
generator: "@tarslib/widdershins v4.0.30"

---

# Default module

Base URLs:

# Authentication

# Default

## GET test

GET /test

> Response Examples

> 200 Response

```json
{}
```

### Responses

|HTTP Status Code |Meaning|Description|Data schema|
|---|---|---|---|
|200|[OK](https://tools.ietf.org/html/rfc7231#section-6.3.1)|none|Inline|

### Responses Data Schema

# users

## POST login

POST /users/login

> Body Parameters

```json
{
  "email": "{{email}}",
  "password": "{{password}}"
}
```

### Params

|Name|Location|Type|Required|Description|
|---|---|---|---|---|
|body|body|object| yes |none|

> Response Examples

> 200 Response

```json
{}
```

### Responses

|HTTP Status Code |Meaning|Description|Data schema|
|---|---|---|---|
|200|[OK](https://tools.ietf.org/html/rfc7231#section-6.3.1)|none|Inline|

### Responses Data Schema

## POST register

POST /users/register

> Body Parameters

```json
{
  "full_name": "Test User",
  "email": "{{email}}",
  "password": "{{password}}"
}
```

### Params

|Name|Location|Type|Required|Description|
|---|---|---|---|---|
|body|body|object| yes |none|

> Response Examples

> 200 Response

```json
{}
```

### Responses

|HTTP Status Code |Meaning|Description|Data schema|
|---|---|---|---|
|200|[OK](https://tools.ietf.org/html/rfc7231#section-6.3.1)|none|Inline|

### Responses Data Schema

## GET whoami

GET /users/whoami

> Response Examples

> 200 Response

```json
{
  "id": "string",
  "email": "string",
  "full_name": "string",
  "created_at": "string",
  "profile_img_path": "string"
}
```

### Responses

|HTTP Status Code |Meaning|Description|Data schema|
|---|---|---|---|
|200|[OK](https://tools.ietf.org/html/rfc7231#section-6.3.1)|none|Inline|

### Responses Data Schema

HTTP Status Code **200**

|Name|Type|Required|Restrictions|Title|description|
|---|---|---|---|---|---|
|» id|string|true|none||none|
|» email|string|true|none||none|
|» full_name|string|true|none||none|
|» created_at|string|true|none||none|
|» profile_img_path|string|true|none||none|

## DELETE delete me

DELETE /users/deleteMe

> Response Examples

> 200 Response

```json
{}
```

### Responses

|HTTP Status Code |Meaning|Description|Data schema|
|---|---|---|---|
|200|[OK](https://tools.ietf.org/html/rfc7231#section-6.3.1)|none|Inline|

### Responses Data Schema

## POST Refresh Token

POST /users/refresh

> Response Examples

> 200 Response

```json
{}
```

### Responses

|HTTP Status Code |Meaning|Description|Data schema|
|---|---|---|---|
|200|[OK](https://tools.ietf.org/html/rfc7231#section-6.3.1)|none|Inline|

### Responses Data Schema

## DELETE logout

DELETE /users/logout

> Response Examples

> 200 Response

```json
{}
```

### Responses

|HTTP Status Code |Meaning|Description|Data schema|
|---|---|---|---|
|200|[OK](https://tools.ietf.org/html/rfc7231#section-6.3.1)|none|Inline|

### Responses Data Schema

## PATCH PFP Change

PATCH /users/pfp

> Body Parameters

```yaml
file: file://C:\Users\VICTUS\Pictures\Screenshots\Screenshot 2026-12-15 202937.jpg

```

### Params

|Name|Location|Type|Required|Description|
|---|---|---|---|---|
|body|body|object| yes |none|
|» file|body|string(binary)| no |none|

> Response Examples

> 200 Response

```json
{}
```

### Responses

|HTTP Status Code |Meaning|Description|Data schema|
|---|---|---|---|
|200|[OK](https://tools.ietf.org/html/rfc7231#section-6.3.1)|none|Inline|

### Responses Data Schema

## GET pfp

GET /users/pfp/fagegeg

> Response Examples

> 200 Response

### Responses

|HTTP Status Code |Meaning|Description|Data schema|
|---|---|---|---|
|200|[OK](https://tools.ietf.org/html/rfc7231#section-6.3.1)|none|Inline|

### Responses Data Schema

## GET get stats

GET /users/stats

> Response Examples

> 200 Response

```json
{}
```

### Responses

|HTTP Status Code |Meaning|Description|Data schema|
|---|---|---|---|
|200|[OK](https://tools.ietf.org/html/rfc7231#section-6.3.1)|none|Inline|

### Responses Data Schema

## POST request OTP

POST /users/requestOtp

> Body Parameters

```json
{
    "user_id":"{{user_id}}"
}
```

### Params

|Name|Location|Type|Required|Description|
|---|---|---|---|---|
|body|body|object| yes |none|

> Response Examples

> 200 Response

```json
{}
```

### Responses

|HTTP Status Code |Meaning|Description|Data schema|
|---|---|---|---|
|200|[OK](https://tools.ietf.org/html/rfc7231#section-6.3.1)|none|Inline|

### Responses Data Schema

## PATCH reset password

PATCH /users/resetPassword

> Body Parameters

```json
{
  "email":"chgroshan6@gmail.com",
  "otp": "666978",
  "new_password": "password"
}
```

### Params

|Name|Location|Type|Required|Description|
|---|---|---|---|---|
|body|body|object| yes |none|

> Response Examples

> 200 Response

```json
{}
```

### Responses

|HTTP Status Code |Meaning|Description|Data schema|
|---|---|---|---|
|200|[OK](https://tools.ietf.org/html/rfc7231#section-6.3.1)|none|Inline|

### Responses Data Schema

# items

## GET Biddable Items

GET /items/

### Params

|Name|Location|Type|Required|Description|
|---|---|---|---|---|
|limit|query|integer| yes |none|
|offset|query|integer| yes |none|
|category|query|string| no |group|
|q|query|string| no |none|

> Response Examples

> 200 Response

```json
{}
```

### Responses

|HTTP Status Code |Meaning|Description|Data schema|
|---|---|---|---|
|200|[OK](https://tools.ietf.org/html/rfc7231#section-6.3.1)|none|Inline|

### Responses Data Schema

## POST Insert New Item

POST /items/

> Body Parameters

```yaml
title: Iphone 15 pro  (test)
description: new iphone lol
condition: mint
category: phone
end_time: "{{$date.now|addMinutes(60)}}"
starting_bid: 20000
reserve_bid: 20000
increment_amount: 1000
userfiles: file://C:\Users\VICTUS\Downloads\OIP-4071681916.jpg

```

### Params

|Name|Location|Type|Required|Description|
|---|---|---|---|---|
|body|body|object| yes |none|
|» title|body|string| yes |none|
|» description|body|string| yes |none|
|» condition|body|string| yes |none|
|» category|body|string| yes |none|
|» end_time|body|string| yes |none|
|» starting_bid|body|integer| yes |none|
|» reserve_bid|body|integer| yes |none|
|» increment_amount|body|integer| yes |none|
|» userfiles|body|string(binary)| yes |none|

> Response Examples

> 200 Response

```json
{}
```

### Responses

|HTTP Status Code |Meaning|Description|Data schema|
|---|---|---|---|
|200|[OK](https://tools.ietf.org/html/rfc7231#section-6.3.1)|none|Inline|

### Responses Data Schema

## GET My Items

GET /items/my

> Response Examples

> 200 Response

```json
{}
```

### Responses

|HTTP Status Code |Meaning|Description|Data schema|
|---|---|---|---|
|200|[OK](https://tools.ietf.org/html/rfc7231#section-6.3.1)|none|Inline|

### Responses Data Schema

## GET My Active Items

GET /items/myActive

> Response Examples

> 200 Response

```json
{}
```

### Responses

|HTTP Status Code |Meaning|Description|Data schema|
|---|---|---|---|
|200|[OK](https://tools.ietf.org/html/rfc7231#section-6.3.1)|none|Inline|

### Responses Data Schema

## DELETE Remove Item

DELETE /items

> Body Parameters

```json
{}
```

### Params

|Name|Location|Type|Required|Description|
|---|---|---|---|---|
|item_id|query|string| no |none|
|body|body|object| yes |none|

> Response Examples

> 200 Response

```json
{}
```

### Responses

|HTTP Status Code |Meaning|Description|Data schema|
|---|---|---|---|
|200|[OK](https://tools.ietf.org/html/rfc7231#section-6.3.1)|none|Inline|

### Responses Data Schema

## GET wins

GET /items/wins

> Response Examples

> 200 Response

```json
{}
```

### Responses

|HTTP Status Code |Meaning|Description|Data schema|
|---|---|---|---|
|200|[OK](https://tools.ietf.org/html/rfc7231#section-6.3.1)|none|Inline|

### Responses Data Schema

## GET loss

GET /items/loss

> Response Examples

> 200 Response

```json
[
  {
    "item": {
      "title": "string",
      "condition": "string",
      "seller_id": "string",
      "created_at": "string",
      "starting_bid": 0,
      "increment_amount": 0,
      "description": "string",
      "id": "string",
      "category": "string",
      "end_time": "string",
      "current_price": 0
    },
    "seller_name": "string",
    "images": [
      "string"
    ]
  }
]
```

### Responses

|HTTP Status Code |Meaning|Description|Data schema|
|---|---|---|---|
|200|[OK](https://tools.ietf.org/html/rfc7231#section-6.3.1)|none|Inline|

### Responses Data Schema

HTTP Status Code **200**

|Name|Type|Required|Restrictions|Title|description|
|---|---|---|---|---|---|
|» item|object|false|none||none|
|»» title|string|true|none||none|
|»» condition|string|true|none||none|
|»» seller_id|string|true|none||none|
|»» created_at|string|true|none||none|
|»» starting_bid|integer|true|none||none|
|»» increment_amount|integer|true|none||none|
|»» description|string|true|none||none|
|»» id|string|true|none||none|
|»» category|string|true|none||none|
|»» end_time|string|true|none||none|
|»» current_price|integer|true|none||none|
|» seller_name|string|false|none||none|
|» images|[string]|false|none||none|

## GET img

GET /items/image/9a370542-5f8a-40a8-8df8-a3959333af25.jpg

> Response Examples

> 200 Response

### Responses

|HTTP Status Code |Meaning|Description|Data schema|
|---|---|---|---|
|200|[OK](https://tools.ietf.org/html/rfc7231#section-6.3.1)|none|Inline|

### Responses Data Schema

## GET details

GET /items/details

### Params

|Name|Location|Type|Required|Description|
|---|---|---|---|---|
|item_id|query|string| no |none|

> Response Examples

> 200 Response

```json
{}
```

### Responses

|HTTP Status Code |Meaning|Description|Data schema|
|---|---|---|---|
|200|[OK](https://tools.ietf.org/html/rfc7231#section-6.3.1)|none|Inline|

### Responses Data Schema

# watchlist

## GET my watchlist

GET /watchlists/

> Response Examples

> 200 Response

```json
{}
```

### Responses

|HTTP Status Code |Meaning|Description|Data schema|
|---|---|---|---|
|200|[OK](https://tools.ietf.org/html/rfc7231#section-6.3.1)|none|Inline|

### Responses Data Schema

## POST New Watchlist

POST /watchlists/

### Params

|Name|Location|Type|Required|Description|
|---|---|---|---|---|
|item_id|query|string| yes |none|

> Response Examples

> 200 Response

```json
{}
```

### Responses

|HTTP Status Code |Meaning|Description|Data schema|
|---|---|---|---|
|200|[OK](https://tools.ietf.org/html/rfc7231#section-6.3.1)|none|Inline|

### Responses Data Schema

## DELETE Remove Watchlist

DELETE /watchlists/

### Params

|Name|Location|Type|Required|Description|
|---|---|---|---|---|
|item_id|query|string| no |none|

> Response Examples

> 401 Response

```json
{
  "detail": "string"
}
```

### Responses

|HTTP Status Code |Meaning|Description|Data schema|
|---|---|---|---|
|401|[Unauthorized](https://tools.ietf.org/html/rfc7235#section-3.1)|none|Inline|

### Responses Data Schema

HTTP Status Code **401**

|Name|Type|Required|Restrictions|Title|description|
|---|---|---|---|---|---|
|» detail|string|true|none||none|

# bids

## GET Get My Bids

GET /mybids

> Response Examples

> 200 Response

```json
[
  null
]
```

### Responses

|HTTP Status Code |Meaning|Description|Data schema|
|---|---|---|---|
|200|[OK](https://tools.ietf.org/html/rfc7231#section-6.3.1)|none|Inline|

### Responses Data Schema

## POST Make Bid

POST /933acb19-108a-4628-bf15-82d776aa5380/bid

### Params

|Name|Location|Type|Required|Description|
|---|---|---|---|---|
|amount|query|integer| no |none|

> Response Examples

> 406 Response

```json
{
  "detail": "string"
}
```

### Responses

|HTTP Status Code |Meaning|Description|Data schema|
|---|---|---|---|
|406|[Not Acceptable](https://tools.ietf.org/html/rfc7231#section-6.5.6)|none|Inline|

### Responses Data Schema

HTTP Status Code **406**

|Name|Type|Required|Restrictions|Title|description|
|---|---|---|---|---|---|
|» detail|string|true|none||none|

## GET Active Bids Mine

GET /myActivebids

> Response Examples

> 200 Response

```json
[
  {
    "item": {
      "description": "string",
      "id": "string",
      "category": "string",
      "end_time": "string",
      "current_price": 0,
      "condition": "string",
      "seller_id": "string",
      "title": "string",
      "created_at": "string",
      "starting_bid": 0,
      "increment_amount": 0
    },
    "images": [
      "string"
    ],
    "my_top_bid": 0
  }
]
```

### Responses

|HTTP Status Code |Meaning|Description|Data schema|
|---|---|---|---|
|200|[OK](https://tools.ietf.org/html/rfc7231#section-6.3.1)|none|Inline|

### Responses Data Schema

HTTP Status Code **200**

|Name|Type|Required|Restrictions|Title|description|
|---|---|---|---|---|---|
|» item|object|true|none||none|
|»» description|string|true|none||none|
|»» id|string|true|none||none|
|»» category|string|true|none||none|
|»» end_time|string|true|none||none|
|»» current_price|integer|true|none||none|
|»» condition|string|true|none||none|
|»» seller_id|string|true|none||none|
|»» title|string|true|none||none|
|»» created_at|string|true|none||none|
|»» starting_bid|integer|true|none||none|
|»» increment_amount|integer|true|none||none|
|» images|[string]|true|none||none|
|» my_top_bid|integer|true|none||none|

# Data Schema

