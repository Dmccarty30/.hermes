"""Main entry point for the job scraper"""

import sys
import os
import asyncio
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from core.config.env import EnvironmentConfig
from core.utils.logging import LoggerSetup
from core.crawlers.test_job_scraper import main

def setup_environment():
    """Initialize environment and logging"""
    try:
        # Initialize environment configuration
        config = EnvironmentConfig()
        
        # Set up logging
        logger_setup = LoggerSetup()
        logger = logger_setup.get_component_logger('scraper')
        logger.info("Environment and logging initialized successfully")
        
        return config, logger
    except Exception as e:
        print(f"Failed to initialize environment: {str(e)}")
        sys.exit(1)

async def run():
    """Run the scraper"""
    config, logger = setup_environment()
    try:
        await main()
    except Exception as e:
        logger.error(f"Scraper failed: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(run())