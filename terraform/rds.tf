# rds.tf - RDS MySQL Instance for Bollywood Movie Database

# Random password for RDS
resource "random_password" "db_password" {
  length  = 16
  special = false
}

# DB Subnet Group - using your private subnets
resource "aws_db_subnet_group" "main" {
  name       = "bollywood-db-subnet-group"
  subnet_ids = [aws_subnet.private_1.id, aws_subnet.private_2.id]

  tags = {
    Name = "bollywood-db-subnet-group"
  }
}

# Security Group for RDS
resource "aws_security_group" "rds" {
  name        = "bollywood-rds-sg"
  description = "Allow MySQL access from EKS cluster"
  vpc_id      = aws_vpc.main.id

  ingress {
    description     = "MySQL from EKS cluster"
    from_port       = 3306
    to_port         = 3306
    protocol        = "tcp"
    security_groups = [aws_eks_cluster.demo_eks.vpc_config[0].cluster_security_group_id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "bollywood-rds-sg"
  }
}

# RDS MySQL Instance
resource "aws_db_instance" "mysql" {
  identifier     = "bollywood-mysql"
  engine         = "mysql"
  engine_version = "8.0.40"
  instance_class = "db.t3.micro"  # Free tier eligible

  allocated_storage     = 20
  storage_type          = "gp3"
  storage_encrypted     = true

  db_name  = "bollywood"
  username = "dbadmin"
  password = random_password.db_password.result

  db_subnet_group_name   = aws_db_subnet_group.main.name
  vpc_security_group_ids = [aws_security_group.rds.id]

  backup_retention_period = 1
  backup_window          = "03:00-04:00"
  maintenance_window     = "sun:04:00-sun:05:00"

  skip_final_snapshot = true
  publicly_accessible = false

  tags = {
    Name = "bollywood-mysql"
  }
}

# Output the database endpoint and password
output "db_endpoint" {
  description = "RDS MySQL endpoint"
  value       = aws_db_instance.mysql.endpoint
  sensitive   = true
}

output "db_password" {
  description = "RDS MySQL password"
  value       = random_password.db_password.result
  sensitive   = true
}