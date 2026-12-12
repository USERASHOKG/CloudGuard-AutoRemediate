output "state_table" { value = aws_dynamodb_table.state.name }
output "log_group" { value = aws_cloudwatch_log_group.cloudguard.name }
