resource "aws_ecr_repository" "marketflow_airflow" { 
    name = "marketflow-airflow"
    tags = {
        "Name" = "marketflow-airflow"
    }
}

resource "aws_ecr_repository" "marketflow_ingestion" { 
    name = "marketflow-ingestion"
    tags = {
        "Name" = "marketflow-ingestion"
    }
}