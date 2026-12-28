output "role_arns" {
  description = "Role for each kind of workflow, to store as GitHub secrets"
  value       = { for name, role in aws_iam_role.github : name => role.arn }
}
