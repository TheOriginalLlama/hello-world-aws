output "service_url" {
  value       = "https://${aws_apprunner_service.this.service_url}"
  description = "Public URL of the App Runner service"
}

output "ecr_repository_url" {
  value       = aws_ecr_repository.app.repository_url
  description = "ECR repo URL — push images here"
}

output "apprunner_service_arn" {
  value = aws_apprunner_service.this.arn
}

output "github_deploy_role_arn" {
  value       = aws_iam_role.github_deploy.arn
  description = "Set this as the AWS_ROLE_ARN GitHub Actions secret"
}

output "db_endpoint" {
  value     = aws_db_instance.this.address
  sensitive = true
}
