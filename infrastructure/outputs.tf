output "db_endpoint" {
    value = aws_db_instance.marketflow_db.endpoint
}

output "raw_bucket_name" {
    value = aws_s3_bucket.raw.bucket
}

output "airflow_ecr_url" {
    value = aws_ecr_repository.marketflow_airflow.repository_url
}

output "ingestion_ecr_url" {
    value = aws_ecr_repository.marketflow_ingestion.repository_url
}

output "bastion_public_ip" {
  value = aws_instance.bastion_instance.public_ip
}