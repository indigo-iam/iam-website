---
title: IAM account API
---

IAM provides a RESTful API that can be used to manage users, group membership, clients, etc.

IAM implements the following endpoints:

* ```/iam/account/{id}/attributes```, providing access to user attributes
* ```/iam/account/{id}/authorities```, providing access to user authorities/roles
* ```/iam/account/me/clients```, providing access to clients owned by the user
* ```/iam/account/{id}/clients```, providing access to clients owned by a specific user
* ```/iam/account/find/{option}```, searching users by username/label/e-mail/group/certificate subject/authority
* ```/iam/account/me/groups/```, retrieves information about groups associated with the currently authenticated user
* ```/iam/account/{id}/groups/```, enable retrieval of groups associated with a specific user
* ```/iam/account/{id}/groups/{groupId}```, providing access to user groups
* ```/iam/account/{id}/managed-groups```, providing access to groups to which a user is manager
* ```/iam/group/{groupId}/group-managers```, listing managers of a certain group
* ```/iam/account/{id}/labels```, providing access to user account labels
* ```/iam/account/{id}/endTime```, managing user membership end time
* ```/iam/account/me/proxycert```, managing user proxy certificate
* ```/iam/account/search```, listing user accounts
* ```/iam/group/search```, listing all groups

Authentication is required in all the endpoints and the access is based on IAM roles.
Remember that there are three roles in Indigo IAM: Amdin, User, Group Manager.

## Search accounts and groups

Both search endpoints accept `startIndex`, `count`, `filter`, `sortBy` and
`sortDirection`. Use `/iam/account/find/{option}` for the separate
attribute-specific lookups described below. SCIM filter expressions
belong to the SCIM API.

| GET path | Authorization | Sort order |
| --- | --- | --- |
| `/iam/account/search` | `iam:admin.read` or dashboard administrator or reader | `name` (given name then family name), `email` or `creation` |
| `/iam/group/search` | `ROLE_USER` or `iam:admin.read` | Group name regardless of `sortBy` |

For example, find matching accounts and ask for the first ten in
creation order. Set `IAM` to the issuer without a trailing slash.

```sh
curl -fsSG "$IAM/iam/account/search" \
  -H "Authorization: Bearer $READ_TOKEN" \
  --data-urlencode 'filter=Rossi' --data-urlencode 'sortBy=creation' \
  --data-urlencode 'sortDirection=ASC' \
  --data-urlencode 'startIndex=1' --data-urlencode 'count=10'
```

## Who can read or change authorities?

| Request | Authorized caller |
| --- | --- |
| `GET /iam/me/authorities` | Current user with `ROLE_USER` |
| `GET /iam/account/{id}/authorities` | `iam:admin.read`, dashboard administrator or reader, or a manager of a group containing this user |
| `POST /iam/account/{id}/authorities` | `iam:admin.write` or dashboard administrator |
| `DELETE /iam/account/{id}/authorities` | `iam:admin.write` or dashboard administrator |

A group manager's permission to inspect a particular member does not
grant global account search or permission to assign roles. Check the
target membership when diagnosing a denied read. For label and attribute
values IAM 1.16.0 permits spaces and other whitespace except line breaks.

## User attributes

### GET `/iam/account/{id}/attributes`

Retrieves user attributes. The {id} refers to the account identifier.

Requires that the Access Token contains the restricted System Scope `iam:admin.read`, or the token subject is the one represented by the {id}.

```bash
$ curl -s -H "Authorization: Bearer ${AT}" \
  http://localhost:8080/iam/account/80e5fb8d-b7c8-451a-89ba-346ae278a66f/attributes | jq
[
  {
    "name": "Nickname",
    "value": "Test"
  }
]
```

### PUT `/iam/account/{id}/attributes`

Adds attributes to the user account. It can be done directly through the IAM dashboard by clicking on "Set attribute" button in *Attributes* section of the user homepage.

Requires `iam:admin.write` scope.

```bash
$ curl -X PUT -H "Accept: application/json" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer ${AT}" -d @attribute.json \
  http://localhost:8080/iam/account/80e5fb8d-b7c8-451a-89ba-346ae278a66f/attributes
```

where ```attribute.json``` is:

```json
{
   "name":"Nickname",
   "value":"Test"
}
```

### DELETE `/iam/account/{id}/attributes`

Deletes user attribute by adding the query parameter at the end of the endpoint.

Requires `iam:admin.write` scope.

```bash
$ curl -X DELETE -H "Authorization: Bearer ${AT}" \
  http://localhost:8080/iam/account/80e5fb8d-b7c8-451a-89ba-346ae278a66f/attributes?name=Nickname
```

## User roles

### GET `/iam/account/{id}/authorities`

Retrieves user roles. For the available permissions see the authority table above.

```bash
$ curl -s -H "Authorization: Bearer ${AT}" \
  http://localhost:8080/iam/account/80e5fb8d-b7c8-451a-89ba-346ae278a66f/authorities | jq
{
  "authorities": [
    "ROLE_GM:c617d586-54e6-411d-8e38-649677980001",
    "ROLE_USER"
  ]
}
```

The above example shows that the Test User is also a group manager (of group with ```c617d586-54e6-411d-8e38-649677980001``` id).

### POST `/iam/account/{id}/authorities`

Adds an authority to the user.

Requires `iam:admin.write` scope.

```bash
$ curl -X POST -H "Content-Type: application/x-www-form-urlencoded" \
  -H "Authorization: Bearer ${AT}" -d "authority=ROLE_ADMIN" \
  http://localhost:8080/iam/account/80e5fb8d-b7c8-451a-89ba-346ae278a66f/authorities
```

### DELETE `/iam/account/{id}/authorities`

Revokes user authority by specifying the query parameter.

Requires `iam:admin.write` scope.

```bash
$ curl -X DELETE -H "Authorization: Bearer ${AT}" \
  http://localhost:8080/iam/account/80e5fb8d-b7c8-451a-89ba-346ae278a66f/authorities?authority=ROLE_ADMIN
```

## Managed clients

### GET `/iam/account/me/clients`

Retrieves information about clients owned by the currently authenticated user.

```bash
$ curl -s -H "Authorization: Bearer ${AT}" \
  http://localhost:8080/iam/account/me/clients | jq
{
  "totalResults": 1,
  "itemsPerPage": 1,
  "startIndex": 1,
  "Resources": [
    {
      "client_id": "client",
      "client_name": "Test Client",
      "redirect_uris": [
        "https://iam.local.io/iam-test-client/openid_connect_login",
        "http://localhost:9090/iam-test-client/openid_connect_login"
      ],
      "scope": "address phone openid profile offline_access read-tasks attr write-tasks email read:/ write:/",
      "created_at": 1658764288643
    }
  ]
}
```

### GET `/iam/account/{id}/clients`

 Let an admin to retrieve information about clients owned by a different user.

```bash
$ curl -s -H "Authorization: Bearer ${AT}" \
  "http://localhost:8080/iam/account/167e359e-7833-4ce2-9f8b-f035cee39505/clients?count=1&startIndex=1" | jq
{
  "totalResults": 3,
  "itemsPerPage": 1,
  "startIndex": 1,
  "Resources": [
    {
      "client_id": "client",
      "client_name": "Test Client",
      "redirect_uris": [
        "https://iam.local.io/iam-test-client/openid_connect_login",
        "http://localhost:9090/iam-test-client/openid_connect_login"
      ],
      "contacts": [
        "admin@example.com"
      ],
      "grant_types": [
        "authorization_code",
        "refresh_token"
      ],
      "token_endpoint_auth_method": "client_secret_basic",
      "scope": "address openid profile scim:write write-tasks iam:admin.write read:/ phone offline_access read-tasks scim:read iam:admin.read attr email write:/",
      "access_token_validity_seconds": 3600,
      "refresh_token_validity_seconds": 86400,
      "id_token_validity_seconds": 600,
      "reuse_refresh_token": true,
      "dynamically_registered": false,
      "allow_introspection": true,
      "clear_access_tokens_on_refresh": true,
      "require_auth_time": false,
      "created_at": 1776428339265,
      "last_used": "1994-03-21",
      "active": true,
      "up_scoping_enabled": true
    }
  ]
}
```

## Account filtering

### GET `/iam/account/find/{option}`

Filters user information by label, e-mail, username, certificate subject, autority or group/notingroup.

Requires `iam:admin.read` scope.

| Option | Attribute | Value |
| -------- | -------- | -------- |
|   byusername   |   username   | string     |
|   bylabel   |   name   | string     |
|   byemail   |   email   | string     |
|   bycertsubject   |   certificateSubject   | URL-encoded     |
|   byauthority   |   authority   | String |

Examples of the available options:

* byusername

    ```bash
    $ curl -s -H "Authorization: Bearer ${AT}" \
      http://localhost:8080/iam/account/find/byusername?username=test | jq
    {
      "totalResults": 1,
      "itemsPerPage": 10,
      "startIndex": 1,
      "schemas": [
        "urn:ietf:params:scim:api:messages:2.0:ListResponse"
      ],
      "Resources": [
        {
          "id": "80e5fb8d-b7c8-451a-89ba-346ae278a66f",
          "meta": {
            "created": "2022-07-26T13:48:35.442+02:00",
            "lastModified": "2022-07-26T13:48:35.442+02:00",
            "location": "http://localhost:8080/scim/Users/80e5fb8d-b7c8-451a-89ba-346ae278a66f",
            "resourceType": "User"
          ...
      ]
    }
    ```

* bylabel

    ```bash
    $ curl -s -H "Authorization: Bearer ${AT}" \
      http://localhost:8080/iam/account/find/bylabel?name=test
    ```

* byemail

    ```bash
    $ curl -s -H "Authorization: Bearer ${AT}" \
      http://localhost:8080/iam/account/find/byemail?email=test.user@gmail.com
    ```

* bycertsubject

    ```bash
    $ curl -s -H "Authorization: Bearer $AT" \
      http://localhost:8080/iam/account/find/bycertsubject?certificateSubject=CN%3dTest%20User%20test%40infn.it%2cO%3dIstituto%20Nazionale%20di%20Fisica%20Nucleare%2cC%3dIT%2cDC%3dtcs%2cDC%3dterena%2cDC=org
    ```

* byauthority (possible authorities are: `admin`, `user`, `gm:<uuid>`, `reader`, `pre_authenticated`)

    ```bash
    $ curl -s -H "Authorization: Bearer $AT" \
      http://localhost:8080/iam/account/find/byauthority?authority=admin
    ```

* bygroup/{groupId}

    ```bash
    $ curl -s -H "Authorization: Bearer ${AT}" \
      http://localhost:8080/iam/account/find/bygroup/6a384bcd-d4b3-4b7f-a2fe-7d897ada0dd1
    ```

* notingroup/{groupId}

    ```bash
    $ curl -H "Authorization: Bearer ${AT}" \
      http://localhost:8080/iam/account/find/notingroup/6a384bcd-d4b3-4b7f-a2fe-7d897ada0dd1
    ```

## Group

### GET `/iam/account/me/groups`

Retrieves information about groups associated with the currently authenticated user.

```bash
$ curl -s -H "Authorization: Bearer ${AT}" http://localhost:8080/iam/account/me/groups | jq

{
  "totalResults": 2,
  "itemsPerPage": 10,
  "startIndex": 0,
  "Resources": [
    {
      "id": 2,
      "uuid": "6a384bcd-d4b3-4b7f-a2fe-7d897ada0dd1",
      "name": "Analysis",
      "description": "The analysis group",
      "parentGroup": null,
      "childrenGroups": [],
      "labels": [],
      "joiningDate": null,
      "scopePoliciesDescription": []
    },
    {
      "id": 1,
      "uuid": "c617d586-54e6-411d-8e38-64967798fa8a",
      "name": "Production",
      "description": "The production group",
      "parentGroup": null,
      "childrenGroups": [],
      "labels": [],
      "joiningDate": null,
      "scopePoliciesDescription": []
    }
  ]
}
```

### GET `/iam/account/{id}/groups`

Enable Admin to retrieve groups associated with a specific user.

```bash
$ curl -s -H "Authorization: Bearer ${AT}" http://localhost:8080/iam/account/167e359e-7833-4ce2-9f8b-f035cee39505/groups | jq

{
  "totalResults": 2,
  "itemsPerPage": 10,
  "startIndex": 0,
  "Resources": [
    {
      "id": 2,
      "uuid": "6a384bcd-d4b3-4b7f-a2fe-7d897ada0dd1",
      "name": "Analysis",
      "description": "The analysis group",
      "parentGroup": null,
      "childrenGroups": [],
      "labels": [],
      "joiningDate": null,
      "scopePoliciesDescription": []
    },
    {
      "id": 1,
      "uuid": "c617d586-54e6-411d-8e38-64967798fa8a",
      "name": "Production",
      "description": "The production group",
      "parentGroup": null,
      "childrenGroups": [],
      "labels": [],
      "joiningDate": null,
      "scopePoliciesDescription": []
    }
  ]
}
```

## Group members

### POST `/iam/account/{id}/groups/{groupId}`

Adds user to a group. It can be done directly through the IAM dashboard as explained [here][group membership section].

Requires `iam:admin.write` scope.

```bash
$ curl -X POST -H "Content-Type: application/x-www-form-urlencoded" \
  -H "Authorization: Bearer ${AT}" \
  http://localhost:8080/iam/account/80e5fb8d-b7c8-451a-89ba-346ae278a66f/groups/c617d586-54e6-411d-8e38-649677980004
```

### DELETE `/iam/account/{id}/groups/{groupId}`

Removes user from a specific group.

Requires `iam:admin.write` scope.

```bash
$ curl -X DELETE -H "Authorization: Bearer ${AT}" \
  http://localhost:8080/iam/account/80e5fb8d-b7c8-451a-89ba-346ae278a66f/groups/c617d586-54e6-411d-8e38-649677980004
```

## Group managers

### GET `/iam/account/{id}/managed-groups`

Lists the user's managed and not managed groups.

Requires that the Access Token contains the restricted System Scope `iam:admin.read`, or the token subject is the one represented by the {id}.

```bash
$ curl -s -H "Authorization: Bearer ${AT}" \
  http://localhost:8080/iam/account/80e5fb8d-b7c8-451a-89ba-346ae278a66f/managed-groups | jq
{
  "id": "80e5fb8d-b7c8-451a-89ba-346ae278a66f",
  "username": "test",
  "managedGroups": [
    {
      "name": "Test-001",
      "id": "c617d586-54e6-411d-8e38-649677980001",
      "description": null,
      "parent": null
    }
  ],
  "unmanagedGroups": [
    ...
  ]
}
```

### POST `/iam/account/{id}/managed-groups/{groupId}`

Gives a user represented by {id} `ROLE_GM` privileges of the group identified by {groupId}.

Requires `iam:admin.write` scope.

```bash
$ curl -X POST -H "Content-Type: application/x-www-form-urlencoded" \
  -H "Authorization: Bearer ${AT}" \
  http://localhost:8080/iam/account/80e5fb8d-b7c8-451a-89ba-346ae278a66f/managed-groups/c617d586-54e6-411d-8e38-649677980004
```


### DELETE `/iam/account/{id}/managed-groups/{groupId}`

Removes a group manager from a certain group.

Requires `iam:admin.write` scope.

```bash
$ curl -X DELETE -H "Authorization: Bearer ${AT}" \
  http://localhost:8080/iam/account/80e5fb8d-b7c8-451a-89ba-346ae278a66f/managed-groups/c617d586-54e6-411d-8e38-649677980004
```

### GET `/iam/group/{groupId}/group-managers`

Shows the information of managers in a certain group.

Requires that the Access Token contains the restricted System Scope `iam:admin.read`, or `ROLE_GM` privileges of the group identified by {groupId}.

```bash
$ curl -s -H "Authorization: Bearer ${AT}" \
  http://localhost:8080/iam/group/c617d586-54e6-411d-8e38-649677980004/group-managers
[
  {
    "id": "80e5fb8d-b7c8-451a-89ba-346ae278a66f",
    "meta": {
      "created": "2022-07-26T13:48:35.442+02:00",
      "lastModified": "2022-07-26T18:19:03.786+02:00",
      "location": "http://localhost:8080/scim/Users/80e5fb8d-b7c8-451a-89ba-346ae278a66f",
      "resourceType": "User"
    },
    "schemas": [
      "urn:ietf:params:scim:schemas:core:2.0:User",
      "urn:indigo-dc:scim:schemas:IndigoUser"
    ],
    "userName": "test",
    "name": {
      "familyName": "User",
      "formatted": "Test User",
      "givenName": "Test"
    },
    ...
  }
]
```

## Account labels

### GET `/iam/account/{id}/labels`

Shows the user account labels.

Requires that the Access Token contains the restricted System Scope `iam:admin.read`, or the token subject is the one represented by the {id}.

```bash
$ curl -s -H "Authorization: Bearer ${AT}" \
  http://localhost:8080/iam/account/80e5fb8d-b7c8-451a-89ba-346ae278a66f/labels
[
  {
    "prefix": "hr.cern",
    "name": "status",
    "value": "VO_MEMBER"
  }
]
```

### PUT `/iam/account/{id}/labels`

Adds labels to user account.

Requires `iam:admin.write` scope.

```bash
$ curl -X PUT -H "Content-Type: application/json" \
  -H "Authorization: Bearer ${AT}" -d @labels.json \
  http://localhost:8080/iam/account/80e5fb8d-b7c8-451a-89ba-346ae278a66f/labels
```

where `labels.json` is:

```json
{
  "prefix": "hr.cern",
  "name": "status",
  "value": "VO_MEMBER"
}
```

Only the `name` is __required__ and must

* start with a letter
* contain only letters, digits, `.`, `_` or `-`

The `prefix`, instead, must

* consist of one or more labels separated by dots; each label must
  * start and end with a letter or digit
  * contain only letters, digits or `-`
  * be between 1 and 63 characters long
* end with a dot followed by 2 to 6 letters (e.g. `.org`, `.it`, etc.)

### DELETE `/iam/account/{id}/labels`

Deletes an account label by specifying the label name and the label prefix (if present).

Requires `iam:admin.write` scope.

```bash
$ curl -X DELETE -H "Authorization: Bearer ${AT}" \
  http://localhost:8080/iam/account/80e5fb8d-b7c8-451a-89ba-346ae278a66f/labels \
  -d name=status -d prefix="hr.cern"
```

## User account expiration time

### PUT `/iam/account/{id}/endTime`

Adds/changes the membership end time of the user. It can be done directly through the IAM dashboard 
by clicking on "Change membership end time" button in the user homepage.

Requires `iam:admin.write` scope.

```bash
$ curl -X PUT -d @endTime.json \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer ${AT}" \
  http://localhost:8080/iam/account/80e5fb8d-b7c8-451a-89ba-346ae278a66f/endTime
```

where ```endTime.json``` is:

```json
{
   "endTime":"2022-08-06T02:00:00.000+02:00"
}
```

## Proxy certificate

### PUT `/iam/account/me/proxycert`

Adds user proxy certificate. It can be done directly through the IAM dashboard 
by clicking on "Add managed proxy certificate" button 
appearing on the user homepage after uploading the X.509 certificate.

When using curl commands, it requires the restricted System Scope `iam:admin.write` in the Access Token.

```bash
$ curl -i -X PUT -d @proxy.json \
  -H "Authorization: Bearer ${AT}" \
  -H "Content-Type: application" \
  http://localhost:8080/iam/account/me/proxycert
```

where `proxy.json` includes only the *certificate_chain* key:

```json
{"certificate_chain":"-----BEGIN CERTIFICATE-----\nMIIFGT...FlCU=\n-----END CERTIFICATE-----"}
```

## List accounts and groups

### GET `/iam/account/search`

Shows a list of IAM accounts.

Requires `iam:admin.read` scope.

Possible search parameters are:

* name
* username
* email
* Id
* subjectDn from a possible X.509 certificate

Given that no query parameters have been added, then the first 10 users will be returned. 
Pagination is not session-based, so one can never assume repeatable results. The pagination follows the one described in [Scim-api][Scim-pagination] with the addition of sorting the results in an ascending or descending order using the email addresses, the creation time or the name as a way of sorting.

The following query parameters are available:

| Parameter         | Description                                                                                                                              | Default value |
| ----------------- | ---------------------------------------------------------------------------------------------------------------------------------------- | ------------- |
|   startIndex      |   The 1-based index of the first search result.                                                                                          | 1             |
|   count           |   Non-negative Integer. Specifies the desired maximum number of search results per page.                                                 | 10            |
|   filter          |   String used to search for account attribute values. Attributes are: email, subjectDn of a X.509 certificate, username, Id, and name.   | None.         |
|   sortBy          |   Determines what attribute to sort the results by. Attributes are: creation, email and name.                                            | name          |
|   sortDirection   |   Determines the ordering strategy. Options are: asc and desc                                                                            | asc           |

<br />

The example below returns the first 10 users.

```bash
$ curl -s -H "Authorization: Bearer ${AT}" \
  http://localhost:8080/iam/account/search
{
  "totalResults": 254,
  "itemsPerPage": 10,
  "startIndex": 1,
  "Resources": [
    {
      "id": "73f16d93-2441-4a50-88ff-85360d78c6b5",
      "meta": {
        "created": "2022-09-21T17:20:14.034+02:00",
        "lastModified": "2022-09-21T17:20:14.034+02:00",
        "location": "http://localhost:8080/scim/Users/73f16d93-2441-4a50-88ff-85360d78c6b5",
        "resourceType": "User"
      },
      "userName": "admin",
      "name": {
        "familyName": "User",
        "formatted": "Admin User",
        "givenName": "Admin"
      },
      "displayName": "admin",
      "active": true,
      "emails": [
        {
          "type": "work",
          "value": "1_admin@iam.test",
          "primary": true
        }
      ]
    },
    ...
```

The following example returns the first 5 users who have one of the above filter attributes containing “@iam” in descending order by name (the implicit sorting attribute is name).

    search?filter=@iam&count=5&sortDirection=desc

```text
{
  "totalResults": 7,
  "itemsPerPage": 5,
  "startIndex": 1,
  "Resources": [
    {
      "id": "80e5fb8d-b7c8-451a-89ba-346ae278a66f",
      "meta": {
        "created": "2025-07-17T15:27:16.436+02:00",
        "lastModified": "2025-07-17T15:27:16.436+02:00",
        "location": "http://localhost:8080/scim/Users/80e5fb8d-b7c8-451a-89ba-346ae278a66f",
        "resourceType": "User"
      },
      "userName": "test",
      "name": {
        "familyName": "User",
        "formatted": "Test User",
        "givenName": "Test"
      },
      "displayName": "test",
      "active": true,
      "emails": [
        {
          "type": "work",
          "value": "test@iam.test",
          "primary": true
        }
      ],
      "groups": [
        {
          "display": "Production",
          "value": "c617d586-54e6-411d-8e38-64967798fa8a",
          "$ref": "http://localhost:8080/scim/Groups/c617d586-54e6-411d-8e38-64967798fa8a"
        },
        {
          "display": "Analysis",
          "value": "6a384bcd-d4b3-4b7f-a2fe-7d897ada0dd1",
          "$ref": "http://localhost:8080/scim/Groups/6a384bcd-d4b3-4b7f-a2fe-7d897ada0dd1"
        }
      ]
    },
    {
      "id": "467c882e-90da-11ec-b909-0242ac120002",
      "meta": {
        "created": "2025-07-17T15:27:16.436+02:00",
        "lastModified": "2025-07-17T15:27:16.436+02:00",
        "location": "http://localhost:8080/scim/Users/467c882e-90da-11ec-b909-0242ac120002",
        "resourceType": "User"
      },
      "userName": "test-with-mfa",
      "name": {
        "familyName": "MFA",
        "formatted": "Test MFA",
        "givenName": "Test"
      },
      "displayName": "test-with-mfa",
      "active": true,
      "emails": [
        {
          "type": "work",
          "value": "testwithmfa@iam.test",
          "primary": true
        }
      ]
    },
    ... 
  ]
}
```

The following example returns the users who have one of the aforementioned filtering attributes containing the value "CN=test2,O=IGI,C=IT":

    search?filter=CN=test2,O=IGI,C=IT

```json
{
  "totalResults": 1,
  "itemsPerPage": 1,
  "startIndex": 1,
  "Resources": [
    {
      "id": "73f16d93-2441-4a50-88ff-85360d78c6b5",
      "meta": {
        "created": "2025-07-17T15:27:15.263+02:00",
        "lastModified": "2025-07-17T15:27:15.263+02:00",
        "location": "http://localhost:8080/scim/Users/73f16d93-2441-4a50-88ff-85360d78c6b5",
        "resourceType": "User"
      },
      "userName": "admin",
      "name": {
        "familyName": "User",
        "formatted": "Admin User",
        "givenName": "Admin"
      },
      "displayName": "admin",
      "active": true,
      "emails": [
        {
          "type": "work",
          "value": "1_admin@iam.test",
          "primary": true
        }
      ]
    }
  ]
}
```

[Scim-pagination]: https://indigo-iam.github.io/v/v1.12.0/docs/reference/api/scim-api/#pagination

### GET `/iam/group/search`

Shows the list of IAM groups.

Access granted to all IAM users or `iam:admin.read` scope.

```bash
$ curl -s -H "Authorization: Bearer ${AT}" \
  http://localhost:8080/iam/group/search
{
  "totalResults": 22,
  "itemsPerPage": 10,
  "startIndex": 1,
  "Resources": [
    {
      "id": "6a384bcd-d4b3-4b7f-a2fe-7d897ada0dd1",
      "meta": {
        "created": "2022-09-21T17:20:15.478+02:00",
        "lastModified": "2022-09-21T17:20:15.478+02:00",
        "location": "http://localhost:8080/scim/Groups/6a384bcd-d4b3-4b7f-a2fe-7d897ada0dd1",
        "resourceType": "Group"
      },
      "displayName": "Analysis",
      "urn:indigo-dc:scim:schemas:IndigoGroup": {
        "parentGroup": null,
        "description": "The analysis group",
        "labels": null
      }
    },
    ...
```

Filtering is performed via the `filter` query parameter, which accepts
either a group UUID or name, e.g.:

```bash
$ curl -s -H "Authorization: Bearer ${AT}" \
  http://localhost:8080/iam/group/search?filter=Analysis \
  # or http://localhost:8080/iam/group/search?filter=6a384bcd-d4b3-4b7f-a2fe-7d897ada0dd1
{
  "totalResults": 1,
  "itemsPerPage": 1,
  "startIndex": 1,
  "Resources": [
    {
      "id": "6a384bcd-d4b3-4b7f-a2fe-7d897ada0dd1",
      "meta": {
        "created": "2022-09-21T17:20:15.478+02:00",
        "lastModified": "2022-09-21T17:20:15.478+02:00",
        "location": "http://localhost:8080/scim/Groups/6a384bcd-d4b3-4b7f-a2fe-7d897ada0dd1",
        "resourceType": "Group"
      },
      "displayName": "Analysis",
      "urn:indigo-dc:scim:schemas:IndigoGroup": {
        "parentGroup": null,
        "description": "The analysis group",
        "labels": null
      }
    }
  ]
}
```

[group membership section]: {{< ref "/docs/tasks/administration/group-management/#managing-membership-for-a-group" >}}
