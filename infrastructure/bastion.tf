resource "aws_instance" "bastion_instance" {
    ami = "ami-08ae1035a3a101a88"
    instance_type = "t3.micro"
    subnet_id = aws_subnet.public_subnet.id
    vpc_security_group_ids = [aws_security_group.bastion_sg.id]
    associate_public_ip_address = true
    key_name = aws_key_pair.bastion_key.key_name
    tags = {
      "Name" = "marketflow-bastion"
    }
}

resource "aws_key_pair" "bastion_key" {
    key_name = "marketflow-bastion"
    public_key = file(var.ssh_pub_key)
}