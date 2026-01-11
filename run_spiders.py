#!/usr/bin/env python3
"""
Script to run multiple Scrapy spiders in parallel using subprocess.
"""
import os
import sys
import subprocess
import argparse
from typing import List, Dict, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

# Add the project directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import assessment spiders (optional - just for validation)
try:
    from ecommerce_scraper.spiders.masoko import MasokoSpider
    from ecommerce_scraper.spiders.phoneplacekenya import PhonePlaceKenyaSpider
    from ecommerce_scraper.spiders.laptopclinic import LaptopClinicSpider
    print("✅ All spider imports successful")
except ImportError as e:
    print(f"Warning: Could not import spiders directly: {e}")
    print("This is normal - we'll use scrapy command line instead")

class SpiderRunner:
    """Class to handle running multiple spiders in parallel using subprocess."""
    
    def __init__(self, output_dir: str = 'output'):
        """Initialize the SpiderRunner."""
        self.output_dir = output_dir
        
        # Ensure output directory exists
        os.makedirs(self.output_dir, exist_ok=True)
        
        # List of spiders to run (only the working ones)
        self.spiders = [
            {
                'name': 'laptopclinic',
                'settings': {
                    'CONCURRENT_REQUESTS': 4,
                    'DOWNLOAD_DELAY': 1,
                    'CLOSESPIDER_ITEMCOUNT': 20,
                    'LOG_LEVEL': 'INFO',
                }
            },
            {
                'name': 'masoko',
                'settings': {
                    'CONCURRENT_REQUESTS': 2,
                    'DOWNLOAD_DELAY': 2,
                    'CLOSESPIDER_ITEMCOUNT': 15,
                    'LOG_LEVEL': 'INFO',
                }
            },
            {
                'name': 'phoneplacekenya',
                'settings': {
                    'CONCURRENT_REQUESTS': 1,
                    'DOWNLOAD_DELAY': 3,
                    'CLOSESPIDER_ITEMCOUNT': 10,
                    'LOG_LEVEL': 'INFO',
                }
            },
        ]
    
    def run_single_spider(self, spider_config: Dict):
        """Run a single spider using subprocess."""
        spider_name = spider_config['name']
        output_file = os.path.join(self.output_dir, f"{spider_name}_output.json")
        
        print(f"[{time.strftime('%H:%M:%S')}] Starting spider: {spider_name}")
        
        # Build the scrapy command - use system Python where scrapy is installed
        cmd = [
            "scrapy",  # Use scrapy directly from PATH
            "crawl", spider_name,
            "-O", output_file,
        ]
        
        # Add custom settings
        for key, value in spider_config.get('settings', {}).items():
            cmd.extend(["-s", f"{key}={value}"])
        
        try:
            # Run the spider
            result = subprocess.run(cmd, capture_output=True, text=True, cwd=os.getcwd())
            
            if result.returncode == 0:
                print(f"[{time.strftime('%H:%M:%S')}] ✅ Completed: {spider_name}")
                return True
            else:
                print(f"[{time.strftime('%H:%M:%S')}] ❌ Failed: {spider_name}")
                print(f"Error: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"[{time.strftime('%H:%M:%S')}] ❌ Exception in {spider_name}: {e}")
            return False
    
    def run_spiders(self):
        """Run all spiders in parallel using ThreadPoolExecutor."""
        print(f"\n{'='*50}")
        print(f"Starting {len(self.spiders)} spiders in parallel...")
        print(f"{'='*50}\n")
        
        start_time = time.time()
        
        # Use ThreadPoolExecutor to run spiders in parallel
        with ThreadPoolExecutor(max_workers=len(self.spiders)) as executor:
            # Submit all spider tasks
            future_to_spider = {
                executor.submit(self.run_single_spider, spider): spider['name']
                for spider in self.spiders
            }
            
            # Wait for all spiders to complete
            completed = 0
            failed = 0
            
            for future in as_completed(future_to_spider):
                spider_name = future_to_spider[future]
                try:
                    success = future.result()
                    if success:
                        completed += 1
                    else:
                        failed += 1
                except Exception as exc:
                    print(f"[{time.strftime('%H:%M:%S')}] ❌ {spider_name} generated an exception: {exc}")
                    failed += 1
        
        end_time = time.time()
        
        print(f"\n{'='*50}")
        print(f"Parallel execution completed!")
        print(f"✅ Successful: {completed}")
        print(f"❌ Failed: {failed}")
        print(f"⏱️  Total time: {end_time - start_time:.2f} seconds")
        print(f"Check the '{self.output_dir}' directory for output files.")
        print(f"{'='*50}")

def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description='Run e-commerce spiders.')
    parser.add_argument('-o', '--output', type=str, default='output',
                      help='Output directory for the scraped data (default: output)')
    return parser.parse_args()

if __name__ == '__main__':
    args = parse_arguments()
    
    # Initialize and run the spider runner
    runner = SpiderRunner(
        output_dir=args.output
    )
    
    try:
        runner.run_spiders()
    except KeyboardInterrupt:
        print("\nScript interrupted by user. Exiting...")
        sys.exit(0)
    except Exception as e:
        print(f"\nAn error occurred: {e}")
        sys.exit(1)
