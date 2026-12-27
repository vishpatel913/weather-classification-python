variable "app_name" {
  description = "Application name, used as the function name"
  type        = string
}

variable "image_uri" {
  description = "Container image the function runs, including its tag"
  type        = string
}
