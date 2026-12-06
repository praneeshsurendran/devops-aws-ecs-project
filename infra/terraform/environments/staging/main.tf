terraform {
  required_version = ">= 1.10"

  backend "s3" {
    bucket       = "devops-aws-ecs-project-1603"
    key          = "staging/terraform.tfstate"
    region       = "ap-southeast-2"
    encrypt      = true
    use_lockfile = true
  }

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.75"
    }
  }
}
variable "db_password" { sensitive = true }

module "vpc" {
  source = "../../modules/vpc"
  env    = "staging"
  cidr   = "10.0.0.0/16"
}

module "ecr" {
  source    = "../../modules/ecr"
  repo_name = "python-ecs-app"
}

module "alb" {
  source            = "../../modules/alb"
  env               = "staging"
  vpc_id            = module.vpc.vpc_id
  public_subnet_ids = module.vpc.public_subnet_ids
}

module "ecs" {
  source            = "../../modules/ecs"
  env               = "staging"
  vpc_id            = module.vpc.vpc_id
  public_subnet_ids = module.vpc.public_subnet_ids
  alb_sg_id         = module.alb.alb_sg_id
  target_group_arn  = module.alb.target_group_arn
  image_uri         = "public.ecr.aws/docker/library/nginx:alpine" # Placeholder until first CI push
}

module "rds" {
  source             = "../../modules/rds"
  env                = "staging"
  vpc_id             = module.vpc.vpc_id
  private_subnet_ids = module.vpc.private_subnet_ids
  ecs_sg_id          = module.ecs.ecs_sg_id
  db_password        = var.db_password
}

output "staging_url"        { value = "http://${module.alb.alb_dns_name}" }
output "rds_endpoint"       { value = module.rds.db_endpoint }
output "ecr_url"            { value = module.ecr.repository_url }
output "execution_role_arn" { value = module.ecs.execution_role_arn }