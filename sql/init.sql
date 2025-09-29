-- Create raw data table
CREATE TABLE IF NOT EXISTS raw_users_by_posts (
    user_id INTEGER NOT NULL,
    post_id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    body TEXT NOT NULL,
    extracted_at TIMESTAMP NOT NULL
);

-- Create index for better query performance
CREATE INDEX IF NOT EXISTS idx_raw_users_by_posts_user_id
ON raw_users_by_posts(user_id);

-- Create top users table
CREATE TABLE IF NOT EXISTS top_users_by_posts (
    user_id INTEGER PRIMARY KEY,
    posts_cnt INTEGER NOT NULL,
    calculated_at TIMESTAMP NOT NULL
);

-- Create index for top users table
CREATE INDEX IF NOT EXISTS idx_top_users_by_posts_posts_cnt
ON top_users_by_posts(posts_cnt DESC);