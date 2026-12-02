output "ec2_instance_id" {
  description = "ID of the deployed EC2 instance"
  value       = aws_instance.monitor_server.id
}

output "ec2_public_ip" {
  description = "Public IPv4 address of the EC2 instance"
  value       = aws_instance.monitor_server.public_ip
}

output "ssh_command" {
  description = "Ready-to-run SSH command from project root"
  value       = "ssh -i ai-alert-key.pem ubuntu@${aws_instance.monitor_server.public_ip}"
}

output "app_url" {
  description = "FastAPI application URL"
  value       = "http://${aws_instance.monitor_server.public_ip}:8000"
}

output "grafana_url" {
  description = "Grafana dashboard URL"
  value       = "http://${aws_instance.monitor_server.public_ip}:3000"
}