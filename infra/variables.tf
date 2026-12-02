variable "aws_region" {
  description = "AWS region for deployment"
  type        = string
  default     = "ap-south-1"
}

variable "project_name" {
  description = "Project prefix for AWS resource names and tags"
  type        = string
  default     = "ai-alert-monitor"
}

variable "instance_type" {
  description = "EC2 instance type (t3.micro or t2.micro eligible for Free Tier in ap-south-1)"
  type        = string
  default     = "t3.micro"
}

variable "allowed_ssh_cidr" {
  description = "Your public IP in CIDR format (e.g., 203.0.113.10/32) allowed to SSH"
  type        = string
}

variable "public_key_path" {
  description = "Path to the SSH public key generated locally"
  type        = string
  default     = "../ai-alert-key.pem.pub"
}