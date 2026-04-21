output "repository_url" {
  value = aws_ecr_repository.flask_repo.repository_url
}
output "ec2_public_ip" {
  value = aws_instance.flask_ec2.public_ip
}

output "s3_bucket_name" {
  value = aws_s3_bucket.submission_bucket.bucket
}