# Scrapy settings for ecommerce_scraper project

BOT_NAME = "ecommerce_scraper"

SPIDER_MODULES = ["ecommerce_scraper.spiders"]
NEWSPIDER_MODULE = "ecommerce_scraper.spiders"

ROBOTSTXT_OBEY = False

LOG_LEVEL = "INFO"

CONCURRENT_REQUESTS = 8
DOWNLOAD_TIMEOUT = 90

# --- Playwright integration (correct configuration) ---
DOWNLOAD_HANDLERS = {
    "http": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
    "https": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
}

# Required for Scrapy + Playwright
TWISTED_REACTOR = "twisted.internet.asyncioreactor.AsyncioSelectorReactor"

PLAYWRIGHT_BROWSER_TYPE = "chromium"
PLAYWRIGHT_LAUNCH_OPTIONS = {
    "headless": True,
}

PLAYWRIGHT_DEFAULT_NAVIGATION_TIMEOUT = 60_000

# IMPORTANT:
# Do NOT add scrapy_playwright.middleware.ScrapyPlaywrightDownloadHandler
# That path does not exist and causes exactly your error.
# DOWNLOADER_MIDDLEWARES = {
#     "scrapy_playwright.middleware.ScrapyPlaywrightMiddleware": 543,
# }

# Item pipelines (file output works regardless)
ITEM_PIPELINES = {
    "ecommerce_scraper.pipelines.PostgresPipeline": 300,
}

# Advanced anti-bot settings
DOWNLOAD_DELAY = 2
RANDOMIZE_DOWNLOAD_DELAY = 1
CONCURRENT_REQUESTS_PER_DOMAIN = 4
CONCURRENT_REQUESTS_PER_IP = 2
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 2
AUTOTHROTTLE_MAX_DELAY = 10
AUTOTHROTTLE_TARGET_CONCURRENCY = 1.0
AUTOTHROTTLE_DEBUG = False  # Set to True to see throttling stats

# Retry settings
RETRY_TIMES = 5
RETRY_HTTP_CODES = [500, 502, 503, 504, 408, 429]
RETRY_BACKOFF_POLICY = 'exponential'
