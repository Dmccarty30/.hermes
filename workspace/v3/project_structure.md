v3/
├── data/
│   ├── master.json             # Original master list
│   ├── outside_locals.json     # Filtered list of outside locals
│   └── verified_job_boards.json # Final verified URLs
│
├── core/
│   ├── detection/              # Job board detection components
│   │   ├── url_validator.py    # URL validation logic
│   │   ├── ml_detector.py      # ML-based detection
│   │   └── content_analyzer.py # Content analysis
│   │
│   ├── crawling/              # Crawling components
│   │   ├── smart_crawler.py   # Main crawler
│   │   └── page_fetcher.py    # Page content fetcher
│   │
│   ├── scraping/              # Scraping components
│   │   ├── job_scraper.py     # Time-aware scraper
│   │   └── parsers/           # Platform-specific parsers
│   │
│   ├── validation/            # Data validation
│   │   └── schema_validator.py # Validates against db_relationships
│   │
│   └── storage/              # Storage handling
│       ├── firestore.py      # Firestore operations
│       └── local_storage.py  # Local file operations
│
├── locals/                   # Per-local data storage
│   └── {local_number}/      # Created for each local
│       ├── data/
│       │   ├── raw/         # Raw HTML data
│       │   ├── structured/  # Parsed JSON data
│       │   └── job_board/   # Job board specific data
│       └── test_results/    # Analysis results
│
├── logs/                    # Logging directory
│   └── {component}_{date}.log
│
└── scripts/                 # Entry point scripts
    ├── run_crawler.py       # Runs crawling process
    ├── run_scraper.py       # Runs scraping process
    └── run_uploader.py      # Runs Firestore upload