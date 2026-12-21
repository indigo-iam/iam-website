---
title: "User editable fields"
linkTitle: "User editable fields"
weight: 6
---

Since IAM 1.16.0 the default self-service fields are the given name
and family name. An existing site override takes precedence.

```yaml
iam:
  user-profile:
    editable-fields:
      - name
      - surname
```

To restore the earlier behaviour, explicitly configure the complete list:

```yaml
iam:
  user-profile:
    editable-fields: [name, surname, email, picture]
```

Review whether local changes are appropriate for attributes obtained from
an external identity provider. Removing a field restricts self-service
updates. On `/scim/Me` an administrator can still replace their own email
address or replace or remove their picture.

External configuration can be managed by placing directives as shown above in a
[custom configuration
file][custom-config-file].

[custom-config-file]: {{< ref "/docs/reference/configuration/#overriding-default-configuration-templates" >}}
