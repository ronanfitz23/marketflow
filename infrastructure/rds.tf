resource "aws_db_subnet_group" "marketflow_db_subnet_group" {
    name = "marketflow-db-subnet-group"
    subnet_ids = [aws_subnet.subnet_1a.id, aws_subnet.subnet_1b.id]

    tags = {
        "Name" = "marketflow-db-subnet-group"
    }
}

resource "aws_db_instance" "marketflow_db" {
  identifier        = "marketflow-db"
  engine            = "postgres"
  engine_version    = "16"
  instance_class    = "db.t3.micro"
  allocated_storage = 20

  db_name  = "marketflow_db"
  username = "marketflow_user"
  password = var.db_password

  db_subnet_group_name = aws_db_subnet_group.marketflow_db_subnet_group.name
  vpc_security_group_ids = [aws_security_group.rds_sg.id]

  skip_final_snapshot = true
}