terraform {
  required_version = ">= 1.5.0"
  required_providers { aws = { source = "hashicorp/aws", version = "~> 5.0" } }
}
provider "aws" { region = var.aws_region }
resource "aws_cloudwatch_log_group" "cloudguard" {
  name              = "/cloudguard/${var.project_name}"
  retention_in_days = 30
}
resource "aws_dynamodb_table" "state" {
  name         = "${var.project_name}-state"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "remediation_key"
  attribute { name = "remediation_key" type = "S" }
}
