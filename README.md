# LocalStack Development Environment

![LocalStack](https://img.shields.io/badge/LocalStack-Latest-blue)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker)
![AWS](https://img.shields.io/badge/AWS-Services-FF9900?logo=amazonaws)

A fully-configured LocalStack environment for local AWS service development and testing. This setup provides a complete local cloud stack that emulates AWS services, enabling you to develop and test cloud applications without connecting to actual AWS infrastructure.

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Configuration](#configuration)
- [AWS Services](#aws-services)
- [Environment Variables](#environment-variables)
- [Usage Examples](#usage-examples)
- [Troubleshooting](#troubleshooting)
- [Advanced Configuration](#advanced-configuration)
- [Development Workflow](#development-workflow)
- [Best Practices](#best-practices)
- [Contributing](#contributing)
- [Resources](#resources)

## Overview

LocalStack is a fully functional local AWS cloud stack that enables you to develop and test your cloud and serverless applications offline. This repository contains a pre-configured Docker Compose setup with:

- **S3 Bucket Auto-Initialization**: Automatically creates S3 buckets on startup
- **Persistent Storage**: Data persists across container restarts
- **Custom Initialization Scripts**: Init script framework

## Features

- **Zero AWS Costs**: Develop and test without incurring AWS charges
- **Fast Iteration**: No network latency - everything runs locally
- **Repeatable Tests**: Consistent environment for integration testing
- **Full AWS API Coverage**: Supports 80+ AWS services
- **Data Persistence**: Volumes ensure data survives container restarts
- **Easy Configuration**: Simple YAML-based setup
- **Auto-Initialization**: Custom scripts run on container startup

## Prerequisites

Before you begin, ensure you have the following installed:

- **Docker** (v20.10+)

  ```bash
  docker --version
  ```

- **Docker Compose** (v2.0+)

  ```bash
  docker compose version
  ```

- **AWS CLI** (optional, for testing)

  ```bash
  aws --version
  ```

## Quick Start

### 1. Clone and Navigate to the Repository

### 2. Start LocalStack

```bash
docker compose up -d
```

### 3. Verify Installation

```bash
# Check container status
docker compose ps

# Check LocalStack health
curl http://localhost:4566/_localstack/health | jq
```

### 4. Configure AWS CLI

You can either use the `.envrc` file provided or set the following environment variables in your shell:

```bash
export AWS_ACCESS_KEY_ID=test
export AWS_SECRET_ACCESS_KEY=test
export AWS_DEFAULT_REGION=us-east-1
export AWS_ENDPOINT_URL=http://localhost:4566
```

For convenience, you can use `direnv` to automatically load these variables when you enter the project directory.

Simply run:

```bash
direnv allow .
```

### 5. Test S3 Access

```bash
# List buckets (should show auto-created bucket)
aws s3 ls

# Upload a test file
echo "Hello LocalStack" > test.txt
aws s3 cp test.txt s3://your-bucket/
```

## Configuration

### Docker Compose Structure

```yaml
services:
  localstack:
    container_name: localstack-main
    image: localstack/localstack:latest
    ports:
      - "4566:4566" # Gateway port for all services
    volumes:
      - ./config/s3/init.py:/etc/localstack/init/ready.d/init-s3.py
      - localstack_data:/var/lib/localstack
```

### Directory Structure

```text
.
├── docker-compose.yaml          # Main Docker Compose configuration
├── README.md                    # This file
├── config/
│   └── init.py                  # Initialization script
└── .envrc                       # Environment variable configuration
```

### Initialization Scripts

The `config/init.py` script runs automatically when LocalStack is ready. It:

1. Creates boto3 client pointing to LocalStack
2. Initializes S3 buckets
3. Can be extended for additional AWS resource setup

#### Example: Adding Multiple Buckets

```python
import boto3

s3_client = boto3.client(
    "s3",
    endpoint_url="http://localhost:4566",
    aws_access_key_id="test",
    aws_secret_access_key="test"
)

# Create multiple buckets
buckets = ["your-bucket", "logs-bucket", "backup-bucket"]
for bucket in buckets:
    try:
        s3_client.create_bucket(Bucket=bucket)
        print(f"Created bucket: {bucket}")
    except Exception as e:
        print(f"Error creating {bucket}: {e}")
```

## AWS Services

LocalStack supports a wide range of AWS services. Here are commonly used ones:

### Core Services

- **S3**: Object storage
- **Lambda**: Serverless functions
- **DynamoDB**: NoSQL database
- **SQS**: Message queuing
- **SNS**: Pub/Sub messaging
- **API Gateway**: API management
- **CloudFormation**: Infrastructure as code
- **CloudWatch**: Monitoring and logging

### Additional Services

- **EC2**: Virtual servers
- **ECS/EKS**: Container orchestration
- **RDS**: Relational databases
- **ElastiCache**: In-memory caching
- **Kinesis**: Real-time data streaming
- **Step Functions**: Workflow orchestration
- **Secrets Manager**: Secret management
- **Systems Manager**: Parameter store

### Checking Service Status

```bash
# Check health of all services
curl http://localhost:4566/_localstack/health | jq

# Check specific service
curl http://localhost:4566/_localstack/health | jq '.services.s3'
```

## Environment Variables

### Required for AWS CLI/SDK

```bash
export AWS_ACCESS_KEY_ID=test
export AWS_SECRET_ACCESS_KEY=test
export AWS_DEFAULT_REGION=us-east-1
export AWS_ENDPOINT_URL=http://localhost:4566
```

### Docker Compose Environment Variables

You can customize the setup via environment variables:

```bash
# Custom container name
export LOCALSTACK_DOCKER_NAME=my-localstack

# Custom volume directory
export LOCALSTACK_VOLUME_DIR=/path/to/data

# Start with custom configuration
docker compose up -d
```

## Usage Examples

### AWS CLI

```bash
# S3 Operations
aws s3 mb s3://new-bucket
aws s3 ls
aws s3 cp file.txt s3://your-bucket/

# DynamoDB
aws dynamodb create-table \
    --table-name MyTable \
    --attribute-definitions AttributeName=id,AttributeType=S \
    --key-schema AttributeName=id,KeyType=HASH \
    --billing-mode PAY_PER_REQUEST \


# SQS
aws sqs create-queue --queue-name my-queue
aws sqs send-message \
    --queue-url http://localhost:4566/000000000000/my-queue \
    --message-body "Hello LocalStack" \


# Lambda
aws lambda create-function \
    --function-name my-function \
    --runtime python3.9 \
    --handler index.handler \
    --zip-file fileb://function.zip \
    --role arn:aws:iam::000000000000:role/lambda-role \
```

## Troubleshooting

### Container Won't Start

```bash
# Check logs
docker compose logs -f

# Check if port 4566 is already in use
lsof -i :4566

# Remove existing containers and volumes
docker compose down -v
docker compose up -d
```

### Cannot Connect to LocalStack

```bash
# Verify container is running
docker compose ps

# Check health endpoint
curl http://localhost:4566/_localstack/health

# Check network connectivity
docker compose exec localstack curl http://localhost:4566/_localstack/health
```

### S3 Bucket Not Created

```bash
# Check initialization logs
docker compose logs localstack | grep init

# Manually run init script
docker compose exec localstack python3 /etc/localstack/init/ready.d/init-s3.py

# Verify bucket exists
aws s3 ls --endpoint-url=http://localhost:4566
```

### Permission Errors

```bash
# Fix volume permissions
sudo chown -R $USER:$USER ./volume

# Restart with clean state
docker compose down -v
docker compose up -d
```

### Service Not Available

```bash
# Some services require LocalStack Pro
# Check service availability
curl http://localhost:4566/_localstack/health | jq '.services'

# Update to latest version
docker compose pull
docker compose up -d
```

## Advanced Configuration

### Custom Initialization Scripts

Create additional init scripts in `config/`:

```bash
mkdir -p config/dynamodb
```

```python
# config/dynamodb/init.py
import boto3

dynamodb = boto3.client(
    'dynamodb',
    endpoint_url='http://localhost:4566',
    aws_access_key_id='test',
    aws_secret_access_key='test'
)

dynamodb.create_table(
    TableName='Users',
    KeySchema=[
        {'AttributeName': 'userId', 'KeyType': 'HASH'}
    ],
    AttributeDefinitions=[
        {'AttributeName': 'userId', 'AttributeType': 'S'}
    ],
    BillingMode='PAY_PER_REQUEST'
)
```

Update `docker-compose.yaml`:

```yaml
volumes:
  - "./config/s3/init.py:/etc/localstack/init/ready.d/init-s3.py"
  - "./config/dynamodb/init.py:/etc/localstack/init/ready.d/init-dynamodb.py"
```

### Network Configuration

Connect to existing Docker networks:

```yaml
services:
  localstack:
    networks:
      - my_app_network

networks:
  my_app_network:
    external: true
```

### Resource Limits

Constrain container resources:

```yaml
services:
  localstack:
    deploy:
      resources:
        limits:
          cpus: "2"
          memory: 2G
        reservations:
          cpus: "1"
          memory: 512M
```

## Development Workflow

### Daily Development

```bash
# Start LocalStack
docker compose up -d

# Develop and test your application
# ...

# View logs if needed
docker compose logs -f

# Stop when done
docker compose down
```

### Testing Workflow

```bash
# Start with clean state
docker compose down -v
docker compose up -d

# Wait for initialization
sleep 5

# Run tests
pytest tests/

# Clean up
docker compose down -v
```

### CI/CD Integration

Example GitHub Actions workflow:

```yaml
name: Integration Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Start LocalStack
        run: docker compose up -d

      - name: Wait for LocalStack
        run: |
          timeout 60 bash -c 'until curl -s http://localhost:4566/_localstack/health; do sleep 2; done'

      - name: Run Tests
        run: |
          export AWS_ENDPOINT_URL=http://localhost:4566
          pytest tests/

      - name: Cleanup
        if: always()
        run: docker compose down -v
```

## Best Practices

### 1. **Use Init Scripts for Test Data**

- Automate setup of buckets, tables, and test data
- Keep init scripts idempotent

### 2. **Version Control Your Configuration**

- Commit docker-compose.yaml and init scripts
- Document environment-specific settings

### 3. **Clean State for Tests**

- Use `docker compose down -v` between test runs
- Ensure reproducible test environments

### 4. **Resource Naming Conventions**

- Use descriptive names for buckets/tables
- Include environment prefix (e.g., `local-`, `test-`)

### 5. **Monitor Resource Usage**

- LocalStack can consume significant memory
- Set appropriate resource limits

### 6. **Security Notes**

- LocalStack is for development only
- Never expose port 4566 to the internet
- Use test credentials only

### 7. **Performance Optimization**

- Use persistent volumes for faster restarts
- Limit enabled services if not needed
- Consider LocalStack Pro for better performance

## Contributing

Contributions are welcome! Here's how you can help:

1. **Report Issues**: Found a bug? Open an issue
2. **Suggest Features**: Have ideas? Share them
3. **Submit PRs**: Improvements and fixes welcome
4. **Update Documentation**: Help keep this README accurate

## Resources

### Official Documentation

- [LocalStack Docs](https://docs.localstack.cloud/)
- [LocalStack GitHub](https://github.com/localstack/localstack)
- [AWS CLI Documentation](https://docs.aws.amazon.com/cli/)

### Community

- [LocalStack Slack](https://localstack.cloud/contact/)
- [LocalStack Discuss](https://discuss.localstack.cloud/)
- [Stack Overflow](https://stackoverflow.com/questions/tagged/localstack)

### Tutorials

- [Getting Started with LocalStack](https://docs.localstack.cloud/getting-started/)
- [AWS SDK Configuration](https://docs.localstack.cloud/integrations/sdks/)
- [Infrastructure as Code](https://docs.localstack.cloud/user-guide/integrations/terraform/)

### Tools

- [awslocal CLI](https://github.com/localstack/awscli-local) - Thin wrapper around AWS CLI
- [LocalStack Desktop](https://docs.localstack.cloud/user-guide/tools/localstack-desktop/)
- [LocalStack Extensions](https://docs.localstack.cloud/user-guide/extensions/)

---

## License

This project configuration is provided as-is for development purposes.

## Support

For questions or issues:

- Check the [Troubleshooting](#troubleshooting) section
- Review [LocalStack Documentation](https://docs.localstack.cloud/)
- Open an issue in this repository

---

**Happy Local Development!**
