# SmallWorld DevOps & Cybersecurity Assessment

## 1. Project Overview

This project implements a secure asynchronous task-processing API using Django REST Framework, Celery, and Redis.

The API accepts task submissions, validates user input, queues processing jobs, and allows authenticated users to retrieve their task status and results.

The project also demonstrates containerization, automated testing, CI/CD, and AWS infrastructure planning with Terraform.

## 2. Architecture

**Application components**

- **Django REST Framework:** Provides the HTTP API and authentication.
- **Celery:** Executes asynchronous background tasks.
- **Redis:** Acts as the Celery message broker and result backend.
- **SQLite:** Stores application records in the local assessment setup.
- **Docker Compose:** Runs the API, worker, and Redis as separate services.
- **GitHub Actions:** Runs automated tests and builds the Docker image.
- **Terraform:** Defines an example AWS infrastructure configuration.

### Request flow

1. A client authenticates and submits a task.
2. Django validates the request and records the task owner.
3. Django queues the task through Celery.
4. Redis transports the task to the Celery worker.
5. The worker processes the task and updates its database record.
6. The authenticated owner retrieves the task status and result.

## 3. Running the Application

### Prerequisites

- Python 3.12
- Docker and Docker Compose
- Git

### Environment configuration

Create a `.env` file using `.env.example` as a reference.

Configure the required environment variables, including:

- `SECRET_KEY`
- `DEBUG`
- `ALLOWED_HOSTS`
- `REDIS_URL`


### Start with Docker Compose

```bash
docker compose up --build -d
```

Check the services:

```bash
docker compose ps
```

View logs:

```bash
docker compose logs api
docker compose logs worker
docker compose logs redis
```

The API is available at:

`http://localhost:8001`

### Create an API user

```bash
docker compose exec api python manage.py createsuperuser
```

## 4. API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/token/` | Obtain an authentication token |
| POST | `/api/process/` | Submit a task |
| GET | `/api/status/<task_id>/` | Retrieve task status |

### Authentication

Protected endpoints require token authentication:

```http
Authorization: Token YOUR_TOKEN
```

### Submit a task

```json
{
  "email": "test@example.com",
  "message": "Process this message"
}
```

A successful submission returns HTTP `202 Accepted` with a task ID and initial status.

### Retrieve task status

```http
GET /api/status/YOUR_TASK_ID/
```

The response includes the task ID, email, status, result, and timestamps.

## 5. Security Measures

### Authentication

The API requires authentication for task submission and status retrieval.

### Task ownership

Every task is associated with its authenticated owner.

The status endpoint filters records by both task ID and owner. A different authenticated user receives HTTP `404 Not Found` when attempting to retrieve another user's task.

### Input validation

The serializer validates email addresses and rejects empty or whitespace-only messages.

### Secrets management

Environment variables are used for configuration. Actual `.env` files are excluded from version control.

### Redis access

In the local Docker Compose environment, Redis is accessed through the internal Docker network.

For the proposed AWS deployment, Redis is placed in private subnets and its security group permits access only from the application security group on port 6379.

### Least privilege

The Terraform example defines an ECS task execution role with permission to retrieve the required secret from AWS Secrets Manager.

## 6. Automated Testing

The Django test suite covers:

- Successful task submission.
- Invalid email and blank-message validation.
- Authenticated task status retrieval.
- Prevention of access to another user's task.

The Celery dispatch is mocked in the submission unit test. Separately, the Docker-based integration test verified that a submitted task was received and processed by the running worker.

## 7. Docker Services

Docker Compose defines three separate services:

| Service | Responsibility |
|---|---|
| API | Handles HTTP requests |
| Worker | Processes asynchronous jobs |
| Redis | Provides Celery messaging and result backend |

A named Docker volume persists the SQLite database across container restarts.

**Limitation:** SQLite is suitable for this local assessment demonstration. A production deployment should use a managed database such as Amazon RDS PostgreSQL rather than SQLite shared between application containers.

## 8. CI/CD Pipeline

GitHub Actions runs on pushes and pull requests targeting `main`.

The workflow:

1. Checks out the repository.
2. Sets up Python 3.12.
3. Starts Redis as a CI service.
4. Installs dependencies.
5. Runs Django automated tests.
6. Builds the Docker image.

The Docker image is tagged using the Git commit SHA:

```bash
smallworld-task-service:${GITHUB_SHA}
```

This makes each build traceable to its source commit.

### Deployment approval

Before production deployment:

1. CI must pass.
2. A reviewer checks the changes and build.
3. An authorized person approves the production deployment.
4. The approved immutable image tag is deployed.

### Rollback

If a release causes increased errors or failed health checks:

1. Stop or halt the problematic release.
2. Redeploy the previous known-good image tag.
3. Verify API health and task processing.
4. Review logs and communicate the incident to the team.

The current GitHub Actions workflow performs testing and image building; production deployment is a documented release procedure, not an automated deployment currently implemented in the workflow.

## 9. AWS Infrastructure with Terraform

The Terraform configuration provides an example of AWS infrastructure planning.

It includes:

- A VPC.
- Two private subnets in separate availability zones.
- Security groups for application and Redis access.
- An ElastiCache Redis cluster.
- An AWS Secrets Manager secret resource.
- An ECS task execution role with restricted secret retrieval permissions.

The Redis security group permits inbound port 6379 only from the application security group.

### Validation

The Terraform configuration was formatted and validated locally:

```bash
terraform fmt -check
terraform init -backend=false
terraform validate
```

No AWS infrastructure was deployed as part of this assessment.

The configuration is an infrastructure example, not a complete production deployment. A production implementation would also require the application runtime, networking and egress design, database, load balancing, secret provisioning, and deployment configuration.

## 10. Incident Response Scenario

**Scenario:** API errors increase after a release, and unexpected AWS deployment credential activity is detected.

Response:

1. Check API metrics, error rates, application logs, deployment history, and AWS audit events.
2. Determine whether the credential activity is authorized. Escalate suspicious activity immediately.
3. Contain the incident by disabling or revoking compromised credentials and restricting affected access.
4. Preserve relevant CloudTrail, application, CI/CD, and system logs for investigation.
5. Assess the release and roll back if it is the likely cause of the increased errors.
6. Verify API health, authentication, Redis connectivity, and background task processing.
7. Communicate the incident, actions taken, and recovery status to the team.

## 11. SmallWorld Application Observation

**Feature explored: Social Feed and User Interactions**

The social feed allows users to view and interact with content shared by other users.

**Potential reliability concern:**

As the number of users and posts increases, retrieving and displaying feed content could become slower. Poorly optimized database queries or loading too much content at once could affect response times and user experience.

**What I would monitor and check:**

- API response times, especially p95 latency for feed requests.
- HTTP 4xx and 5xx error rates.
- Request volume and traffic patterns.
- Database query execution time and connection usage.
- Application CPU and memory utilization.
- Pagination and database indexing to avoid loading excessive records.

I would use application logs and monitoring dashboards to identify slow requests, investigate database bottlenecks, and detect failures before they significantly affect users.


## 12. AI Usage Disclosure

AI assistance was used for technical reference, understanding errors, reviewing implementation approaches, and improving documentation.

The tools used were ChatGPT and google.

Suggestions were checked against the project implementation, terminal output, automated tests, Docker execution, and Terraform validation.

The final implementation and technical decisions were reviewed and verified by me.

## 13. Known Limitations

- The background task currently demonstrates simulated processing rather than a production business workload.
- SQLite is used for the local assessment environment.
- The CI pipeline tests the application and builds an image but does not deploy it to production.
- The Terraform configuration demonstrates selected AWS infrastructure components and has not been applied to an AWS account.

## 14. Author

**Ejeh Kaodilichi Emmanuel**

Software Engineer

GitHub: https://github.com/odiliemmanuel