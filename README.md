# AWS Enterprise Three-Tier Web Application

A hands-on AWS cloud infrastructure project demonstrating how to design, deploy, and validate a highly available three-tier web application using Amazon VPC, Application Load Balancer, EC2, and Amazon RDS MySQL.

The project follows AWS networking and security best practices, with application servers deployed in private subnets and the database isolated in private database subnets.

## Project Overview

This project demonstrates an enterprise-style three-tier architecture on AWS, deployed in the Mumbai region (`ap-south-1`).

The application uses two Ubuntu EC2 instances running a Python Flask application. An internet-facing Application Load Balancer distributes incoming HTTP requests across both application servers. Both servers connect to a centralized Amazon RDS MySQL database.

The application displays:
- The hostname of the application server handling the request.
- Database connectivity status.
- Records retrieved from the shared MySQL database.

## Architecture

### Architecture Diagram

```mermaid
flowchart TB
    User["Internet User"]
    IGW["Internet Gateway"]
    ALB["Application Load Balancer<br/>Public Subnets"]
    TG["Target Group<br/>HTTP :80"]
    APP1["EC2 App Server A<br/>Private-App-A"]
    APP2["EC2 App Server B<br/>Private-App-B"]
    DB["Amazon RDS MySQL 8.4<br/>Private DB Subnets"]

    User --> IGW
    IGW --> ALB
    ALB --> TG
    TG --> APP1
    TG --> APP2
    APP1 --> DB
    APP2 --> DB
```

### Request Flow

1. A user accesses the application using the Application Load Balancer DNS name.
2. The Internet Gateway enables internet connectivity to the internet-facing ALB.
3. The ALB listener receives HTTP traffic on port 80.
4. The target group distributes requests across healthy EC2 application servers.
5. Apache forwards requests to the Flask application running through Gunicorn.
6. The Flask application connects to the private Amazon RDS MySQL database.
7. Database records are returned and displayed in the browser.

## AWS Infrastructure Configuration

| Component | Configuration |
|---|---|
| Cloud Provider | Amazon Web Services |
| Region | Asia Pacific (Mumbai) – ap-south-1 |
| VPC Name | ThreeTier-Production-VPC |
| VPC CIDR | 10.0.0.0/16 |
| Availability Zones | 2 |
| Internet Gateway | ThreeTier-IGW |
| NAT Gateway | ThreeTier-NAT-GW |
| Load Balancer | Application Load Balancer |
| Compute | 2 Ubuntu EC2 instances |
| Database | Amazon RDS MySQL 8.4 |
| Application | Python Flask |
| Web Server | Apache |
| Application Server | Gunicorn |
| Instance Access | AWS Systems Manager Session Manager |

## Network Design

The VPC is divided into six subnets across two Availability Zones.

| Subnet | CIDR | Purpose |
|---|---|---|
| Public-Subnet-A | 10.0.1.0/24 | ALB and NAT Gateway |
| Public-Subnet-B | 10.0.2.0/24 | ALB |
| Private-App-A | 10.0.11.0/24 | Application Server A |
| Private-App-B | 10.0.12.0/24 | Application Server B |
| Private-DB-A | 10.0.21.0/24 | Database subnet |
| Private-DB-B | 10.0.22.0/24 | Database subnet |

### Routing Configuration

- Public route table: Default route (`0.0.0.0/0`) to the Internet Gateway.
- Private application route table: Default route (`0.0.0.0/0`) to the NAT Gateway.
- Private database route table: Local VPC routing only.

The NAT Gateway allows private application servers to access required outbound internet services without assigning public IP addresses to those instances.

**Design consideration:** This demonstration uses one NAT Gateway to reduce infrastructure cost. It creates a single-AZ dependency for outbound connectivity.

## Security Configuration

Security Groups are configured to restrict communication between the application tiers.

| Security Group | Inbound Rule | Source |
|---|---|---|
| ThreeTier-ALB-SG | HTTP 80, HTTPS 443 | 0.0.0.0/0 |
| ThreeTier-APP-SG | HTTP 80 | ThreeTier-ALB-SG |
| ThreeTier-DB-SG | MySQL 3306 | ThreeTier-APP-SG |

Additional security controls:
- Application EC2 instances do not have public IP addresses.
- Database is not publicly accessible.
- Application servers accept HTTP traffic only from the ALB security group.
- Database access is restricted to the application security group.
- EC2 access is managed using AWS Systems Manager Session Manager.
- IAM role `ThreeTier-EC2-Role` is attached to EC2 instances with `AmazonSSMManagedInstanceCore`.
- Database credentials are stored outside the application source code using environment configuration.

## Application Layer

Two Ubuntu Server 24.04 LTS EC2 instances are deployed in separate private application subnets.

| Instance | Private IP | Subnet |
|---|---|---|
| ThreeTier-App-Server-A | 10.0.11.93 | Private-App-A |
| ThreeTier-App-Server-B | 10.0.12.240 | Private-App-B |

### Software Stack

- Python 3
- Flask 3.1.3
- Gunicorn 27.0.1
- Apache HTTP Server
- MySQL Connector for Python

### Application Deployment

The application is deployed under:

`/opt/three-tier-app/`

The Flask application runs through Gunicorn on:

`127.0.0.1:5000`

Apache is configured as a reverse proxy and listens on port 80, forwarding requests to Gunicorn.

The application service is managed through systemd:

`three-tier-app.service`

The application configuration and database connection settings are maintained separately from the source code.

## Database Layer

Amazon RDS for MySQL is used as the centralized relational database.

| Configuration | Value |
|---|---|
| DB Identifier | three-tier-mysql-db |
| Database Engine | MySQL 8.4 |
| Instance Class | db.t4g.micro |
| Storage | 20 GiB |
| Database Name | appdb |
| Port | 3306 |
| Public Access | Disabled |
| Deployment | Single-AZ |
| DB Subnet Group | threetier-db-subnet-group |

### Database Table

The following table was created to store project information:

```sql
CREATE TABLE project_info (
    id INT AUTO_INCREMENT PRIMARY KEY,
    server_name VARCHAR(100),
    project_name VARCHAR(100),
    status VARCHAR(50)
);
```

Sample record:

```sql
INSERT INTO project_info
(server_name, project_name, status)
VALUES
('ThreeTier-App-Server-A',
 'AWS Three-Tier Application',
 'Running');
```

Both application servers successfully connect to the same RDS database and retrieve the stored record.

## Application Screenshot

The following screenshot shows the application accessed through the Application Load Balancer DNS name.

It displays the application server hostname, successful database connectivity, and data retrieved from the MySQL database.

![AWS Three-Tier Application running through ALB](screenshots/alb-application.png)

## Load Balancing and Failover Testing

The Application Load Balancer target group contains both EC2 application servers.

Health check configuration:
- Protocol: HTTP
- Port: Traffic port (80)
- Path: `/`
- Success code: `200`
- Health check interval: 30 seconds

### Failover Test Performed

1. Both EC2 instances were registered with the target group.
2. Both targets were verified as healthy.
3. Application access was tested through the ALB DNS name.
4. Application Server A was stopped for testing.
5. The target group marked the stopped instance as unavailable.
6. The ALB continued routing requests to Application Server B.
7. The application remained accessible and database connectivity was successful.
8. Application Server A was started again.
9. Both instances returned to a healthy state.

**Result:** The application remained accessible through the ALB when one application server was stopped.

## Key Learnings

Through this project, I gained practical experience in:

- Designing a multi-tier AWS VPC network.
- Configuring public and private subnets across Availability Zones.
- Implementing Internet Gateway and NAT Gateway routing.
- Configuring Application Load Balancer listeners and target groups.
- Deploying private EC2 application servers.
- Configuring Apache as a reverse proxy with Gunicorn and Flask.
- Deploying and connecting to Amazon RDS MySQL.
- Implementing security group-based tier-to-tier access.
- Using IAM roles and Systems Manager Session Manager.
- Performing application health checks and failover testing.
- Validating application and database connectivity.

## Future Improvements

Potential improvements for a more production-oriented deployment:

- Configure HTTPS using a custom domain and AWS Certificate Manager.
- Deploy the RDS database using Multi-AZ for database availability.
- Configure NAT Gateways across both Availability Zones.
- Use Auto Scaling for application instances.
- Store database credentials in AWS Secrets Manager.
- Enable CloudWatch monitoring, logs, and alarms.
- Implement infrastructure provisioning using Terraform.
- Introduce a CI/CD pipeline for automated application deployment.

## Important Design Notes

This is a practical learning and demonstration project. It uses two application servers across two Availability Zones, but the database is Single-AZ and only one NAT Gateway is configured. Therefore, the overall infrastructure should not be considered fully highly available or production-hardened.

HTTPS has not been configured because this demonstration uses the default ALB DNS name without a custom domain.

## Conclusion

This project demonstrates the implementation of an AWS three-tier web application using core AWS networking, compute, load balancing, security, and database services.

It provides practical exposure to deploying private application infrastructure, connecting to a centralized database, and validating application availability through an Application Load Balancer.

**Technologies:** AWS | VPC | EC2 | ALB | RDS MySQL | IAM | Systems Manager | Ubuntu | Python | Flask | Gunicorn | Apache
