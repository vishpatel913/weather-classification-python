# Stops managing the shared role without deleting it, so workflows that use it keep working

removed {
  from = aws_iam_role_policy_attachment.attach_policy
  lifecycle {
    destroy = false
  }
}

removed {
  from = aws_iam_policy.github_actions_policy
  lifecycle {
    destroy = false
  }
}

removed {
  from = aws_iam_role.github_actions_role
  lifecycle {
    destroy = false
  }
}
