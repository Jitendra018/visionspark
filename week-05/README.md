# Week 5: Flask task API

A local learning API that demonstrates HTTP methods, JSON validation, Basic authentication, ownership checks, and consistent response codes. Task data lives in the Flask process memory and is cleared whenever the process restarts. The credentials and data are synthetic.

## Contract

| Request | Result |
| --- | --- |
| `GET /tasks?done=true&limit=20` | `200`, the signed-in user's tasks; `done` and `limit` are optional |
| `POST /tasks` with `{"title":"Revise SQL"}` | `201`, created task and `Location` header |
| `GET /tasks/1` | `200`, owned task |
| `PATCH /tasks/1` with `{"done":true}` | `200`, updated task; repeated assignment is safe |
| `DELETE /tasks/1` | `204`, no response body |
| Protected route without valid credentials | `401`, with a Basic challenge |
| Unknown or another user's task | `404`, `{"error":"not_found",...}` |
| Invalid JSON shape, fields, or query | `400`, stable `error` code and message |

All successful task representations include `id`, `title`, `owner`, and `done`. The `owner` is assigned from the authenticated identity and cannot be set by the client. Authentication runs before request-body validation, so an unauthenticated malformed POST receives `401`.

## Setup

Use Python 3.11 or newer. From this folder:

```console
python -m venv .venv
```

PowerShell:

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m unittest discover -s tests -v
.venv\Scripts\python.exe app.py
```

macOS/Linux: activate `.venv` with `source .venv/bin/activate`, then run `python -m pip install -r requirements.txt`, `python -m unittest discover -s tests -v`, and `python app.py`.

The server binds to `127.0.0.1:5000`. Default local demo accounts are `student` / `local-demo-only` and `reviewer` / `reviewer-local-only`. Set `DEMO_PASSWORD` and `DEMO_PASSWORD_REVIEWER` before starting it to replace their passwords. Passwords are hashed with Werkzeug and never included in task responses. Basic credentials must only be sent over HTTPS outside local loopback demonstrations.

## Try it with curl

Use `curl.exe` on Windows PowerShell to select the executable rather than PowerShell's historical `curl` alias:

```console
curl.exe -i -u student:local-demo-only http://127.0.0.1:5000/tasks
curl.exe -i -u student:local-demo-only -H "Content-Type: application/json" --data '{"title":"Revise SQL"}' http://127.0.0.1:5000/tasks
curl.exe -i -u student:local-demo-only -X PATCH -H "Content-Type: application/json" --data '{"done":true}' http://127.0.0.1:5000/tasks/1
curl.exe -i -u reviewer:reviewer-local-only http://127.0.0.1:5000/tasks/1
curl.exe -i -u student:local-demo-only -X DELETE http://127.0.0.1:5000/tasks/1
```

The second user's request to task 1 returns `404`. The exact JSON `id` depends on prior requests because IDs increment during the process lifetime.

## Design and limitations

`app.py` is an application factory and registers a task blueprint. `auth.py` hashes configured passwords and adds the authenticated username to protected route calls. `tasks.py` validates query parameters, JSON objects, titles, and Boolean updates. Task ownership is checked for every item operation. `templates/status.html` provides a public server-rendered status page.

The in-memory store is for route practice only: separate WSGI worker processes do not share it, and restart loses tasks. This demo does not include registration, persistent storage, rate limiting, production session/token handling, or CSRF controls for cookie authentication. Debug mode is not enabled. Do not expose this sample server publicly.

## Verification evidence

Run `python -m unittest discover -s tests -v`. The tests cover create/list/update/delete, idempotent `done` assignment, authentication precedence, invalid JSON and field types, cross-user isolation, filtering, page size validation, and the public status page. Execution could not be completed in the authoring environment: no project `.venv` exists, and Windows denied access when launching the registered Python 3.12 interpreter (`py -3.12`).
