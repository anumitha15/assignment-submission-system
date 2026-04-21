terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

resource "aws_dynamodb_table" "submissions" {
  name         = "submissions"
  billing_mode = "PAY_PER_REQUEST"

  hash_key  = "student_id"
  range_key = "assignment_id"

  attribute {
    name = "student_id"
    type = "S"
  }

  attribute {
    name = "assignment_id"
    type = "S"
  }

  tags = {
    Project = "AssignmentDashboard"
  }
}

resource "aws_ecr_repository" "flask_repo" {
  name = var.repo_name

  image_scanning_configuration {
    scan_on_push = true
  }

  image_tag_mutability = "MUTABLE"

  tags = {
    Environment = "dev"
    Project     = "flask-backend"
  }
}
resource "aws_s3_bucket" "submission_bucket" {
  bucket = "submissionbuc-${random_id.suffix.hex}"

  tags = {
    Project = "AssignmentDashboard"
  }
}

resource "random_id" "suffix" {
  byte_length = 4
}
resource "aws_security_group" "flask_sg" {
  name        = "flask-sg"
  description = "Allow HTTP and SSH"

  ingress {
    description = "SSH"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "Flask App"
    from_port   = 8001
    to_port     = 8001
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "HTTP"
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
resource "aws_instance" "flask_ec2" {
  ami           = "ami-0f5ee92e2d63afc18" # Amazon Linux 2 (ap-south-1)
  instance_type = "t2.micro"

  key_name = var.key_name

  vpc_security_group_ids = [aws_security_group.flask_sg.id]

  user_data = <<-EOF
              #!/bin/bash
              yum update -y
              yum install docker -y
              service docker start
              usermod -a -G docker ec2-user
              EOF

  tags = {
    Name = "FlaskAssignmentServer"
  }
}
