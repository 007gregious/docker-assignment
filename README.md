# Love Calculator – Docker Assignment

A small Flask web application that calculates a playful compatibility score for two names and stores the calculation history in PostgreSQL.

> The score is randomly generated for entertainment; it is not a real compatibility assessment.

## Architecture

- **app**: Flask web application, exposed on host port `5000`.
- **db**: PostgreSQL 16 database, reachable by the app using the Compose service name `db`.
- **postgres_data**: named Docker volume mounted at `/var/lib/postgresql/data`.
- **love-network**: user-defined bridge network created by Docker Compose.

## Prerequisites

- Docker Desktop (or Docker Engine) with the Compose plugin
- A Docker Hub account
- Git

## Build and start with Docker Compose

```bash
docker compose up --build -d
```

Open [http://localhost:5000](http://localhost:5000), enter two names, and submit the form.

Check the services and logs:

```bash
docker compose ps
docker compose logs -f app
docker compose logs -f db
```

## How the Docker volume provides persistence

The Compose file declares a named volume called `postgres_data` and mounts it inside the PostgreSQL container at `/var/lib/postgresql/data`, where PostgreSQL stores its database files. The data is stored outside the writable layer of the database container. Therefore, stopping, removing, or recreating the container does not remove the named volume.

## How containers communicate

Compose creates a project network named `docker-assignment_love-network`. Both services join that network. The Flask app connects to PostgreSQL using hostname `db` and port `5432`. Docker's internal DNS resolves `db` to the database container. The database port does not need to be published to the host for the app to reach it.

## Services in Docker Compose

| Service | Purpose | Ports |
| --- | --- | --- |
| `app` | Flask web application | Host `5000` → container `5000` |
| `db` | PostgreSQL database | Internal `5432` |

The `app` service waits for the database health check to pass before starting. The database data is persisted in `postgres_data`.

## Useful verification commands

```bash
docker images
docker compose images
docker compose ps
docker volume ls
docker network ls
docker network inspect docker-assignment_love-network
```

To stop the application while preserving database data:

```bash
docker compose down
```

To stop the application and delete its database volume (destructive):

```bash
docker compose down -v
```

## Assignment submission

- **Full Name:** [Your full name]
- **GitHub Repository:** https://github.com/YOUR_GITHUB_USERNAME/docker-assignment
- **Docker Hub Repository:** https://hub.docker.com/r/YOUR_DOCKERHUB_USERNAME/love-calculator
- **Application Description:** Flask Love Calculator that stores calculation history in PostgreSQL.
- **Docker Compose Status:** [Running successfully after verification]
- **Screenshots:** Included in the `screenshots/` directory.

### Brief explanation

1. **How did you use Docker volumes?**  
   I used a named volume, `postgres_data`, mounted to PostgreSQL's data directory. It keeps database records persistent even when the database container is removed and recreated, provided the volume itself is not deleted.

2. **How did you configure Docker networking?**  
   I placed both services on a user-defined bridge network called `love-network`. The Flask container connects to PostgreSQL through the service hostname `db` on port `5432`.

3. **What services did you define in Docker Compose?**  
   I defined an `app` service for the Flask web application and a `db` service for PostgreSQL. Compose configures their network, environment variables, startup dependency, port mapping, and persistent volume.

4. **What did you learn from this assignment?**  
   I learned how to package a Python application into a Docker image, run multi-container applications with Docker Compose, persist database data using named volumes, enable container communication through Docker networking, and publish an image to Docker Hub.
