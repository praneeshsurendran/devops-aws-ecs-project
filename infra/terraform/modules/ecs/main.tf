variable "env" {}
variable "vpc_id" {}
variable "public_subnet_ids" { type = list(string) }
variable "alb_sg_id" {}
variable "target_group_arn" {}
variable "image_uri" {}

resource "aws_security_group" "ecs" {
  name   = "python-app-${var.env}-ecs-sg"
  vpc_id = var.vpc_id
  ingress {
    from_port       = 8000
    to_port         = 8000
    protocol        = "tcp"
    security_groups = [var.alb_sg_id]
  }
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_iam_role" "exec" {
  name = "python-app-${var.env}-ecs-exec-role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action    = "sts:AssumeRole"
      Effect    = "Allow"
      Principal = { Service = "ecs-tasks.amazonaws.com" }
    }]
  })
}

resource "aws_iam_role_policy_attachment" "exec_default" {
  role       = aws_iam_role.exec.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy"
}

resource "aws_iam_role_policy" "ssm_read" {
  name = "ssm-read"
  role = aws_iam_role.exec.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = ["ssm:GetParameters", "ssm:GetParameter"]
      Resource = "arn:aws:ssm:ap-southeast-2:*:parameter/python-app/${var.env}/*"
    }]
  })
}

resource "aws_cloudwatch_log_group" "this" {
  name              = "/ecs/python-app-${var.env}"
  retention_in_days = 7
}

resource "aws_ecs_cluster" "this" {
  name = "python-app-${var.env}-cluster"
}

resource "aws_ecs_task_definition" "this" {
  family                   = "python-app-${var.env}"
  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"
  cpu                      = 256
  memory                   = 512
  execution_role_arn       = aws_iam_role.exec.arn

  container_definitions = jsonencode([{
    name      = "python-app"
    image     = var.image_uri
    essential = true
    portMappings = [{ containerPort = 8000, protocol = "tcp" }]
    secrets = [{
      name      = "DATABASE_URL"
      valueFrom = "/python-app/${var.env}/DATABASE_URL"
    }]
    logConfiguration = {
      logDriver = "awslogs"
      options = {
        "awslogs-group"         = aws_cloudwatch_log_group.this.name
        "awslogs-region"        = "ap-southeast-2"
        "awslogs-stream-prefix" = "ecs"
      }
    }
  }])
}

resource "aws_ecs_service" "this" {
  name            = "python-app-${var.env}-service"
  cluster         = aws_ecs_cluster.this.id
  task_definition = aws_ecs_task_definition.this.arn
  desired_count   = 1
  launch_type     = "FARGATE"

  network_configuration {
    subnets          = var.public_subnet_ids
    security_groups  = [aws_security_group.ecs.id]
    assign_public_ip = true
  }

  load_balancer {
    target_group_arn = var.target_group_arn
    container_name   = "python-app"
    container_port   = 8000
  }

  lifecycle {
    ignore_changes = [task_definition] # Managed by GitHub Actions after initial apply
  }
}

output "ecs_sg_id"          { value = aws_security_group.ecs.id }
output "execution_role_arn" { value = aws_iam_role.exec.arn }