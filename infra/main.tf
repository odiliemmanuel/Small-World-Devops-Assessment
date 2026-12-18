terraform {
    required_version = ">= 1.5.0"
    required_providers {
        aws = {
            source = "hasicorp/aws"
            version = "~> 5.0"
        }
    }
}

provider "aws" {
    region = "eu-west-1"
}


resource "aws_vpc" "main" {
    cidir_block          = "10.0.0.0/16"
    enable_dns_hostnames = true
    enable_dns_support   = true
}

resource "aws_subnet" "private_a" {
    vpc_id                 =  aws_vpc.main.id
    cidr_block             =  "10.0.1.0/24"
    availability_zone      =  "eu-west-1a"
}


resource "aws_security_group" "ecs_tasks_sg" {
    name    =  "smallworld-ecs-tasks-sg"
    vpc_id  =  aws_vpc.main.id

    egress {
        from_port   =  0
        to_port     =  0
        protocol    = "-1"
        cidr_blocks = ["0.0.0.0/0"]
    }
}


resource "aws_security_group" "redis_sg" {
  name   = "smallworld-redis-sg"
  vpc_id = aws_vpc.main.id

  ingress {
    description     = "Allow Redis access strictly from ECS tasks"
    from_port       = 6379
    to_port         = 6379
    protocol        = "tcp"
    security_groups = [aws_security_group.ecs_tasks_sg.id]
  }
}


resource "aws_elasticache_subnet_group" "redis" {
  name       = "smallworld-redis-subnets"
  subnet_ids = [aws_subnet.private_a.id, aws_subnet.private_b.id]
}
