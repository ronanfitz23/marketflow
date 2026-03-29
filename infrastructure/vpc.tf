resource "aws_vpc" "vpc" {
    cidr_block = "10.0.0.0/16"
    tags = {
        "Name" = "marketflow-vpc"
    }
}

resource "aws_subnet" "subnet_1a" {
    vpc_id = aws_vpc.vpc.id
    cidr_block = "10.0.1.0/24"
    availability_zone = "eu-west-1a"
    tags = {
      "Name" = "marketflow-subnet1a"
    }
}

resource "aws_subnet" "subnet_1b" {
    vpc_id = aws_vpc.vpc.id
    cidr_block = "10.0.2.0/24"
    availability_zone = "eu-west-1b"
    tags = {
      "Name" = "marketflow-subnet1b" 
    }
}

resource "aws_security_group" "rds_sg" {
    vpc_id = aws_vpc.vpc.id

    ingress {
        from_port = 5432
        to_port = 5432
        protocol = "tcp"
        cidr_blocks = ["10.0.0.0/16"]
    }

    egress {
        from_port = 0
        to_port = 0
        protocol = "-1"
        cidr_blocks = ["0.0.0.0/0"]
    }
}