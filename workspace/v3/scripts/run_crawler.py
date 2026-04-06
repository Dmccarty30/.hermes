"""Main entry point for the job crawler"""

from asyncio.log import logger
import sys
import os
from pathlib import Path
import asyncio
import json
from datetime import datetime
from dotenv import load_dotenv


# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from core.utils.logging import LoggerSetup
from core.detection.url_validator import IBEWUrlValidator
from core.detection.job_board_coordinator import JobBoardCoordinator
from core.crawlers.smart_crawler import SmartCrawler

async def setup_environment():
    """Initialize environment and logging"""
    try:
        # Load .env file
        load_dotenv(project_root / '.env')

        # Set up logging
        logger_setup = LoggerSetup()
        logger = logger_setup.get_component_logger('crawler')
        logger.info("Environment initialized successfully")

        return logger
    except Exception as e:
        print(f"Failed to initialize environment: {str(e)}")
        sys.exit(1)

async def run():
    """Run the crawler"""
    logger = await setup_environment()

    try:
        # Setup paths using existing structure
        base_dir = Path(__file__).parent.parent
        data_dir = base_dir / 'data'
        outside_locals_path = data_dir / 'outside_locals.json'
        logs_dir = base_dir / 'logs'

        # Get credentials from .env
        bright_data_auth = os.getenv('BRIGHT_DATA_AUTH')
        if not bright_data_auth:
            raise ValueError("BRIGHT_DATA_AUTH not found in .env file")

        # Initialize components
        crawler = SmartCrawler(
            bright_data_auth=bright_data_auth,
            screenshots_dir=logs_dir,  # Screenshots will go in the existing logs directory
            screenshots_dir=logs_dir,
            max_concurrent=3
        )

        # Initialize validator
        validator = IBEWUrlValidator(outside_locals_path=str(outside_locals_path))

        # Initialize coordinator
        coordinator = JobBoardCoordinator(
            url_validator=validator,
            ml_detector=None,  # Will add later if needed
            content_analyzer=None  # Will add later if needed
            ml_detector=None,
            content_analyzer=None
        )

        # Run crawler
        results = await crawler.run()

        # Save results in respective local directories
        for local_data in results:
            local_number = local_data.get('local_number')
            if local_number:
                local_dir = base_dir / 'locals' / str(local_number)
job_board_dir = base_dir / 'data' / 'raw'
job_board_dir.mkdir(parents=True, exist_ok=True)

                # Save results
timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
result_file = job_board_dir / f'{hash(local_data.get("url"))}.json'

with open(result_file, 'w') as f:
    json.dump(local_data, f, indent=2)

logger.info(f"Saved results for Local {local_number}")

logger.info("Crawling completed successfully")

       # Optionally, you can add more processing or cleanup hereexcept Exception as e:
    except Exception as e:
        # Handle the exception
        print(f"An error occurred: {e}")
    finally:
        # Code that will run regardless of an exception
        print("Cleanup or final actions")

    try:
        data_dir = base_dir / 'data'
        outside_locals_path = data_dir / 'outside_locals.json'
        logs_dir = base_dir / 'logs'

        # Get credentials from .env
        bright_data_auth = os.getenv('BRIGHT_DATA_AUTH')
        if not bright_data_auth:
            raise ValueError("BRIGHT_DATA_AUTH not found in .env file")

        # Initialize components
        crawler = SmartCrawler(
            bright_data_auth=bright_data_auth,
            screenshots_dir=logs_dir,
            max_concurrent=3
        )

        # Initialize validator
        validator = IBEWUrlValidator(outside_locals_path=str(outside_locals_path))

        # Initialize coordinator
        coordinator = JobBoardCoordinator(
            url_validator=validator,
            ml_detector=None,
            content_analyzer=None
        )

        # Run crawler
        results = await crawler.run()

        # Save results in respective local directories
        for local_data in results:
            local_number = local_data.get('local_number')
            if local_number:
                local_dir = base_dir / 'locals' / str(local_number)
                job_board_dir = base_dir / 'data' / 'raw'
                job_board_dir.mkdir(parents=True, exist_ok=True)

                # Save results
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                result_file = job_board_dir / f'{hash(local_data.get("url"))}.json'

                with open(result_file, 'w') as f:
                    json.dump(local_data, f, indent=2)

                logger.info(f"Saved results for Local {local_number}")

        logger.info("Crawling completed successfully")

    except Exception as e:
logger.error(f"Crawler failed: {str(e)}")
sys.exit(1)

if __name__ == "__main__":
    asyncio.run(run())
