"""
Database Backup and Recovery Procedures

This module provides comprehensive backup and recovery procedures for the
quantum portfolio optimization database, including:
- Automated daily backups
- Point-in-time recovery
- Data archival strategies
- Disaster recovery procedures
"""

import os
import subprocess
import gzip
import shutil
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
import structlog
from pathlib import Path
import psycopg2
from psycopg2.extras import RealDictCursor
import json

logger = structlog.get_logger()

class DatabaseBackupManager:
    """
    Manages database backup and recovery operations
    """
    
    def __init__(self, 
                 db_config: Dict[str, str],
                 backup_dir: str = "/backups",
                 retention_days: int = 30):
        """
        Initialize backup manager
        
        Args:
            db_config: Database configuration dictionary
            backup_dir: Directory to store backups
            retention_days: Number of days to retain backups
        """
        self.db_config = db_config
        self.backup_dir = Path(backup_dir)
        self.retention_days = retention_days
        
        # Create backup directory if it doesn't exist
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        
        # Backup subdirectories
        self.full_backup_dir = self.backup_dir / "full"
        self.incremental_backup_dir = self.backup_dir / "incremental"
        self.archive_backup_dir = self.backup_dir / "archive"
        
        for dir_path in [self.full_backup_dir, self.incremental_backup_dir, self.archive_backup_dir]:
            dir_path.mkdir(exist_ok=True)
        
        logger.info("Database backup manager initialized", 
                   backup_dir=str(self.backup_dir),
                   retention_days=retention_days)
    
    def _get_connection_string(self) -> str:
        """Generate PostgreSQL connection string"""
        return (f"postgresql://{self.db_config['user']}:{self.db_config['password']}"
                f"@{self.db_config['host']}:{self.db_config['port']}/{self.db_config['database']}")
    
    def _get_pg_dump_command(self, output_file: str, format: str = "custom") -> List[str]:
        """Generate pg_dump command"""
        cmd = [
            "pg_dump",
            f"--host={self.db_config['host']}",
            f"--port={self.db_config['port']}",
            f"--username={self.db_config['user']}",
            f"--dbname={self.db_config['database']}",
            f"--format={format}",
            f"--file={output_file}",
            "--verbose",
            "--no-password"
        ]
        
        # Add format-specific options
        if format == "custom":
            cmd.extend(["--compress=9"])
        elif format == "plain":
            cmd.extend(["--schema-only"])
        
        return cmd
    
    def _get_pg_restore_command(self, input_file: str, format: str = "custom") -> List[str]:
        """Generate pg_restore command"""
        cmd = [
            "pg_restore",
            f"--host={self.db_config['host']}",
            f"--port={self.db_config['port']}",
            f"--username={self.db_config['user']}",
            f"--dbname={self.db_config['database']}",
            f"--format={format}",
            "--verbose",
            "--no-password",
            "--clean",  # Drop objects before recreating
            "--if-exists"  # Don't error if objects don't exist
        ]
        
        if format == "custom":
            cmd.extend(["--jobs=4"])  # Parallel restore
        
        cmd.append(input_file)
        return cmd
    
    def create_full_backup(self, compress: bool = True) -> Optional[str]:
        """
        Create a full database backup
        
        Args:
            compress: Whether to compress the backup file
            
        Returns:
            Path to backup file if successful, None otherwise
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"full_backup_{timestamp}.dump"
        backup_path = self.full_backup_dir / backup_filename
        
        try:
            # Set environment variable for password
            env = os.environ.copy()
            env['PGPASSWORD'] = self.db_config['password']
            
            # Create backup
            cmd = self._get_pg_dump_command(str(backup_path), "custom")
            
            logger.info("Starting full backup", backup_path=str(backup_path))
            result = subprocess.run(cmd, env=env, capture_output=True, text=True)
            
            if result.returncode == 0:
                # Compress if requested
                if compress:
                    compressed_path = backup_path.with_suffix('.dump.gz')
                    with open(backup_path, 'rb') as f_in:
                        with gzip.open(compressed_path, 'wb') as f_out:
                            shutil.copyfileobj(f_in, f_out)
                    
                    # Remove uncompressed file
                    backup_path.unlink()
                    backup_path = compressed_path
                
                # Create backup metadata
                self._create_backup_metadata(backup_path, "full")
                
                logger.info("Full backup completed successfully", 
                           backup_path=str(backup_path),
                           size_mb=backup_path.stat().st_size / (1024 * 1024))
                
                return str(backup_path)
            else:
                logger.error("Full backup failed", 
                           error=result.stderr,
                           return_code=result.returncode)
                return None
                
        except Exception as e:
            logger.error("Exception during full backup", error=str(e))
            return None
    
    def create_incremental_backup(self, since_backup: str = None) -> Optional[str]:
        """
        Create an incremental backup based on WAL (Write-Ahead Log) files
        
        Args:
            since_backup: Path to the base backup for incremental backup
            
        Returns:
            Path to backup file if successful, None otherwise
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"incremental_backup_{timestamp}.dump"
        backup_path = self.incremental_backup_dir / backup_filename
        
        try:
            # For incremental backup, we'll use pg_dump with specific tables
            # that have changed since the last backup
            env = os.environ.copy()
            env['PGPASSWORD'] = self.db_config['password']
            
            # Get list of tables that have been modified recently
            modified_tables = self._get_modified_tables(since_backup)
            
            if not modified_tables:
                logger.info("No tables modified since last backup, skipping incremental backup")
                return None
            
            # Create incremental backup with only modified tables
            cmd = [
                "pg_dump",
                f"--host={self.db_config['host']}",
                f"--port={self.db_config['port']}",
                f"--username={self.db_config['user']}",
                f"--dbname={self.db_config['database']}",
                "--format=custom",
                "--compress=9",
                f"--file={backup_path}",
                "--verbose",
                "--no-password"
            ]
            
            # Add table-specific options
            for table in modified_tables:
                cmd.extend(["--table", table])
            
            logger.info("Starting incremental backup", 
                       backup_path=str(backup_path),
                       modified_tables=modified_tables)
            
            result = subprocess.run(cmd, env=env, capture_output=True, text=True)
            
            if result.returncode == 0:
                # Create backup metadata
                self._create_backup_metadata(backup_path, "incremental", modified_tables)
                
                logger.info("Incremental backup completed successfully", 
                           backup_path=str(backup_path),
                           size_mb=backup_path.stat().st_size / (1024 * 1024))
                
                return str(backup_path)
            else:
                logger.error("Incremental backup failed", 
                           error=result.stderr,
                           return_code=result.returncode)
                return None
                
        except Exception as e:
            logger.error("Exception during incremental backup", error=str(e))
            return None
    
    def _get_modified_tables(self, since_backup: str = None) -> List[str]:
        """Get list of tables modified since last backup"""
        try:
            conn = psycopg2.connect(self._get_connection_string())
            cursor = conn.cursor()
            
            # Query to find tables with recent modifications
            query = """
            SELECT DISTINCT schemaname || '.' || tablename as table_name
            FROM pg_stat_user_tables
            WHERE last_vacuum > NOW() - INTERVAL '1 day'
               OR last_autovacuum > NOW() - INTERVAL '1 day'
               OR n_tup_ins > 0
               OR n_tup_upd > 0
               OR n_tup_del > 0
            ORDER BY table_name;
            """
            
            cursor.execute(query)
            tables = [row[0] for row in cursor.fetchall()]
            
            cursor.close()
            conn.close()
            
            return tables
            
        except Exception as e:
            logger.error("Failed to get modified tables", error=str(e))
            return []
    
    def restore_backup(self, backup_path: str, target_database: str = None) -> bool:
        """
        Restore database from backup
        
        Args:
            backup_path: Path to backup file
            target_database: Target database name (if different from source)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Determine backup format
            backup_path = Path(backup_path)
            if backup_path.suffix == '.gz':
                # Decompress backup
                decompressed_path = backup_path.with_suffix('')
                with gzip.open(backup_path, 'rb') as f_in:
                    with open(decompressed_path, 'wb') as f_out:
                        shutil.copyfileobj(f_in, f_out)
                backup_path = decompressed_path
            
            # Set environment variable for password
            env = os.environ.copy()
            env['PGPASSWORD'] = self.db_config['password']
            
            # Determine format and create restore command
            if backup_path.suffix == '.sql':
                format_type = "plain"
                cmd = [
                    "psql",
                    f"--host={self.db_config['host']}",
                    f"--port={self.db_config['port']}",
                    f"--username={self.db_config['user']}",
                    f"--dbname={target_database or self.db_config['database']}",
                    "--file", str(backup_path),
                    "--verbose",
                    "--no-password"
                ]
            else:
                format_type = "custom"
                cmd = self._get_pg_restore_command(str(backup_path), format_type)
                if target_database:
                    cmd[4] = f"--dbname={target_database}"
            
            logger.info("Starting database restore", 
                       backup_path=str(backup_path),
                       target_database=target_database or self.db_config['database'])
            
            result = subprocess.run(cmd, env=env, capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info("Database restore completed successfully")
                return True
            else:
                logger.error("Database restore failed", 
                           error=result.stderr,
                           return_code=result.returncode)
                return False
                
        except Exception as e:
            logger.error("Exception during database restore", error=str(e))
            return False
    
    def _create_backup_metadata(self, backup_path: Path, backup_type: str, 
                               modified_tables: List[str] = None) -> None:
        """Create metadata file for backup"""
        metadata = {
            "backup_type": backup_type,
            "created_at": datetime.now().isoformat(),
            "file_path": str(backup_path),
            "file_size_bytes": backup_path.stat().st_size,
            "database": self.db_config['database'],
            "host": self.db_config['host'],
            "modified_tables": modified_tables or []
        }
        
        metadata_path = backup_path.with_suffix('.metadata.json')
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
    
    def cleanup_old_backups(self) -> int:
        """
        Remove backups older than retention period
        
        Returns:
            Number of backups removed
        """
        cutoff_date = datetime.now() - timedelta(days=self.retention_days)
        removed_count = 0
        
        try:
            # Clean up full backups
            for backup_file in self.full_backup_dir.glob("*.dump*"):
                if backup_file.stat().st_mtime < cutoff_date.timestamp():
                    backup_file.unlink()
                    # Remove metadata file if it exists
                    metadata_file = backup_file.with_suffix('.metadata.json')
                    if metadata_file.exists():
                        metadata_file.unlink()
                    removed_count += 1
            
            # Clean up incremental backups
            for backup_file in self.incremental_backup_dir.glob("*.dump*"):
                if backup_file.stat().st_mtime < cutoff_date.timestamp():
                    backup_file.unlink()
                    metadata_file = backup_file.with_suffix('.metadata.json')
                    if metadata_file.exists():
                        metadata_file.unlink()
                    removed_count += 1
            
            logger.info("Cleanup completed", removed_count=removed_count)
            return removed_count
            
        except Exception as e:
            logger.error("Failed to cleanup old backups", error=str(e))
            return 0
    
    def list_backups(self) -> Dict[str, List[Dict[str, any]]]:
        """List all available backups"""
        backups = {
            "full": [],
            "incremental": [],
            "archive": []
        }
        
        try:
            # List full backups
            for backup_file in self.full_backup_dir.glob("*.dump*"):
                if backup_file.suffix not in ['.metadata.json']:
                    backup_info = {
                        "filename": backup_file.name,
                        "path": str(backup_file),
                        "size_mb": backup_file.stat().st_size / (1024 * 1024),
                        "created_at": datetime.fromtimestamp(backup_file.stat().st_mtime).isoformat()
                    }
                    
                    # Load metadata if available
                    metadata_file = backup_file.with_suffix('.metadata.json')
                    if metadata_file.exists():
                        with open(metadata_file, 'r') as f:
                            backup_info["metadata"] = json.load(f)
                    
                    backups["full"].append(backup_info)
            
            # List incremental backups
            for backup_file in self.incremental_backup_dir.glob("*.dump*"):
                if backup_file.suffix not in ['.metadata.json']:
                    backup_info = {
                        "filename": backup_file.name,
                        "path": str(backup_file),
                        "size_mb": backup_file.stat().st_size / (1024 * 1024),
                        "created_at": datetime.fromtimestamp(backup_file.stat().st_mtime).isoformat()
                    }
                    
                    metadata_file = backup_file.with_suffix('.metadata.json')
                    if metadata_file.exists():
                        with open(metadata_file, 'r') as f:
                            backup_info["metadata"] = json.load(f)
                    
                    backups["incremental"].append(backup_info)
            
            # Sort by creation date
            for backup_type in backups:
                backups[backup_type].sort(key=lambda x: x["created_at"], reverse=True)
            
            return backups
            
        except Exception as e:
            logger.error("Failed to list backups", error=str(e))
            return backups
    
    def verify_backup(self, backup_path: str) -> bool:
        """
        Verify backup file integrity
        
        Args:
            backup_path: Path to backup file
            
        Returns:
            True if backup is valid, False otherwise
        """
        try:
            backup_path = Path(backup_path)
            
            # Check if file exists
            if not backup_path.exists():
                logger.error("Backup file does not exist", backup_path=str(backup_path))
                return False
            
            # Check file size
            if backup_path.stat().st_size == 0:
                logger.error("Backup file is empty", backup_path=str(backup_path))
                return False
            
            # For custom format backups, try to list contents
            if backup_path.suffix in ['.dump', '.dump.gz']:
                env = os.environ.copy()
                env['PGPASSWORD'] = self.db_config['password']
                
                cmd = [
                    "pg_restore",
                    "--list",
                    str(backup_path)
                ]
                
                result = subprocess.run(cmd, env=env, capture_output=True, text=True)
                
                if result.returncode != 0:
                    logger.error("Backup verification failed", 
                               error=result.stderr,
                               return_code=result.returncode)
                    return False
            
            logger.info("Backup verification successful", backup_path=str(backup_path))
            return True
            
        except Exception as e:
            logger.error("Exception during backup verification", error=str(e))
            return False

# ============================================================================
# AUTOMATED BACKUP SCHEDULER
# ============================================================================

class BackupScheduler:
    """Automated backup scheduling and management"""
    
    def __init__(self, backup_manager: DatabaseBackupManager):
        self.backup_manager = backup_manager
        self.schedule_config = {
            "full_backup_interval_days": 7,
            "incremental_backup_interval_hours": 24,
            "backup_time": "02:00",  # 2 AM
            "max_concurrent_backups": 1
        }
    
    def schedule_daily_backup(self) -> bool:
        """Schedule daily backup operations"""
        try:
            # Create cron job for daily backup
            cron_entry = f"0 2 * * * /usr/bin/python3 {__file__} --daily-backup"
            
            # Add to crontab
            cmd = f"(crontab -l 2>/dev/null; echo '{cron_entry}') | crontab -"
            subprocess.run(cmd, shell=True, check=True)
            
            logger.info("Daily backup scheduled successfully")
            return True
            
        except Exception as e:
            logger.error("Failed to schedule daily backup", error=str(e))
            return False
    
    def run_scheduled_backup(self) -> bool:
        """Run scheduled backup operations"""
        try:
            # Check if full backup is needed
            last_full_backup = self._get_last_full_backup_date()
            days_since_full = (datetime.now() - last_full_backup).days if last_full_backup else 999
            
            if days_since_full >= self.schedule_config["full_backup_interval_days"]:
                logger.info("Running scheduled full backup")
                return self.backup_manager.create_full_backup() is not None
            else:
                logger.info("Running scheduled incremental backup")
                return self.backup_manager.create_incremental_backup() is not None
                
        except Exception as e:
            logger.error("Failed to run scheduled backup", error=str(e))
            return False
    
    def _get_last_full_backup_date(self) -> Optional[datetime]:
        """Get the date of the last full backup"""
        try:
            backups = self.backup_manager.list_backups()
            if backups["full"]:
                return datetime.fromisoformat(backups["full"][0]["created_at"])
            return None
        except Exception as e:
            logger.error("Failed to get last full backup date", error=str(e))
            return None

# ============================================================================
# DISASTER RECOVERY PROCEDURES
# ============================================================================

class DisasterRecoveryManager:
    """Manages disaster recovery procedures"""
    
    def __init__(self, backup_manager: DatabaseBackupManager):
        self.backup_manager = backup_manager
    
    def create_recovery_plan(self, scenario: str) -> Dict[str, any]:
        """
        Create disaster recovery plan for different scenarios
        
        Args:
            scenario: Type of disaster scenario ('data_corruption', 'hardware_failure', 'natural_disaster')
            
        Returns:
            Recovery plan dictionary
        """
        plans = {
            "data_corruption": {
                "steps": [
                    "1. Stop all database connections",
                    "2. Identify the extent of corruption",
                    "3. Restore from most recent full backup",
                    "4. Apply incremental backups if available",
                    "5. Verify data integrity",
                    "6. Restart database services"
                ],
                "estimated_time": "2-4 hours",
                "data_loss": "Minimal (depends on backup frequency)"
            },
            "hardware_failure": {
                "steps": [
                    "1. Assess hardware damage",
                    "2. Provision new hardware",
                    "3. Install PostgreSQL and dependencies",
                    "4. Restore from off-site backup",
                    "5. Update DNS and network configuration",
                    "6. Verify system functionality"
                ],
                "estimated_time": "4-8 hours",
                "data_loss": "Minimal (with proper off-site backups)"
            },
            "natural_disaster": {
                "steps": [
                    "1. Activate disaster recovery site",
                    "2. Restore from geographically distributed backup",
                    "3. Update all network configurations",
                    "4. Verify data consistency across systems",
                    "5. Test application functionality",
                    "6. Communicate status to stakeholders"
                ],
                "estimated_time": "8-24 hours",
                "data_loss": "Minimal (with geo-distributed backups)"
            }
        }
        
        return plans.get(scenario, {"error": "Unknown scenario"})
    
    def execute_recovery_plan(self, scenario: str, backup_path: str = None) -> bool:
        """
        Execute disaster recovery plan
        
        Args:
            scenario: Disaster scenario type
            backup_path: Path to backup file for restoration
            
        Returns:
            True if recovery successful, False otherwise
        """
        try:
            plan = self.create_recovery_plan(scenario)
            
            logger.info("Starting disaster recovery", scenario=scenario)
            
            if scenario == "data_corruption":
                return self._recover_from_data_corruption(backup_path)
            elif scenario == "hardware_failure":
                return self._recover_from_hardware_failure(backup_path)
            elif scenario == "natural_disaster":
                return self._recover_from_natural_disaster(backup_path)
            else:
                logger.error("Unknown disaster scenario", scenario=scenario)
                return False
                
        except Exception as e:
            logger.error("Failed to execute recovery plan", error=str(e))
            return False
    
    def _recover_from_data_corruption(self, backup_path: str = None) -> bool:
        """Recover from data corruption scenario"""
        try:
            # Find best available backup if not specified
            if not backup_path:
                backups = self.backup_manager.list_backups()
                if backups["full"]:
                    backup_path = backups["full"][0]["path"]
                else:
                    logger.error("No backup available for recovery")
                    return False
            
            # Verify backup integrity
            if not self.backup_manager.verify_backup(backup_path):
                logger.error("Backup verification failed")
                return False
            
            # Restore database
            success = self.backup_manager.restore_backup(backup_path)
            
            if success:
                logger.info("Data corruption recovery completed successfully")
            else:
                logger.error("Data corruption recovery failed")
            
            return success
            
        except Exception as e:
            logger.error("Exception during data corruption recovery", error=str(e))
            return False
    
    def _recover_from_hardware_failure(self, backup_path: str = None) -> bool:
        """Recover from hardware failure scenario"""
        # Similar to data corruption but with additional hardware setup steps
        return self._recover_from_data_corruption(backup_path)
    
    def _recover_from_natural_disaster(self, backup_path: str = None) -> bool:
        """Recover from natural disaster scenario"""
        # Similar to hardware failure but with geo-distributed considerations
        return self._recover_from_data_corruption(backup_path)

# ============================================================================
# COMMAND LINE INTERFACE
# ============================================================================

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Database Backup and Recovery Manager")
    parser.add_argument("--full-backup", action="store_true", help="Create full backup")
    parser.add_argument("--incremental-backup", action="store_true", help="Create incremental backup")
    parser.add_argument("--restore", type=str, help="Restore from backup file")
    parser.add_argument("--list-backups", action="store_true", help="List available backups")
    parser.add_argument("--cleanup", action="store_true", help="Clean up old backups")
    parser.add_argument("--verify", type=str, help="Verify backup file")
    parser.add_argument("--daily-backup", action="store_true", help="Run scheduled daily backup")
    parser.add_argument("--schedule", action="store_true", help="Schedule daily backups")
    
    args = parser.parse_args()
    
    # Initialize backup manager (you'll need to provide actual DB config)
    db_config = {
        "host": "localhost",
        "port": "5432",
        "database": "quantum_portfolio",
        "user": "quantum_app",
        "password": "secure_password"
    }
    
    backup_manager = DatabaseBackupManager(db_config)
    
    if args.full_backup:
        result = backup_manager.create_full_backup()
        print(f"Full backup: {'Success' if result else 'Failed'}")
    
    elif args.incremental_backup:
        result = backup_manager.create_incremental_backup()
        print(f"Incremental backup: {'Success' if result else 'Failed'}")
    
    elif args.restore:
        result = backup_manager.restore_backup(args.restore)
        print(f"Restore: {'Success' if result else 'Failed'}")
    
    elif args.list_backups:
        backups = backup_manager.list_backups()
        print(json.dumps(backups, indent=2))
    
    elif args.cleanup:
        removed = backup_manager.cleanup_old_backups()
        print(f"Removed {removed} old backups")
    
    elif args.verify:
        result = backup_manager.verify_backup(args.verify)
        print(f"Verification: {'Success' if result else 'Failed'}")
    
    elif args.daily_backup:
        scheduler = BackupScheduler(backup_manager)
        result = scheduler.run_scheduled_backup()
        print(f"Scheduled backup: {'Success' if result else 'Failed'}")
    
    elif args.schedule:
        scheduler = BackupScheduler(backup_manager)
        result = scheduler.schedule_daily_backup()
        print(f"Schedule setup: {'Success' if result else 'Failed'}")
    
    else:
        parser.print_help() 
Database Backup and Recovery Procedures

This module provides comprehensive backup and recovery procedures for the
quantum portfolio optimization database, including:
- Automated daily backups
- Point-in-time recovery
- Data archival strategies
- Disaster recovery procedures
"""

import os
import subprocess
import gzip
import shutil
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
import structlog
from pathlib import Path
import psycopg2
from psycopg2.extras import RealDictCursor
import json

logger = structlog.get_logger()

class DatabaseBackupManager:
    """
    Manages database backup and recovery operations
    """
    
    def __init__(self, 
                 db_config: Dict[str, str],
                 backup_dir: str = "/backups",
                 retention_days: int = 30):
        """
        Initialize backup manager
        
        Args:
            db_config: Database configuration dictionary
            backup_dir: Directory to store backups
            retention_days: Number of days to retain backups
        """
        self.db_config = db_config
        self.backup_dir = Path(backup_dir)
        self.retention_days = retention_days
        
        # Create backup directory if it doesn't exist
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        
        # Backup subdirectories
        self.full_backup_dir = self.backup_dir / "full"
        self.incremental_backup_dir = self.backup_dir / "incremental"
        self.archive_backup_dir = self.backup_dir / "archive"
        
        for dir_path in [self.full_backup_dir, self.incremental_backup_dir, self.archive_backup_dir]:
            dir_path.mkdir(exist_ok=True)
        
        logger.info("Database backup manager initialized", 
                   backup_dir=str(self.backup_dir),
                   retention_days=retention_days)
    
    def _get_connection_string(self) -> str:
        """Generate PostgreSQL connection string"""
        return (f"postgresql://{self.db_config['user']}:{self.db_config['password']}"
                f"@{self.db_config['host']}:{self.db_config['port']}/{self.db_config['database']}")
    
    def _get_pg_dump_command(self, output_file: str, format: str = "custom") -> List[str]:
        """Generate pg_dump command"""
        cmd = [
            "pg_dump",
            f"--host={self.db_config['host']}",
            f"--port={self.db_config['port']}",
            f"--username={self.db_config['user']}",
            f"--dbname={self.db_config['database']}",
            f"--format={format}",
            f"--file={output_file}",
            "--verbose",
            "--no-password"
        ]
        
        # Add format-specific options
        if format == "custom":
            cmd.extend(["--compress=9"])
        elif format == "plain":
            cmd.extend(["--schema-only"])
        
        return cmd
    
    def _get_pg_restore_command(self, input_file: str, format: str = "custom") -> List[str]:
        """Generate pg_restore command"""
        cmd = [
            "pg_restore",
            f"--host={self.db_config['host']}",
            f"--port={self.db_config['port']}",
            f"--username={self.db_config['user']}",
            f"--dbname={self.db_config['database']}",
            f"--format={format}",
            "--verbose",
            "--no-password",
            "--clean",  # Drop objects before recreating
            "--if-exists"  # Don't error if objects don't exist
        ]
        
        if format == "custom":
            cmd.extend(["--jobs=4"])  # Parallel restore
        
        cmd.append(input_file)
        return cmd
    
    def create_full_backup(self, compress: bool = True) -> Optional[str]:
        """
        Create a full database backup
        
        Args:
            compress: Whether to compress the backup file
            
        Returns:
            Path to backup file if successful, None otherwise
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"full_backup_{timestamp}.dump"
        backup_path = self.full_backup_dir / backup_filename
        
        try:
            # Set environment variable for password
            env = os.environ.copy()
            env['PGPASSWORD'] = self.db_config['password']
            
            # Create backup
            cmd = self._get_pg_dump_command(str(backup_path), "custom")
            
            logger.info("Starting full backup", backup_path=str(backup_path))
            result = subprocess.run(cmd, env=env, capture_output=True, text=True)
            
            if result.returncode == 0:
                # Compress if requested
                if compress:
                    compressed_path = backup_path.with_suffix('.dump.gz')
                    with open(backup_path, 'rb') as f_in:
                        with gzip.open(compressed_path, 'wb') as f_out:
                            shutil.copyfileobj(f_in, f_out)
                    
                    # Remove uncompressed file
                    backup_path.unlink()
                    backup_path = compressed_path
                
                # Create backup metadata
                self._create_backup_metadata(backup_path, "full")
                
                logger.info("Full backup completed successfully", 
                           backup_path=str(backup_path),
                           size_mb=backup_path.stat().st_size / (1024 * 1024))
                
                return str(backup_path)
            else:
                logger.error("Full backup failed", 
                           error=result.stderr,
                           return_code=result.returncode)
                return None
                
        except Exception as e:
            logger.error("Exception during full backup", error=str(e))
            return None
    
    def create_incremental_backup(self, since_backup: str = None) -> Optional[str]:
        """
        Create an incremental backup based on WAL (Write-Ahead Log) files
        
        Args:
            since_backup: Path to the base backup for incremental backup
            
        Returns:
            Path to backup file if successful, None otherwise
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"incremental_backup_{timestamp}.dump"
        backup_path = self.incremental_backup_dir / backup_filename
        
        try:
            # For incremental backup, we'll use pg_dump with specific tables
            # that have changed since the last backup
            env = os.environ.copy()
            env['PGPASSWORD'] = self.db_config['password']
            
            # Get list of tables that have been modified recently
            modified_tables = self._get_modified_tables(since_backup)
            
            if not modified_tables:
                logger.info("No tables modified since last backup, skipping incremental backup")
                return None
            
            # Create incremental backup with only modified tables
            cmd = [
                "pg_dump",
                f"--host={self.db_config['host']}",
                f"--port={self.db_config['port']}",
                f"--username={self.db_config['user']}",
                f"--dbname={self.db_config['database']}",
                "--format=custom",
                "--compress=9",
                f"--file={backup_path}",
                "--verbose",
                "--no-password"
            ]
            
            # Add table-specific options
            for table in modified_tables:
                cmd.extend(["--table", table])
            
            logger.info("Starting incremental backup", 
                       backup_path=str(backup_path),
                       modified_tables=modified_tables)
            
            result = subprocess.run(cmd, env=env, capture_output=True, text=True)
            
            if result.returncode == 0:
                # Create backup metadata
                self._create_backup_metadata(backup_path, "incremental", modified_tables)
                
                logger.info("Incremental backup completed successfully", 
                           backup_path=str(backup_path),
                           size_mb=backup_path.stat().st_size / (1024 * 1024))
                
                return str(backup_path)
            else:
                logger.error("Incremental backup failed", 
                           error=result.stderr,
                           return_code=result.returncode)
                return None
                
        except Exception as e:
            logger.error("Exception during incremental backup", error=str(e))
            return None
    
    def _get_modified_tables(self, since_backup: str = None) -> List[str]:
        """Get list of tables modified since last backup"""
        try:
            conn = psycopg2.connect(self._get_connection_string())
            cursor = conn.cursor()
            
            # Query to find tables with recent modifications
            query = """
            SELECT DISTINCT schemaname || '.' || tablename as table_name
            FROM pg_stat_user_tables
            WHERE last_vacuum > NOW() - INTERVAL '1 day'
               OR last_autovacuum > NOW() - INTERVAL '1 day'
               OR n_tup_ins > 0
               OR n_tup_upd > 0
               OR n_tup_del > 0
            ORDER BY table_name;
            """
            
            cursor.execute(query)
            tables = [row[0] for row in cursor.fetchall()]
            
            cursor.close()
            conn.close()
            
            return tables
            
        except Exception as e:
            logger.error("Failed to get modified tables", error=str(e))
            return []
    
    def restore_backup(self, backup_path: str, target_database: str = None) -> bool:
        """
        Restore database from backup
        
        Args:
            backup_path: Path to backup file
            target_database: Target database name (if different from source)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Determine backup format
            backup_path = Path(backup_path)
            if backup_path.suffix == '.gz':
                # Decompress backup
                decompressed_path = backup_path.with_suffix('')
                with gzip.open(backup_path, 'rb') as f_in:
                    with open(decompressed_path, 'wb') as f_out:
                        shutil.copyfileobj(f_in, f_out)
                backup_path = decompressed_path
            
            # Set environment variable for password
            env = os.environ.copy()
            env['PGPASSWORD'] = self.db_config['password']
            
            # Determine format and create restore command
            if backup_path.suffix == '.sql':
                format_type = "plain"
                cmd = [
                    "psql",
                    f"--host={self.db_config['host']}",
                    f"--port={self.db_config['port']}",
                    f"--username={self.db_config['user']}",
                    f"--dbname={target_database or self.db_config['database']}",
                    "--file", str(backup_path),
                    "--verbose",
                    "--no-password"
                ]
            else:
                format_type = "custom"
                cmd = self._get_pg_restore_command(str(backup_path), format_type)
                if target_database:
                    cmd[4] = f"--dbname={target_database}"
            
            logger.info("Starting database restore", 
                       backup_path=str(backup_path),
                       target_database=target_database or self.db_config['database'])
            
            result = subprocess.run(cmd, env=env, capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info("Database restore completed successfully")
                return True
            else:
                logger.error("Database restore failed", 
                           error=result.stderr,
                           return_code=result.returncode)
                return False
                
        except Exception as e:
            logger.error("Exception during database restore", error=str(e))
            return False
    
    def _create_backup_metadata(self, backup_path: Path, backup_type: str, 
                               modified_tables: List[str] = None) -> None:
        """Create metadata file for backup"""
        metadata = {
            "backup_type": backup_type,
            "created_at": datetime.now().isoformat(),
            "file_path": str(backup_path),
            "file_size_bytes": backup_path.stat().st_size,
            "database": self.db_config['database'],
            "host": self.db_config['host'],
            "modified_tables": modified_tables or []
        }
        
        metadata_path = backup_path.with_suffix('.metadata.json')
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
    
    def cleanup_old_backups(self) -> int:
        """
        Remove backups older than retention period
        
        Returns:
            Number of backups removed
        """
        cutoff_date = datetime.now() - timedelta(days=self.retention_days)
        removed_count = 0
        
        try:
            # Clean up full backups
            for backup_file in self.full_backup_dir.glob("*.dump*"):
                if backup_file.stat().st_mtime < cutoff_date.timestamp():
                    backup_file.unlink()
                    # Remove metadata file if it exists
                    metadata_file = backup_file.with_suffix('.metadata.json')
                    if metadata_file.exists():
                        metadata_file.unlink()
                    removed_count += 1
            
            # Clean up incremental backups
            for backup_file in self.incremental_backup_dir.glob("*.dump*"):
                if backup_file.stat().st_mtime < cutoff_date.timestamp():
                    backup_file.unlink()
                    metadata_file = backup_file.with_suffix('.metadata.json')
                    if metadata_file.exists():
                        metadata_file.unlink()
                    removed_count += 1
            
            logger.info("Cleanup completed", removed_count=removed_count)
            return removed_count
            
        except Exception as e:
            logger.error("Failed to cleanup old backups", error=str(e))
            return 0
    
    def list_backups(self) -> Dict[str, List[Dict[str, any]]]:
        """List all available backups"""
        backups = {
            "full": [],
            "incremental": [],
            "archive": []
        }
        
        try:
            # List full backups
            for backup_file in self.full_backup_dir.glob("*.dump*"):
                if backup_file.suffix not in ['.metadata.json']:
                    backup_info = {
                        "filename": backup_file.name,
                        "path": str(backup_file),
                        "size_mb": backup_file.stat().st_size / (1024 * 1024),
                        "created_at": datetime.fromtimestamp(backup_file.stat().st_mtime).isoformat()
                    }
                    
                    # Load metadata if available
                    metadata_file = backup_file.with_suffix('.metadata.json')
                    if metadata_file.exists():
                        with open(metadata_file, 'r') as f:
                            backup_info["metadata"] = json.load(f)
                    
                    backups["full"].append(backup_info)
            
            # List incremental backups
            for backup_file in self.incremental_backup_dir.glob("*.dump*"):
                if backup_file.suffix not in ['.metadata.json']:
                    backup_info = {
                        "filename": backup_file.name,
                        "path": str(backup_file),
                        "size_mb": backup_file.stat().st_size / (1024 * 1024),
                        "created_at": datetime.fromtimestamp(backup_file.stat().st_mtime).isoformat()
                    }
                    
                    metadata_file = backup_file.with_suffix('.metadata.json')
                    if metadata_file.exists():
                        with open(metadata_file, 'r') as f:
                            backup_info["metadata"] = json.load(f)
                    
                    backups["incremental"].append(backup_info)
            
            # Sort by creation date
            for backup_type in backups:
                backups[backup_type].sort(key=lambda x: x["created_at"], reverse=True)
            
            return backups
            
        except Exception as e:
            logger.error("Failed to list backups", error=str(e))
            return backups
    
    def verify_backup(self, backup_path: str) -> bool:
        """
        Verify backup file integrity
        
        Args:
            backup_path: Path to backup file
            
        Returns:
            True if backup is valid, False otherwise
        """
        try:
            backup_path = Path(backup_path)
            
            # Check if file exists
            if not backup_path.exists():
                logger.error("Backup file does not exist", backup_path=str(backup_path))
                return False
            
            # Check file size
            if backup_path.stat().st_size == 0:
                logger.error("Backup file is empty", backup_path=str(backup_path))
                return False
            
            # For custom format backups, try to list contents
            if backup_path.suffix in ['.dump', '.dump.gz']:
                env = os.environ.copy()
                env['PGPASSWORD'] = self.db_config['password']
                
                cmd = [
                    "pg_restore",
                    "--list",
                    str(backup_path)
                ]
                
                result = subprocess.run(cmd, env=env, capture_output=True, text=True)
                
                if result.returncode != 0:
                    logger.error("Backup verification failed", 
                               error=result.stderr,
                               return_code=result.returncode)
                    return False
            
            logger.info("Backup verification successful", backup_path=str(backup_path))
            return True
            
        except Exception as e:
            logger.error("Exception during backup verification", error=str(e))
            return False

# ============================================================================
# AUTOMATED BACKUP SCHEDULER
# ============================================================================

class BackupScheduler:
    """Automated backup scheduling and management"""
    
    def __init__(self, backup_manager: DatabaseBackupManager):
        self.backup_manager = backup_manager
        self.schedule_config = {
            "full_backup_interval_days": 7,
            "incremental_backup_interval_hours": 24,
            "backup_time": "02:00",  # 2 AM
            "max_concurrent_backups": 1
        }
    
    def schedule_daily_backup(self) -> bool:
        """Schedule daily backup operations"""
        try:
            # Create cron job for daily backup
            cron_entry = f"0 2 * * * /usr/bin/python3 {__file__} --daily-backup"
            
            # Add to crontab
            cmd = f"(crontab -l 2>/dev/null; echo '{cron_entry}') | crontab -"
            subprocess.run(cmd, shell=True, check=True)
            
            logger.info("Daily backup scheduled successfully")
            return True
            
        except Exception as e:
            logger.error("Failed to schedule daily backup", error=str(e))
            return False
    
    def run_scheduled_backup(self) -> bool:
        """Run scheduled backup operations"""
        try:
            # Check if full backup is needed
            last_full_backup = self._get_last_full_backup_date()
            days_since_full = (datetime.now() - last_full_backup).days if last_full_backup else 999
            
            if days_since_full >= self.schedule_config["full_backup_interval_days"]:
                logger.info("Running scheduled full backup")
                return self.backup_manager.create_full_backup() is not None
            else:
                logger.info("Running scheduled incremental backup")
                return self.backup_manager.create_incremental_backup() is not None
                
        except Exception as e:
            logger.error("Failed to run scheduled backup", error=str(e))
            return False
    
    def _get_last_full_backup_date(self) -> Optional[datetime]:
        """Get the date of the last full backup"""
        try:
            backups = self.backup_manager.list_backups()
            if backups["full"]:
                return datetime.fromisoformat(backups["full"][0]["created_at"])
            return None
        except Exception as e:
            logger.error("Failed to get last full backup date", error=str(e))
            return None

# ============================================================================
# DISASTER RECOVERY PROCEDURES
# ============================================================================

class DisasterRecoveryManager:
    """Manages disaster recovery procedures"""
    
    def __init__(self, backup_manager: DatabaseBackupManager):
        self.backup_manager = backup_manager
    
    def create_recovery_plan(self, scenario: str) -> Dict[str, any]:
        """
        Create disaster recovery plan for different scenarios
        
        Args:
            scenario: Type of disaster scenario ('data_corruption', 'hardware_failure', 'natural_disaster')
            
        Returns:
            Recovery plan dictionary
        """
        plans = {
            "data_corruption": {
                "steps": [
                    "1. Stop all database connections",
                    "2. Identify the extent of corruption",
                    "3. Restore from most recent full backup",
                    "4. Apply incremental backups if available",
                    "5. Verify data integrity",
                    "6. Restart database services"
                ],
                "estimated_time": "2-4 hours",
                "data_loss": "Minimal (depends on backup frequency)"
            },
            "hardware_failure": {
                "steps": [
                    "1. Assess hardware damage",
                    "2. Provision new hardware",
                    "3. Install PostgreSQL and dependencies",
                    "4. Restore from off-site backup",
                    "5. Update DNS and network configuration",
                    "6. Verify system functionality"
                ],
                "estimated_time": "4-8 hours",
                "data_loss": "Minimal (with proper off-site backups)"
            },
            "natural_disaster": {
                "steps": [
                    "1. Activate disaster recovery site",
                    "2. Restore from geographically distributed backup",
                    "3. Update all network configurations",
                    "4. Verify data consistency across systems",
                    "5. Test application functionality",
                    "6. Communicate status to stakeholders"
                ],
                "estimated_time": "8-24 hours",
                "data_loss": "Minimal (with geo-distributed backups)"
            }
        }
        
        return plans.get(scenario, {"error": "Unknown scenario"})
    
    def execute_recovery_plan(self, scenario: str, backup_path: str = None) -> bool:
        """
        Execute disaster recovery plan
        
        Args:
            scenario: Disaster scenario type
            backup_path: Path to backup file for restoration
            
        Returns:
            True if recovery successful, False otherwise
        """
        try:
            plan = self.create_recovery_plan(scenario)
            
            logger.info("Starting disaster recovery", scenario=scenario)
            
            if scenario == "data_corruption":
                return self._recover_from_data_corruption(backup_path)
            elif scenario == "hardware_failure":
                return self._recover_from_hardware_failure(backup_path)
            elif scenario == "natural_disaster":
                return self._recover_from_natural_disaster(backup_path)
            else:
                logger.error("Unknown disaster scenario", scenario=scenario)
                return False
                
        except Exception as e:
            logger.error("Failed to execute recovery plan", error=str(e))
            return False
    
    def _recover_from_data_corruption(self, backup_path: str = None) -> bool:
        """Recover from data corruption scenario"""
        try:
            # Find best available backup if not specified
            if not backup_path:
                backups = self.backup_manager.list_backups()
                if backups["full"]:
                    backup_path = backups["full"][0]["path"]
                else:
                    logger.error("No backup available for recovery")
                    return False
            
            # Verify backup integrity
            if not self.backup_manager.verify_backup(backup_path):
                logger.error("Backup verification failed")
                return False
            
            # Restore database
            success = self.backup_manager.restore_backup(backup_path)
            
            if success:
                logger.info("Data corruption recovery completed successfully")
            else:
                logger.error("Data corruption recovery failed")
            
            return success
            
        except Exception as e:
            logger.error("Exception during data corruption recovery", error=str(e))
            return False
    
    def _recover_from_hardware_failure(self, backup_path: str = None) -> bool:
        """Recover from hardware failure scenario"""
        # Similar to data corruption but with additional hardware setup steps
        return self._recover_from_data_corruption(backup_path)
    
    def _recover_from_natural_disaster(self, backup_path: str = None) -> bool:
        """Recover from natural disaster scenario"""
        # Similar to hardware failure but with geo-distributed considerations
        return self._recover_from_data_corruption(backup_path)

# ============================================================================
# COMMAND LINE INTERFACE
# ============================================================================

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Database Backup and Recovery Manager")
    parser.add_argument("--full-backup", action="store_true", help="Create full backup")
    parser.add_argument("--incremental-backup", action="store_true", help="Create incremental backup")
    parser.add_argument("--restore", type=str, help="Restore from backup file")
    parser.add_argument("--list-backups", action="store_true", help="List available backups")
    parser.add_argument("--cleanup", action="store_true", help="Clean up old backups")
    parser.add_argument("--verify", type=str, help="Verify backup file")
    parser.add_argument("--daily-backup", action="store_true", help="Run scheduled daily backup")
    parser.add_argument("--schedule", action="store_true", help="Schedule daily backups")
    
    args = parser.parse_args()
    
    # Initialize backup manager (you'll need to provide actual DB config)
    db_config = {
        "host": "localhost",
        "port": "5432",
        "database": "quantum_portfolio",
        "user": "quantum_app",
        "password": "secure_password"
    }
    
    backup_manager = DatabaseBackupManager(db_config)
    
    if args.full_backup:
        result = backup_manager.create_full_backup()
        print(f"Full backup: {'Success' if result else 'Failed'}")
    
    elif args.incremental_backup:
        result = backup_manager.create_incremental_backup()
        print(f"Incremental backup: {'Success' if result else 'Failed'}")
    
    elif args.restore:
        result = backup_manager.restore_backup(args.restore)
        print(f"Restore: {'Success' if result else 'Failed'}")
    
    elif args.list_backups:
        backups = backup_manager.list_backups()
        print(json.dumps(backups, indent=2))
    
    elif args.cleanup:
        removed = backup_manager.cleanup_old_backups()
        print(f"Removed {removed} old backups")
    
    elif args.verify:
        result = backup_manager.verify_backup(args.verify)
        print(f"Verification: {'Success' if result else 'Failed'}")
    
    elif args.daily_backup:
        scheduler = BackupScheduler(backup_manager)
        result = scheduler.run_scheduled_backup()
        print(f"Scheduled backup: {'Success' if result else 'Failed'}")
    
    elif args.schedule:
        scheduler = BackupScheduler(backup_manager)
        result = scheduler.schedule_daily_backup()
        print(f"Schedule setup: {'Success' if result else 'Failed'}")
    
    else:
        parser.print_help() 