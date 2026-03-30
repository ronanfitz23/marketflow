variable "db_password" {
    description = "RDS Postgres Password"
    type = string
    sensitive = true
}

variable "my_ip" {
    description = "IP address for bastion SSH access"
    type = string
    sensitive = true
}

variable "ssh_pub_key" {
    description = "Path to SSH public key for bastion"
    type = string
}