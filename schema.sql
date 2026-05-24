-- Social Media Analysis Database
-- CS 5330/7330 Spring 2026 - Group 12
-- David Storey, Ramchandar Rao Swargam, Wyatt Singleton
--
-- Run this file to create all tables:
--   mysql -u <user> -p <database> < schema.sql

-- 1. SocialMedia
-- Stores social media platform names. Each platform has a unique name.
CREATE TABLE IF NOT EXISTS SocialMedia (
    media_name VARCHAR(100) NOT NULL,
    PRIMARY KEY (media_name)
);

-- 2. Person
-- Represents a real-world person who may own multiple accounts.
-- Name may be unknown (NULL).
CREATE TABLE IF NOT EXISTS Person (
    person_id INT AUTO_INCREMENT,
    first_name VARCHAR(50) DEFAULT NULL,
    last_name VARCHAR(50) DEFAULT NULL,
    PRIMARY KEY (person_id)
);

-- 3. Institute
-- A research institute. Each has a unique name.
CREATE TABLE IF NOT EXISTS Institute (
    institute_name VARCHAR(200) NOT NULL,
    PRIMARY KEY (institute_name)
);

-- 4. UserAccount
-- A user account on a specific platform.
-- Username is unique per platform only (enforced via UNIQUE constraint).
CREATE TABLE IF NOT EXISTS UserAccount (
    account_id INT AUTO_INCREMENT,
    media_name VARCHAR(100) NOT NULL,
    username VARCHAR(40) NOT NULL,
    person_id INT DEFAULT NULL,
    first_name VARCHAR(50) DEFAULT NULL,
    last_name VARCHAR(50) DEFAULT NULL,
    country_of_birth VARCHAR(100) DEFAULT NULL,
    country_of_residence VARCHAR(100) DEFAULT NULL,
    age INT UNSIGNED DEFAULT NULL,
    gender VARCHAR(20) DEFAULT NULL,
    is_verified BOOLEAN DEFAULT NULL,
    PRIMARY KEY (account_id),
    UNIQUE (media_name, username),
    FOREIGN KEY (media_name) REFERENCES SocialMedia(media_name)
        ON UPDATE CASCADE ON DELETE CASCADE,
    FOREIGN KEY (person_id) REFERENCES Person(person_id)
        ON UPDATE CASCADE ON DELETE SET NULL
);

-- 5. Post
-- A social media text post. Text can be arbitrary length.
-- UNIQUE(account_id, post_time): a user cannot post twice at the same
-- time on the same platform.
CREATE TABLE IF NOT EXISTS Post (
    post_id INT AUTO_INCREMENT,
    account_id INT NOT NULL,
    post_text TEXT NOT NULL,
    post_time DATETIME NOT NULL,
    city VARCHAR(100) DEFAULT NULL,
    state VARCHAR(100) DEFAULT NULL,
    country VARCHAR(100) DEFAULT NULL,
    num_likes INT UNSIGNED DEFAULT NULL,
    num_dislikes INT UNSIGNED DEFAULT NULL,
    has_multimedia BOOLEAN DEFAULT FALSE,
    repost_of INT DEFAULT NULL,
    PRIMARY KEY (post_id),
    UNIQUE (account_id, post_time),
    FOREIGN KEY (account_id) REFERENCES UserAccount(account_id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    FOREIGN KEY (repost_of) REFERENCES Post(post_id)
        ON UPDATE CASCADE ON DELETE SET NULL
);

-- 6. Project
-- A research project that analyzes social media posts.
-- end_date must be >= start_date (enforced by CHECK constraint).
CREATE TABLE IF NOT EXISTS Project (
    project_name VARCHAR(200) NOT NULL,
    manager_first_name VARCHAR(50) NOT NULL,
    manager_last_name VARCHAR(50) NOT NULL,
    institute_name VARCHAR(200) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    PRIMARY KEY (project_name),
    FOREIGN KEY (institute_name) REFERENCES Institute(institute_name)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CHECK (end_date >= start_date)
);

-- 7. AnalysisResult
-- Stores analysis result values per (project, post, field).
-- Composite PK: (project_name, post_id, field_name).
-- Partial results are allowed (not every post needs every field).
CREATE TABLE IF NOT EXISTS AnalysisResult (
    project_name VARCHAR(200) NOT NULL,
    post_id INT NOT NULL,
    field_name VARCHAR(100) NOT NULL,
    field_value VARCHAR(500) NOT NULL,
    PRIMARY KEY (project_name, post_id, field_name),
    FOREIGN KEY (project_name) REFERENCES Project(project_name)
        ON UPDATE CASCADE ON DELETE CASCADE,
    FOREIGN KEY (post_id) REFERENCES Post(post_id)
        ON UPDATE CASCADE ON DELETE CASCADE
);
