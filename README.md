# URL shortener

A small API that turns a long URL into a six character code, redirects, and counts every visit. Python, Django REST Framework and PostgreSQL. The idea comes from [roadmap.sh](https://roadmap.sh/projects/url-shortening-service).

It's a simple exercise, so I used it to be strict about two things that are easy to get wrong.

**No visit is lost.** The usual way is to read the counter, add one and save it. With 100 visits from 10 threads, that version counted 36. Here the database does the addition, and the test expects 100.

**No code is given twice.** The app doesn't check if a code is free. It tries to save it, and the unique constraint decides. If the code is taken, it tries another one.

## Run it

You need Docker.

```bash
docker compose up
```

```bash
curl -X POST localhost:8000/api/shorten/ \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com/a/long/path"}'
```

## API

| Request | Result |
| --- | --- |
| `POST /api/shorten/` | Creates a code. `400` if it isn't an http or https URL |
| `GET /api/shorten/<code>/` | Details and number of visits. Doesn't count as a visit |
| `PUT /api/shorten/<code>/` | Changes the long URL and keeps the code |
| `DELETE /api/shorten/<code>/` | Deletes it |
| `GET /<code>/` | Redirects and counts the visit |

## Tests

They need PostgreSQL, because the concurrency test means nothing on SQLite.

```bash
docker run -d --rm -p 5432:5432 -e POSTGRES_USER=user \
  -e POSTGRES_PASSWORD=password -e POSTGRES_DB=dbname postgres:17-alpine
cd backend
uv sync
DEBUG=1 uv run python manage.py test
```

## Not included

There are no users and no rate limit, so anyone who can reach the API can change any link. Add both before you put it on the internet.

## Settings

| Variable | Default |
| --- | --- |
| `SECRET_KEY` | None. The app doesn't start without it, unless `DEBUG=1` |
| `DEBUG` | `0` |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1` |
| `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` | See `config/settings/base.py` |

## License

[MIT](LICENSE)
