# Lab 01 — Architettura 3-Tier Altamente Disponibile in VPC (Terraform + AWS CLI)

> **Obiettivo**: Progettare e validare un'architettura AWS 3-Tier *production-ready* (Public ALB, Private EC2 Auto Scaling Group, Private RDS Multi-AZ, S3 Gateway Endpoint) usando Terraform e AWS CLI, verificando sicurezza di rete (SG chaining) e alta disponibilità su 2 Availability Zone.

---

## Architettura Target

```mermaid
graph TB
    User((Utenti)) --> ALB[Application Load Balancer\nPublic Subnets AZ-a & AZ-b]
    subgraph VPC [VPC 10.10.0.0/16]
        ALB --> ASG[EC2 Auto Scaling Group\nPrivate App Subnets]
        ASG --> RDS[(RDS PostgreSQL Multi-AZ\nPrivate DB Subnets)]
        ASG -.-> VPCE[S3 Gateway Endpoint\nGratuito]
    end
    VPCE -.-> S3[(Amazon S3)]
```

## Prerequisiti
- Terraform >= 1.6 (`terraform -version`)
- AWS CLI v2 (`aws --version`)
- Facoltativo: [LocalStack](https://localstack.cloud/) in esecuzione locale (`docker run -d -p 4566:4566 localstack/localstack`) per testare il piano senza costi AWS.

---

## Passo 1 — Definizione VPC, Subnet e S3 Gateway Endpoint (`main.tf`)

Crea una cartella di lavoro `lab01_3tier/` e salva il file `main.tf`:

```hcl
terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = "eu-west-1"
}

resource "aws_vpc" "main" {
  cidr_block           = "10.10.0.0/16"
  enable_dns_support   = true
  enable_dns_hostnames = true
  tags = { Name = "saa-3tier-vpc" }
}

resource "aws_internet_gateway" "igw" {
  vpc_id = aws_vpc.main.id
  tags   = { Name = "saa-igw" }
}

# Public Subnets (ALB + NAT GW)
resource "aws_subnet" "public" {
  count                   = 2
  vpc_id                  = aws_vpc.main.id
  cidr_block              = cidrsubnet(aws_vpc.main.cidr_block, 8, count.index + 1)
  availability_zone       = ["eu-west-1a", "eu-west-1b"][count.index]
  map_public_ip_on_launch = true
  tags                    = { Name = "saa-public-${count.index + 1}" }
}

# Private App Subnets (EC2 ASG)
resource "aws_subnet" "private_app" {
  count             = 2
  vpc_id            = aws_vpc.main.id
  cidr_block        = cidrsubnet(aws_vpc.main.cidr_block, 8, count.index + 11)
  availability_zone = ["eu-west-1a", "eu-west-1b"][count.index]
  tags              = { Name = "saa-private-app-${count.index + 1}" }
}

# Private DB Subnets (RDS Multi-AZ)
resource "aws_subnet" "private_db" {
  count             = 2
  vpc_id            = aws_vpc.main.id
  cidr_block        = cidrsubnet(aws_vpc.main.cidr_block, 8, count.index + 21)
  availability_zone = ["eu-west-1a", "eu-west-1b"][count.index]
  tags              = { Name = "saa-private-db-${count.index + 1}" }
}

# Route Table Privata + S3 Gateway Endpoint (zero costi NAT per S3!)
resource "aws_route_table" "private_app_rt" {
  vpc_id = aws_vpc.main.id
  tags   = { Name = "saa-private-app-rt" }
}

resource "aws_vpc_endpoint" "s3_gateway" {
  vpc_id            = aws_vpc.main.id
  service_name      = "com.amazonaws.eu-west-1.s3"
  vpc_endpoint_type = "Gateway"
  route_table_ids   = [aws_route_table.private_app_rt.id]
}
```

---

## Passo 2 — Security Group Chaining (Least Privilege)

Aggiungi `security.tf` applicando la best practice d'esame: **riferimento tra Security Group**, mai `0.0.0.0/0` sui tier interni!

```hcl
# 1. ALB Security Group: accetta solo HTTPS/HTTP da Internet
resource "aws_security_group" "alb_sg" {
  name   = "saa-alb-sg"
  vpc_id = aws_vpc.main.id

  ingress {
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

# 2. App Tier SG: accetta traffico SOLO dall'ALB SG sulla porta 8080
resource "aws_security_group" "app_sg" {
  name   = "saa-app-sg"
  vpc_id = aws_vpc.main.id

  ingress {
    from_port       = 8080
    to_port         = 8080
    protocol        = "tcp"
    security_groups = [aws_security_group.alb_sg.id]
  }
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

# 3. DB Tier SG: accetta PostgreSQL (5432) SOLO dall'App SG
resource "aws_security_group" "db_sg" {
  name   = "saa-db-sg"
  vpc_id = aws_vpc.main.id

  ingress {
    from_port       = 5432
    to_port         = 5432
    protocol        = "tcp"
    security_groups = [aws_security_group.app_sg.id]
  }
}
```

---

## Passo 3 — Validazione e Verifica Architetturale

```bash
# Inizializza e valida la sintassi Terraform
terraform init
terraform validate

# Ispeziona il piano di esecuzione
terraform plan -out=tfplan
```

### Verifica Post-Deploy via AWS CLI
```bash
# 1. Verifica che lo S3 Gateway Endpoint sia associato alla Route Table privata
aws ec2 describe-vpc-endpoints \
  --filters "Name=service-name,Values=com.amazonaws.eu-west-1.s3" \
  --query "VpcEndpoints[].{ID:VpcEndpointId,State:State,RouteTables:RouteTableIds}"

# 2. Verifica che il Security Group del DB NON abbia 0.0.0.0/0
aws ec2 describe-security-groups \
  --filters "Name=group-name,Values=saa-db-sg" \
  --query "SecurityGroups[].IpPermissions[]"
```

---

## Domande di Autoverifica (Stile Esame)
1. Perché abbiamo messo `aws_vpc_endpoint` di tipo `Gateway` invece di `Interface`? *(Risposta: gratuito, zero costi per GB, sufficiente per chiamate da dentro la VPC).*
2. Cosa succederebbe se eliminassimo la subnet `private_db[1]`? *(Risposta: impossibile abilitare RDS Multi-AZ, che richiede un DB Subnet Group con almeno 2 subnet in 2 AZ diverse).*
3. Perché usiamo `security_groups = [aws_security_group.alb_sg.id]` invece del CIDR della subnet pubblica? *(Risposta: Least Privilege — anche se un altro host venisse avviato nella subnet pubblica, non potrebbe raggiungere il tier App).*
