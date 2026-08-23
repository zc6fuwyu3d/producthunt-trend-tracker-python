# scraper.py
import os
import asyncio
import aiohttp
import json
from datetime import datetime
from dotenv import load_dotenv
from bs4 import BeautifulSoup

load_dotenv()

class Scraper:
    def __init__(self, timeout=30000, retries=3, country='US',
                 render=False, premium=False, ultra_premium=False, session_number=None):
        self.api_key = os.getenv('SCRAPERAPI_KEY')
        self.base_url = 'https://api.scraperapi.com'
        self.timeout = timeout
        self.retries = retries
        self.country = country
        self.render = render
        self.premium = premium
        self.ultra_premium = ultra_premium
        self.session_number = session_number

        if not self.api_key:
            raise ValueError('SCRAPERAPI_KEY is required. Get one at https://scraperapi.enricho.io')

    async def fetch(self, url, retry_count=0):
        try:
            params = {
                'api_key': self.api_key,
                'url': url,
                'country_code': self.country
            }
            if self.render:
                params['render'] = 'true'
            if self.premium:
                params['premium'] = 'true'
            if self.ultra_premium:
                params['ultra_premium'] = 'true'
            if self.session_number:
                params['session_number'] = str(self.session_number)

            async with aiohttp.ClientSession() as session:
                async with session.get(self.base_url, params=params,
                                     timeout=aiohttp.ClientTimeout(total=self.timeout/1000)) as response:
                    response_text = await response.text()

                    # ScraperAPI may return a JSON error object
                    try:
                        error_json = json.loads(response_text)
                        if isinstance(error_json, dict) and 'error' in error_json:
                            raise Exception(error_json['error'])
                    except json.JSONDecodeError:
                        pass  # not JSON, likely HTML

                    return self.parse_data(response_text, url)

        except Exception as error:
            if retry_count < self.retries:
                print(f'Retrying request... ({retry_count + 1}/{self.retries})')
                await asyncio.sleep(1 * (retry_count + 1))
                return await self.fetch(url, retry_count + 1)
            raise Exception(f'Failed to fetch producthunt data: {str(error)}')

    def parse_data(self, html, url):
        soup = BeautifulSoup(html, 'html.parser')
        data = {
            'platform': 'producthunt',
            'entity': 'trend',
            'action': 'tracker',
            'title': soup.title.string.strip() if soup.title else '',
            'description': soup.find('meta', {'name': 'description'}).get('content', '') if soup.find('meta', {'name': 'description'}) else '',
            'url': url,
            'scraped_at': datetime.utcnow().isoformat()
        }
        platform_data = self.extract_platform_data(soup)
        return {**data, **platform_data}

    def extract_platform_data(self, soup):
        # Override in subclasses for platform-specific parsing
        return {}

    async def scrape_multiple(self, urls):
        tasks = [self.fetch(url) for url in urls]
        return await asyncio.gather(*tasks, return_exceptions=True)