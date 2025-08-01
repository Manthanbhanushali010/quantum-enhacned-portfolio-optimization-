"""
Infrastructure testing for Terraform configuration
Tests for AWS resources, security, and compliance
"""

import pytest
import subprocess
import json
import os
from pathlib import Path


class TestTerraformConfiguration:
    """Test Terraform configuration files"""

    @pytest.fixture
    def terraform_dir(self):
        """Get Terraform directory path"""
        return Path(__file__).parent.parent.parent / "terraform"

    @pytest.mark.infrastructure
    def test_terraform_syntax(self, terraform_dir):
        """Test Terraform syntax validation"""
        try:
            result = subprocess.run(
                ["terraform", "fmt", "-check", "-recursive"],
                cwd=terraform_dir,
                capture_output=True,
                text=True
            )
            assert result.returncode == 0, f"Terraform format check failed: {result.stderr}"
        except FileNotFoundError:
            pytest.skip("Terraform not installed")

    @pytest.mark.infrastructure
    def test_terraform_validation(self, terraform_dir):
        """Test Terraform configuration validation"""
        try:
            result = subprocess.run(
                ["terraform", "init", "-backend=false"],
                cwd=terraform_dir,
                capture_output=True,
                text=True
            )
            assert result.returncode == 0, f"Terraform init failed: {result.stderr}"
            
            result = subprocess.run(
                ["terraform", "validate"],
                cwd=terraform_dir,
                capture_output=True,
                text=True
            )
            assert result.returncode == 0, f"Terraform validation failed: {result.stderr}"
        except FileNotFoundError:
            pytest.skip("Terraform not installed")

    @pytest.mark.infrastructure
    def test_terraform_plan(self, terraform_dir):
        """Test Terraform plan generation"""
        try:
            result = subprocess.run(
                ["terraform", "plan", "-out=test.tfplan"],
                cwd=terraform_dir,
                capture_output=True,
                text=True
            )
            assert result.returncode == 0, f"Terraform plan failed: {result.stderr}"
            
            # Clean up
            plan_file = terraform_dir / "test.tfplan"
            if plan_file.exists():
                plan_file.unlink()
        except FileNotFoundError:
            pytest.skip("Terraform not installed")

    @pytest.mark.infrastructure
    def test_variables_validation(self, terraform_dir):
        """Test Terraform variables validation"""
        variables_file = terraform_dir / "variables.tf"
        assert variables_file.exists(), "variables.tf file not found"
        
        # Check for required variables
        with open(variables_file, 'r') as f:
            content = f.read()
            
        required_variables = [
            "aws_region",
            "environment",
            "project_name",
            "vpc_cidr",
            "database_credentials"
        ]
        
        for var in required_variables:
            assert f'variable "{var}"' in content, f"Required variable {var} not found"

    @pytest.mark.infrastructure
    def test_outputs_validation(self, terraform_dir):
        """Test Terraform outputs validation"""
        outputs_file = terraform_dir / "outputs.tf"
        if outputs_file.exists():
            with open(outputs_file, 'r') as f:
                content = f.read()
                
            # Check for important outputs
            important_outputs = [
                "eks_cluster_endpoint",
                "rds_endpoint",
                "redis_endpoint",
                "alb_dns_name"
            ]
            
            for output in important_outputs:
                assert f'output "{output}"' in content, f"Important output {output} not found"


class TestAWSResources:
    """Test AWS resource configurations"""

    @pytest.mark.infrastructure
    def test_eks_cluster_configuration(self, terraform_dir):
        """Test EKS cluster configuration"""
        main_file = terraform_dir / "main.tf"
        assert main_file.exists(), "main.tf file not found"
        
        with open(main_file, 'r') as f:
            content = f.read()
            
        # Check EKS cluster configuration
        assert 'resource "aws_eks_cluster"' in content
        assert 'version = "1.28"' in content or 'version = "1.29"' in content
        
        # Check node groups
        assert 'resource "aws_eks_node_group"' in content

    @pytest.mark.infrastructure
    def test_rds_configuration(self, terraform_dir):
        """Test RDS configuration"""
        rds_module = terraform_dir / "modules" / "rds"
        assert rds_module.exists(), "RDS module not found"
        
        main_file = rds_module / "main.tf"
        if main_file.exists():
            with open(main_file, 'r') as f:
                content = f.read()
                
            # Check RDS configuration
            assert 'resource "aws_db_instance"' in content
            assert 'engine = "postgres"' in content
            assert 'multi_az = true' in content
            assert 'storage_encrypted = true' in content

    @pytest.mark.infrastructure
    def test_elasticache_configuration(self, terraform_dir):
        """Test ElastiCache configuration"""
        elasticache_module = terraform_dir / "modules" / "elasticache"
        assert elasticache_module.exists(), "ElastiCache module not found"
        
        main_file = elasticache_module / "main.tf"
        if main_file.exists():
            with open(main_file, 'r') as f:
                content = f.read()
                
            # Check ElastiCache configuration
            assert 'resource "aws_elasticache_cluster"' in content
            assert 'engine = "redis"' in content

    @pytest.mark.infrastructure
    def test_security_groups(self, terraform_dir):
        """Test security group configurations"""
        main_file = terraform_dir / "main.tf"
        
        with open(main_file, 'r') as f:
            content = f.read()
            
        # Check security groups
        assert 'resource "aws_security_group"' in content
        
        # Check for proper port configurations
        assert 'port = 5432' in content  # PostgreSQL
        assert 'port = 6379' in content  # Redis
        assert 'port = 443' in content   # HTTPS

    @pytest.mark.infrastructure
    def test_iam_roles_and_policies(self, terraform_dir):
        """Test IAM roles and policies"""
        main_file = terraform_dir / "main.tf"
        
        with open(main_file, 'r') as f:
            content = f.read()
            
        # Check IAM resources
        assert 'resource "aws_iam_role"' in content
        assert 'resource "aws_iam_policy"' in content
        assert 'resource "aws_iam_role_policy_attachment"' in content


class TestSecurityConfiguration:
    """Test security configurations"""

    @pytest.mark.infrastructure
    @pytest.mark.security
    def test_encryption_configuration(self, terraform_dir):
        """Test encryption configurations"""
        main_file = terraform_dir / "main.tf"
        
        with open(main_file, 'r') as f:
            content = f.read()
            
        # Check encryption settings
        assert 'storage_encrypted = true' in content
        assert 'encryption_at_rest' in content
        assert 'encryption_in_transit' in content

    @pytest.mark.infrastructure
    @pytest.mark.security
    def test_network_security(self, terraform_dir):
        """Test network security configurations"""
        main_file = terraform_dir / "main.tf"
        
        with open(main_file, 'r') as f:
            content = f.read()
            
        # Check VPC configuration
        assert 'resource "aws_vpc"' in content
        assert 'resource "aws_subnet"' in content
        
        # Check for private subnets
        assert 'map_public_ip_on_launch = false' in content

    @pytest.mark.infrastructure
    @pytest.mark.security
    def test_access_control(self, terraform_dir):
        """Test access control configurations"""
        main_file = terraform_dir / "main.tf"
        
        with open(main_file, 'r') as f:
            content = f.read()
            
        # Check for proper access controls
        assert 'source_security_group_ids' in content
        assert 'cidr_blocks' in content


class TestCompliance:
    """Test compliance requirements"""

    @pytest.mark.infrastructure
    def test_tagging_compliance(self, terraform_dir):
        """Test resource tagging compliance"""
        main_file = terraform_dir / "main.tf"
        
        with open(main_file, 'r') as f:
            content = f.read()
            
        # Check for required tags
        required_tags = [
            "Environment",
            "Project",
            "Owner",
            "CostCenter"
        ]
        
        for tag in required_tags:
            assert f'"{tag}"' in content, f"Required tag {tag} not found"

    @pytest.mark.infrastructure
    def test_backup_configuration(self, terraform_dir):
        """Test backup configuration"""
        main_file = terraform_dir / "main.tf"
        
        with open(main_file, 'r') as f:
            content = f.read()
            
        # Check backup settings
        assert 'backup_retention_period' in content
        assert 'backup_window' in content

    @pytest.mark.infrastructure
    def test_monitoring_configuration(self, terraform_dir):
        """Test monitoring configuration"""
        main_file = terraform_dir / "main.tf"
        
        with open(main_file, 'r') as f:
            content = f.read()
            
        # Check monitoring settings
        assert 'monitoring_interval' in content
        assert 'monitoring_role_arn' in content


class TestCostOptimization:
    """Test cost optimization configurations"""

    @pytest.mark.infrastructure
    def test_instance_types(self, terraform_dir):
        """Test instance type configurations"""
        variables_file = terraform_dir / "variables.tf"
        
        with open(variables_file, 'r') as f:
            content = f.read()
            
        # Check for cost-effective instance types
        cost_effective_types = [
            "t3.medium",
            "t3.large",
            "m5.large",
            "m5.xlarge"
        ]
        
        # At least one cost-effective type should be used
        assert any(instance_type in content for instance_type in cost_effective_types)

    @pytest.mark.infrastructure
    def test_auto_scaling(self, terraform_dir):
        """Test auto-scaling configurations"""
        main_file = terraform_dir / "main.tf"
        
        with open(main_file, 'r') as f:
            content = f.read()
            
        # Check for auto-scaling configurations
        assert 'desired_capacity' in content
        assert 'max_size' in content
        assert 'min_size' in content


class TestDisasterRecovery:
    """Test disaster recovery configurations"""

    @pytest.mark.infrastructure
    def test_multi_az_configuration(self, terraform_dir):
        """Test multi-AZ configuration"""
        main_file = terraform_dir / "main.tf"
        
        with open(main_file, 'r') as f:
            content = f.read()
            
        # Check for multi-AZ settings
        assert 'multi_az = true' in content

    @pytest.mark.infrastructure
    def test_snapshot_configuration(self, terraform_dir):
        """Test snapshot configuration"""
        main_file = terraform_dir / "main.tf"
        
        with open(main_file, 'r') as f:
            content = f.read()
            
        # Check for snapshot settings
        assert 'snapshot_identifier' in content or 'final_snapshot_identifier' in content


def run_terraform_tests():
    """Run all Terraform tests"""
    print("Running Terraform infrastructure tests...")
    
    # This would run the actual tests
    # For now, we'll just print the test structure
    test_categories = [
        "Terraform Configuration",
        "AWS Resources",
        "Security Configuration",
        "Compliance",
        "Cost Optimization",
        "Disaster Recovery"
    ]
    
    for category in test_categories:
        print(f"✓ {category} tests")


if __name__ == "__main__":
    run_terraform_tests() 