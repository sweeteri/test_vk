from datetime import datetime
from dotenv import load_dotenv
import logging
import os
import psycopg2
import requests
import time

load_dotenv()

log_level = getattr(logging, os.getenv('LOG_LEVEL', 'INFO'))
logging.basicConfig(
    level=log_level,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PostgresClient:
    def __init__(self):
        self.connection_string = os.getenv('DATABASE_URL')
        if not self.connection_string:
            raise ValueError("DATABASE_URL environment variable is required")

    def get_connection(self):
        return psycopg2.connect(self.connection_string)


class ExtractService:
    def __init__(self):
        self.api_url = os.getenv('API_URL', 'https://jsonplaceholder.typicode.com/posts')
        self.db_client = PostgresClient()
        self.max_retries = int(os.getenv('MAX_RETRIES', '3'))
        self.retry_delay = int(os.getenv('RETRY_DELAY', '5'))

    def fetch_posts(self):
        """Fetch posts from API with retry logic"""
        for attempt in range(self.max_retries):
            try:
                logger.info(f"Fetching posts from {self.api_url} (attempt {attempt + 1})")
                response = requests.get(self.api_url, timeout=30)
                response.raise_for_status()
                return response.json()
            except requests.exceptions.RequestException as e:
                logger.warning(f"Attempt {attempt + 1} failed: {e}")
                if attempt < self.max_retries - 1:
                    logger.info(f"Retrying in {self.retry_delay} seconds...")
                    time.sleep(self.retry_delay)
                else:
                    logger.error("All retry attempts failed")
                    raise

    def save_to_raw_table(self, posts):
        """Save posts to raw_users_by_posts table with deduplication"""
        if not posts:
            logger.warning("No posts to save")
            return

        conn = self.db_client.get_connection()
        try:
            with conn.cursor() as cursor:
                # Using ON CONFLICT to avoid duplicates based on post id
                insert_query = """
                INSERT INTO raw_users_by_posts (user_id, post_id, title, body, extracted_at)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (post_id) DO NOTHING
                """

                for post in posts:
                    cursor.execute(insert_query, (
                        post['userId'],
                        post['id'],
                        post['title'],
                        post['body'],
                        datetime.now()
                    ))

                conn.commit()
                logger.info(f"Successfully processed {len(posts)} posts")

        except Exception as e:
            conn.rollback()
            logger.error(f"Error saving to database: {e}")
            raise
        finally:
            conn.close()

    def run(self):
        """Main extraction process"""
        try:
            logger.info("Starting extraction process")
            posts = self.fetch_posts()
            self.save_to_raw_table(posts)
            logger.info("Extraction process completed successfully")
        except Exception as e:
            logger.error(f"Extraction process failed: {e}")
            raise


if __name__ == "__main__":
    extractor = ExtractService()
    extractor.run()
