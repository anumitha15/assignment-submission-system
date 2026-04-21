variable "aws_region" {
  default = "ap-south-1"
}

variable "repo_name" {
  default = "flask-backend-repo"
}
variable "key_name" {
  description = "EC2 SSH key pair name"
  type        = string
}