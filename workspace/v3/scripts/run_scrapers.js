const { exec } = require('child_process');
const path = require('path');
const fs = require('fs');

// Directory containing the scraper files
const scrapersDir = path.join(__dirname, '../completed');

// Array of scraper files to run
const scraperFiles = [
  '111.js',
  '1249.js', 
  '125.js',
  '245.js',
  '84.js',
  '104_crawler.py',
  '113.py',
  '611.py',
  '77.js',
  '84.js',
  '602.js',
];

// Function to run a scraper file
function runScraper(file) {
  return new Promise((resolve, reject) => {
    const filePath = path.join(scrapersDir, file);
    const ext = path.extname(file);
    
    let command;
    if (ext === '.js') {
      command = `node "${filePath}"`;
    } else if (ext === '.py') {
      command = `python "${filePath}"`;
    } else {
      return reject(new Error(`Unsupported file type: ${file}`));
    }

    console.log(`Running ${file}...`);
    
    exec(command, (error, stdout, stderr) => {
      if (error) {
        console.error(`Error running ${file}:`);
        console.error(stderr);
        reject(error);
      } else {
        console.log(`Completed ${file}`);
        console.log(stdout);
        resolve();
      }
    });
  });
}

// Main function to run all scrapers
async function runAllScrapers() {
  try {
    for (const file of scraperFiles) {
      await runScraper(file);
    }
    console.log('All scrapers completed successfully');
  } catch (error) {
    console.error('Error running scrapers:', error);
    process.exit(1);
  }
}

// Run the script
runAllScrapers();
