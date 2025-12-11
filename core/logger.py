import clickhouse_connect
from datetime import datetime
import os

class ClickHouseLogger:
    _client = None

    @classmethod
    def get_client(cls):
        if cls._client is None:
            try:
                # Assuming ClickHouse runs on localhost:8123 (mapped via Docker)
                # By default in docker, user is 'default' and no password unless set by env var
                cls._client = clickhouse_connect.get_client(host='localhost', port=8123, username='jobscout', password='securepassword')
                
                # Initialize Table
                cls._client.command('''
                CREATE TABLE IF NOT EXISTS job_scout_logs (
                    timestamp DateTime,
                    level String,
                    source String,
                    message String,
                    metadata String
                ) ENGINE = MergeTree()
                ORDER BY timestamp
                ''')
            except Exception as e:
                print(f"Failed to connect to ClickHouse: {e}")
        return cls._client

    @classmethod
    def log(cls, level="INFO", source="scraper", message="", metadata=""):
        try:
            client = cls.get_client()
            if client:
                data = [[datetime.now(), level, source, message, metadata]]
                client.insert('job_scout_logs', data, column_names=['timestamp', 'level', 'source', 'message', 'metadata'])
        except Exception as e:
            print(f"ClickHouse Log Error: {e}")

# Global instance for easier import
logger = ClickHouseLogger
