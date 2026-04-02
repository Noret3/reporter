# Reporter

Report generation service with REST API, batch processing and async task queue.

## Requirements

- Docker, Docker Compose
- [Task](https://taskfile.dev/) (task runner)

## Getting Started

```bash
cp .example.env .env
task build
task start
```

API available at: `http://localhost:8439/api/docs`

## Commands

| Command              | Description              |
|----------------------|--------------------------|
| `task build`         | Build project            |
| `task start`         | Start services           |
| `task stop`          | Stop services            |
| `task restart`       | Restart services         |
| `task makemigrations`| Create migration         |