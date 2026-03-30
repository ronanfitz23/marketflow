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
        security_groups = [aws_security_group.bastion_sg.id]
    }

    egress {
        from_port = 0
        to_port = 0
        protocol = "-1"
        cidr_blocks = ["0.0.0.0/0"]
    }
}

resource "aws_internet_gateway" "gateway" {
    vpc_id = aws_vpc.vpc.id
    tags = {
      "Name" = "marketflow-internetgateway"
    }
}

resource "aws_subnet" "public_subnet" {
    vpc_id = aws_vpc.vpc.id
    cidr_block = "10.0.3.0/24"
    availability_zone = "eu-west-1a"
    tags = {
      "Name" = "marketflow-publicsubnet" 
    }
}

resource "aws_route_table" "route_table" {
    vpc_id = aws_vpc.vpc.id
    route { 
        cidr_block = "0.0.0.0/0" 
        gateway_id = aws_internet_gateway.gateway.id
    }
}

resource "aws_route_table_association" "route_table_association" {
    subnet_id = aws_subnet.public_subnet.id
    route_table_id = aws_route_table.route_table.id
}

resource "aws_security_group" "bastion_sg" {
    vpc_id = aws_vpc.vpc.id 

    ingress {
        from_port = 22
        to_port = 22
        protocol = "tcp"
        cidr_blocks = ["${var.my_ip}/32"]
    }

    egress {
        from_port = 0
        to_port = 0
        protocol = "-1"
        cidr_blocks = ["0.0.0.0/0"]
    }

    tags = {
      "Name" = "marketflow-bastion-sg"
    }
}