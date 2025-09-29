from datetime import datetime
from dotenv import load_dotenv
import logging
import os
import psycopg2

load_dotenv()

log_level = getattr(logging, os.getenv('LOG_LEVEL', 'INFO'))
logging.basicConfig(
    level=log_level,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class TransformService:
    def __init__(self):
        self.connection_string = os.getenv('DATABASE_URL')
        if not self.connection_string:
            raise ValueError("DATABASE_URL environment variable is required")

    def get_connection(self):
        return psycopg2.connect(self.connection_string)

    def create_top_users_table(self):
        """Create the top_users_by_posts table if it doesn't exist"""
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                CREATE TABLE IF NOT EXISTS top_users_by_posts (
                    user_id INTEGER PRIMARY KEY,
                    posts_cnt INTEGER NOT NULL,
                    calculated_at TIMESTAMP NOT NULL
                )
                """)
                conn.commit()
                logger.info("Ensured top_users_by_posts table exists")
        finally:
            conn.close()

    def transform_data(self):
        """Transform raw data into top users aggregation"""
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:

                cursor.execute("TRUNCATE TABLE top_users_by_posts")

                cursor.execute("""
                INSERT INTO top_users_by_posts (user_id, posts_cnt, calculated_at)
                SELECT 
                    user_id,
                    COUNT(*) as posts_cnt,
                    %s as calculated_at
                FROM raw_users_by_posts
                GROUP BY user_id
                ORDER BY posts_cnt DESC
                """, (datetime.now(),))

                conn.commit()

                cursor.execute("SELECT COUNT(*) FROM top_users_by_posts")
                count = cursor.fetchone()[0]
                logger.info(f"Transformed data: {count} users in top_users_by_posts")

        except Exception as e:
            conn.rollback()
            logger.error(f"Error during transformation: {e}")
            raise
        finally:
            conn.close()

    def run(self):
        """Main transformation process"""
        try:
            logger.info("Starting transformation process")
            self.create_top_users_table()
            self.transform_data()
            logger.info("Transformation process completed successfully")
        except Exception as e:
            logger.error(f"Transformation process failed: {e}")
            raise


if __name__ == "__main__":
    transformer = TransformService()
    transformer.run()
