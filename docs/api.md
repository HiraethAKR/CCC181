# Expect The Unexpected — REST API Reference (`/api/v1`)

Base URL (local development): `http://127.0.0.1:5000/api/v1`

## Endpoints overview

| Method and path | Purpose | Success | Errors | Requirement |
| --- | --- | --- | --- | --- |
| `GET /api/v1/services` | List active categories | 200 | 405 | FR-12 |
| `POST /api/v1/services` | Create a category | 201 | 400, 409, 422 | FR-12 |
| `PATCH /api/v1/services/{id}` | Rename or switch a category on or off | 200 | 400, 404, 409, 422 | FR-12 |
| `POST /api/v1/services/{id}/warn-next` | Warn the soonest-ending active trial in a category | 200 | 404, 409 | FR-06 |
| `GET /api/v1/trials` | List trials, filtered by status/category and paged | 200 | 400 | FR-04, FR-05 |
| `POST /api/v1/trials` | Log a new free trial | 201 | 400, 409, 422 | FR-01, FR-13 |
| `GET /api/v1/trials/{id}` | Get one trial with email, category, and position in line | 200 | 404 | FR-02, FR-03 |
| `PATCH /api/v1/trials/{id}` | Change trial status (`warned`, `canceled`, `charged`) | 200 | 400, 404, 409, 422 | FR-06, FR-07, FR-08 |
| `DELETE /api/v1/trials/{id}` | Permanently delete a mistaken `active` or `warned` trial | 204 | 404, 409 | FR-11 |

## Error format

Every API error (`400`, `404`, `405`, `409`, `422`, `500`) uses the same JSON shape:

```json
{
  "status": 422,
  "title": "Invalid trial.",
  "errors": {
    "price": "Enter an amount greater than 0."
  }
}
```

## Allowed trial status changes (`PATCH /api/v1/trials/{id}`)

| Current status | Allowed next statuses |
| --- | --- |
| `active` | `warned`, `canceled`, `charged` |
| `warned` | `canceled`, `charged` |
| `canceled` | None (`409 Conflict`) |
| `charged` | None (`409 Conflict`) |

---

## Categories (`/services`)

### GET /api/v1/services

List all active categories, sorted alphabetically by name.

**200 OK**

```json
[
  { "active": true, "id": 1, "name": "Design & Productivity" },
  { "active": true, "id": 4, "name": "Mobile Games" },
  { "active": true, "id": 3, "name": "Reading Apps" },
  { "active": true, "id": 2, "name": "Streaming & Entertainment" }
]
```

**405 Method Not Allowed** *(e.g. `DELETE /api/v1/services`)*

```json
{
  "status": 405,
  "title": "Method Not Allowed"
}
```

---

### POST /api/v1/services

Create a new category.

**Request body**

```json
{
  "name": "Cloud Storage"
}
```

**201 Created** · `Location: /api/v1/services`

```json
{
  "active": true,
  "id": 5,
  "name": "Cloud Storage"
}
```

**409 Conflict** *(duplicate category name)*

```json
{
  "status": 409,
  "title": "A category named \"Cloud Storage\" already exists."
}
```

**422 Unprocessable Entity** *(missing or overly long name)*

```json
{
  "status": 422,
  "title": "Invalid category.",
  "errors": {
    "name": "Required, up to 60 characters."
  }
}
```

---

### PATCH /api/v1/services/{id}

Rename a category and/or switch it on or off (`active`: `true` or `false`).

**Path parameters:** `id` (integer) — category ID.

**Request body** *(provide `name`, `active`, or both)*

```json
{
  "active": false
}
```

**200 OK**

```json
{
  "active": false,
  "id": 5,
  "name": "Cloud Storage"
}
```

**404 Not Found**

```json
{
  "status": 404,
  "title": "Not Found"
}
```

---

### POST /api/v1/services/{id}/warn-next

Atomically warn the soonest-ending `active` trial in a category using `FOR UPDATE SKIP LOCKED`. Safe when two clients call it simultaneously.

**Path parameters:** `id` (integer) — category ID.

**200 OK**

```json
{
  "app_name": "Canva Pro",
  "created_at": "2026-12-10T23:33:05.140000+00:00",
  "email": "bea@school.edu",
  "end_date": "2026-12-20",
  "id": 1,
  "in_line": 1,
  "payment_method": "gcash",
  "position": 1,
  "price": 800.0,
  "service": "Design & Productivity",
  "service_id": 1,
  "status": "warned"
}
```

**409 Conflict** *(no active trials left in that category)*

```json
{
  "status": 409,
  "title": "No active trials left to warn in this category."
}
```

---

## Trials (`/trials`)

### GET /api/v1/trials

List trials in stable order (`end_date, id`) with filtering and pagination.

**Query parameters**
- `status` (optional, default `active`): one of `active`, `warned`, `canceled`, `charged`
- `service_id` (optional integer): filter by category ID
- `limit` (optional integer, default `20`, range `1–100`)
- `offset` (optional integer, default `0`, minimum `0`)

**200 OK** *(example: `GET /api/v1/trials?status=active&limit=10&offset=0`)*

```json
{
  "items": [
    {
      "app_name": "Canva Pro",
      "created_at": "2026-12-10T23:33:05.140000+00:00",
      "email": "bea@school.edu",
      "end_date": "2026-12-20",
      "id": 1,
      "in_line": 1,
      "payment_method": "gcash",
      "position": 1,
      "price": 800.0,
      "service": "Design & Productivity",
      "service_id": 1,
      "status": "active"
    }
  ],
  "limit": 10,
  "offset": 0,
  "total": 1
}
```

**400 Bad Request** *(unknown status, e.g. `?status=nope`)*

```json
{
  "status": 400,
  "title": "Unknown status 'nope'."
}
```

---

### POST /api/v1/trials

Log a new free trial. Reuses an existing user row for the same lowercased email (`NFR-02`).

**Request body**

```json
{
  "app_name": "Canva Pro",
  "email": "bea@school.edu",
  "service_id": 1,
  "payment_method": "gcash",
  "price": 800,
  "end_date": "2026-12-20"
}
```

**201 Created** · `Location: /api/v1/trials/1`

```json
{
  "app_name": "Canva Pro",
  "created_at": "2026-12-10T23:33:05.140000+00:00",
  "email": "bea@school.edu",
  "end_date": "2026-12-20",
  "id": 1,
  "in_line": 1,
  "payment_method": "gcash",
  "position": 1,
  "price": 800.0,
  "service": "Design & Productivity",
  "service_id": 1,
  "status": "active"
}
```

**422 Unprocessable Entity** *(validation errors per field)*

```json
{
  "errors": {
    "app_name": "Required, up to 80 characters.",
    "email": "Enter a valid email address (up to 120 characters).",
    "end_date": "End date cannot be in the past.",
    "payment_method": "Must be one of ['card', 'gcash', 'maya', 'other'].",
    "price": "Enter an amount greater than 0.",
    "service_id": "No active category with that id."
  },
  "status": 422,
  "title": "Invalid trial."
}
```

**400 Bad Request** *(non-JSON body)*

```json
{
  "status": 400,
  "title": "Body must be a JSON object."
}
```

---

### GET /api/v1/trials/{id}

Return a single trial including account email, category name, and its current position in its category (`null` once canceled or charged).

**Path parameters:** `id` (integer) — trial ID.

**200 OK**

```json
{
  "app_name": "Canva Pro",
  "created_at": "2026-12-10T23:33:05.140000+00:00",
  "email": "bea@school.edu",
  "end_date": "2026-12-20",
  "id": 1,
  "in_line": 1,
  "payment_method": "gcash",
  "position": 1,
  "price": 800.0,
  "service": "Design & Productivity",
  "service_id": 1,
  "status": "active"
}
```

**404 Not Found**

```json
{
  "status": 404,
  "title": "Not Found"
}
```

---

### PATCH /api/v1/trials/{id}

Update a trial's status following the allowed transition rules.

**Path parameters:** `id` (integer) — trial ID.

**Request body**

```json
{
  "status": "canceled"
}
```

**200 OK**

```json
{
  "app_name": "Canva Pro",
  "created_at": "2026-12-10T23:33:05.140000+00:00",
  "email": "bea@school.edu",
  "end_date": "2026-12-20",
  "id": 1,
  "in_line": null,
  "payment_method": "gcash",
  "position": null,
  "price": 800.0,
  "service": "Design & Productivity",
  "service_id": 1,
  "status": "canceled"
}
```

**409 Conflict** *(disallowed transition, e.g. `canceled` → `active`)*

```json
{
  "status": 409,
  "title": "Cannot go from canceled to active."
}
```

---

### DELETE /api/v1/trials/{id}

Permanently delete a trial that was logged by mistake. Only allowed while the trial is `active` or `warned` (`FR-11`).

**Path parameters:** `id` (integer) — trial ID.

**204 No Content** *(empty body)*

**409 Conflict** *(trying to delete a `canceled` or `charged` trial)*

```json
{
  "status": 409,
  "title": "Trial #1 is canceled, so it stays on record."
}
```