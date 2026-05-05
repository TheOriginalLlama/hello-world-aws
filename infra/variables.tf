variable "aws_region" {
  type    = string
  default = "us-east-1"
}

variable "project_name" {
  type    = string
  default = "hello-aws"
}

variable "vpc_cidr" {
  type    = string
  default = "10.0.0.0/16"
}

variable "db_name" {
  type    = string
  default = "hello"
}

variable "db_username" {
  type    = string
  default = "hello"
}

variable "db_instance_class" {
  type    = string
  default = "db.t4g.micro"
}

variable "image_tag" {
  type        = string
  default     = "latest"
  description = "ECR image tag to deploy"
}

variable "github_repo" {
  type        = string
  description = "GitHub repo in 'owner/name' form (used for OIDC trust policy)"
}
