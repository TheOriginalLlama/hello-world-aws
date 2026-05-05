# hello-aws

A FastAPI service backed by Postgres, deployed to AWS App Runner with Terraform and GitHub Actions.

## Endpoints

- `GET /` — `{"message": "hello"}`
- `GET /health` — verifies DB connectivity
- `GET /counter` — current counter value
- `POST /counter` — increment and return new value
- `GET /docs` — auto-generated Swagger UI

## Architecture

```
GitHub Actions  ──(OIDC)──▶  AWS
   │
   ├── build image, push to ECR
   └── trigger App Runner deployment

App Runner (public HTTPS) ──[VPC connector]──▶ RDS Postgres (private subnets)
                                               │
                          DB creds ◀── Secrets Manager
```

## Local development

```bash
docker compose up --build
curl http://localhost:8000/health
curl -X POST http://localhost:8000/counter
```

Or run uvicorn directly against a local Postgres:

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env
docker run -d --name pg -p 5432:5432 \
  -e POSTGRES_USER=hello -e POSTGRES_PASSWORD=hello -e POSTGRES_DB=hello \
  postgres:16-alpine
uvicorn app.main:app --reload
```

## Tests

```bash
TEST_DATABASE_URL=postgresql://hello:hello@localhost:5432/hello pytest -v
```

## Deploying to AWS — first-time bootstrap

You need: an AWS account, the AWS CLI configured locally, Terraform >= 1.6, and a GitHub repo for this code.

### 1. Push the repo to GitHub

```bash
git remote add origin git@github.com:<your-username>/hello-aws.git
git push -u origin main
```

### 2. Provision the infrastructure

```bash
cd infra
cp terraform.tfvars.example terraform.tfvars
# edit terraform.tfvars — set github_repo to "your-username/hello-aws"
terraform init
terraform apply
```

This creates the VPC, RDS Postgres, ECR repo, App Runner service, IAM roles, and a GitHub OIDC role.

The first `terraform apply` will fail at the App Runner service step because the ECR repo is empty. That's expected — see step 3.

### 3. Push the first image

App Runner needs an image to start. Push one manually:

```bash
AWS_REGION=us-east-1
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
REPO=$ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/hello-aws
aws ecr get-login-password --region $AWS_REGION \
  | docker login --username AWS --password-stdin $REPO
docker build -t $REPO:latest .
docker push $REPO:latest
```

Then re-run `terraform apply`. The App Runner service should come up; visit the `service_url` output.

### 4. Wire up GitHub Actions

Copy the `github_deploy_role_arn` output and add it as a repo secret:

```
gh secret set AWS_ROLE_ARN --body "<paste arn>"
```

(Or via the GitHub UI: Settings → Secrets and variables → Actions → New repository secret.)

After this, every push to `main` builds, pushes to ECR, and triggers an App Runner redeploy.

## Tearing down

```bash
cd infra
terraform destroy
```

## Cost estimate (us-east-1, idle)

- App Runner: ~$5/mo idle (provisioned-concurrency minimum) + per-request
- RDS db.t4g.micro: ~$13/mo (free tier eligible for new accounts)
- VPC connector + ECR + Secrets Manager: ~$1/mo

~$20/mo idle. Run `terraform destroy` when not actively demoing.

## Project layout

```
app/             FastAPI service
tests/           pytest suite (uses live Postgres)
infra/           Terraform — VPC, RDS, ECR, App Runner, IAM, OIDC
.github/workflows/
  ci.yml         pytest on every PR
  deploy.yml     build → ECR → App Runner on push to main
Dockerfile
docker-compose.yml   local dev
```
