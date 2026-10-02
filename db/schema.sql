-- ====================================================================
-- IRCTC-Query Database Schema (PostgreSQL 16)
-- Author: IRCTC-Query Core Team
-- Description: DDL Schema for Relational Store
-- ====================================================================

-- 1. Enable Required Extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";
CREATE EXTENSION IF NOT EXISTS "vector";

-- 2. Drop existing tables if re-initializing (Order matters for Foreign Keys)
DROP TABLE IF EXISTS agent_traces CASCADE;
DROP TABLE IF EXISTS user_trip_memories CASCADE;
DROP TABLE IF EXISTS user_preferences CASCADE;
DROP TABLE IF EXISTS railway_policy_vectors CASCADE;
DROP TABLE IF EXISTS message_feedback CASCADE;
DROP TABLE IF EXISTS search_history CASCADE;
DROP TABLE IF EXISTS mock_bookings CASCADE;
DROP TABLE IF EXISTS conversation_messages CASCADE;
DROP TABLE IF EXISTS conversation_sessions CASCADE;
DROP TABLE IF EXISTS train_schedules CASCADE;
DROP TABLE IF EXISTS trains CASCADE;
DROP TABLE IF EXISTS stations CASCADE;
DROP TABLE IF EXISTS users CASCADE;

-- ====================================================================
-- TABLE: users
-- ====================================================================
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE,
    phone VARCHAR(20),
    full_name VARCHAR(150),
    preferred_language VARCHAR(10) DEFAULT 'en',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- ====================================================================
-- TABLE: conversation_sessions
-- ====================================================================
CREATE TABLE conversation_sessions (
    session_id VARCHAR(64) PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    language VARCHAR(10) DEFAULT 'en',
    client_ip VARCHAR(45),
    user_agent TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    last_active_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_sessions_user_id ON conversation_sessions(user_id);
CREATE INDEX idx_sessions_last_active ON conversation_sessions(last_active_at DESC);

-- ====================================================================
-- TABLE: conversation_messages
-- ====================================================================
CREATE TABLE conversation_messages (
    id BIGSERIAL PRIMARY KEY,
    session_id VARCHAR(64) NOT NULL REFERENCES conversation_sessions(session_id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL CHECK (role IN ('system', 'user', 'assistant', 'tool')),
    content TEXT NOT NULL,
    intent VARCHAR(64),
    entities JSONB DEFAULT '{}'::jsonb,
    tool_called VARCHAR(64),
    tool_input JSONB,
    tool_output JSONB,
    latency_ms INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_messages_session_id ON conversation_messages(session_id);
CREATE INDEX idx_messages_intent ON conversation_messages(intent);
CREATE INDEX idx_messages_created_at ON conversation_messages(created_at DESC);

-- ====================================================================
-- TABLE: stations
-- ====================================================================
CREATE TABLE stations (
    code VARCHAR(10) PRIMARY KEY,
    name_en VARCHAR(150) NOT NULL,
    name_hi VARCHAR(150),
    name_mr VARCHAR(150),
    name_bn VARCHAR(150),
    name_te VARCHAR(150),
    name_ta VARCHAR(150),
    city VARCHAR(100),
    state VARCHAR(100),
    zone VARCHAR(10),
    latitude NUMERIC(9, 6),
    longitude NUMERIC(9, 6),
    is_major BOOLEAN DEFAULT FALSE,
    aliases TEXT[] DEFAULT ARRAY[]::TEXT[],
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_stations_name_en ON stations(name_en);
CREATE INDEX idx_stations_city ON stations(city);
CREATE INDEX idx_stations_is_major ON stations(is_major) WHERE is_major = TRUE;
CREATE INDEX idx_stations_trgm_name ON stations USING gin (name_en gin_trgm_ops);

-- ====================================================================
-- TABLE: trains
-- ====================================================================
CREATE TABLE trains (
    number VARCHAR(10) PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    type VARCHAR(50),
    source_code VARCHAR(10) REFERENCES stations(code),
    destination_code VARCHAR(10) REFERENCES stations(code),
    departure_time TIME NOT NULL,
    arrival_time TIME NOT NULL,
    duration_minutes INTEGER,
    distance_km NUMERIC(7, 2),
    running_days BOOLEAN[] DEFAULT '{true,true,true,true,true,true,true}',
    classes_available VARCHAR(5)[] DEFAULT ARRAY['SL','3A','2A','1A']::VARCHAR(5)[],
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_trains_src_dst ON trains(source_code, destination_code);
CREATE INDEX idx_trains_name ON trains(name);
CREATE INDEX idx_trains_trgm_name ON trains USING gin (name gin_trgm_ops);

-- ====================================================================
-- TABLE: train_schedules
-- ====================================================================
CREATE TABLE train_schedules (
    id BIGSERIAL PRIMARY KEY,
    train_number VARCHAR(10) NOT NULL REFERENCES trains(number) ON DELETE CASCADE,
    station_code VARCHAR(10) NOT NULL REFERENCES stations(code),
    station_index INTEGER NOT NULL,
    arrival_time TIME,
    departure_time TIME,
    halt_duration_minutes INTEGER DEFAULT 2,
    day_count INTEGER DEFAULT 1,
    distance_from_source_km NUMERIC(7, 2) DEFAULT 0.00,
    UNIQUE(train_number, station_index)
);

CREATE INDEX idx_schedules_train_station ON train_schedules(train_number, station_code);

-- ====================================================================
-- TABLE: mock_bookings
-- ====================================================================
CREATE TABLE mock_bookings (
    booking_id VARCHAR(32) PRIMARY KEY,
    session_id VARCHAR(64) REFERENCES conversation_sessions(session_id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    train_number VARCHAR(10) NOT NULL,
    train_name VARCHAR(150),
    source_code VARCHAR(10) NOT NULL,
    destination_code VARCHAR(10) NOT NULL,
    journey_date DATE NOT NULL,
    travel_class VARCHAR(5) NOT NULL,
    quota VARCHAR(10) DEFAULT 'GN',
    passengers INTEGER NOT NULL CHECK (passengers BETWEEN 1 AND 6),
    passenger_details JSONB NOT NULL DEFAULT '[]'::jsonb,
    mock_pnr VARCHAR(12) NOT NULL UNIQUE,
    status VARCHAR(20) DEFAULT 'CONFIRMED',
    fare_paid NUMERIC(10, 2) NOT NULL DEFAULT 0.00,
    is_mock BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_mock_bookings_pnr ON mock_bookings(mock_pnr);
CREATE INDEX idx_mock_bookings_session ON mock_bookings(session_id);

-- ====================================================================
-- TABLE: search_history
-- ====================================================================
CREATE TABLE search_history (
    id BIGSERIAL PRIMARY KEY,
    session_id VARCHAR(64) REFERENCES conversation_sessions(session_id) ON DELETE SET NULL,
    source_station VARCHAR(10) NOT NULL,
    destination_station VARCHAR(10) NOT NULL,
    journey_date DATE,
    travel_class VARCHAR(5),
    language VARCHAR(10) DEFAULT 'en',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_search_history_pair ON search_history(source_station, destination_station);
CREATE INDEX idx_search_history_date ON search_history(created_at DESC);

-- ====================================================================
-- TABLE: message_feedback
-- ====================================================================
CREATE TABLE message_feedback (
    id BIGSERIAL PRIMARY KEY,
    message_id BIGINT REFERENCES conversation_messages(id) ON DELETE CASCADE,
    rating INTEGER CHECK (rating IN (1, -1)),
    category VARCHAR(50),
    comment TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- ====================================================================
-- TABLE: railway_policy_vectors (Integrated Free RAG Vector Store)
-- ====================================================================
CREATE TABLE railway_policy_vectors (
    id BIGSERIAL PRIMARY KEY,
    doc_category VARCHAR(64) NOT NULL,
    title VARCHAR(255) NOT NULL,
    chunk_text TEXT NOT NULL,
    embedding vector(384),
    source_circular VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_policy_vectors_hnsw ON railway_policy_vectors USING hnsw (embedding vector_cosine_ops);

-- ====================================================================
-- TABLE: user_preferences (Episodic Profile Memory)
-- ====================================================================
CREATE TABLE user_preferences (
    user_id UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    preferred_language VARCHAR(10) DEFAULT 'en',
    preferred_class VARCHAR(5) DEFAULT '3A',
    berth_preference VARCHAR(10) DEFAULT 'LB',
    has_senior_citizen BOOLEAN DEFAULT FALSE,
    saved_passengers JSONB DEFAULT '[]'::jsonb,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- ====================================================================
-- TABLE: user_trip_memories (Long-Term Semantic Recall Memory)
-- ====================================================================
CREATE TABLE user_trip_memories (
    id BIGSERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    train_number VARCHAR(10) NOT NULL,
    train_name VARCHAR(150),
    source_code VARCHAR(10),
    dest_code VARCHAR(10),
    travel_class VARCHAR(5),
    trip_summary TEXT NOT NULL,
    summary_vector vector(384),
    booked_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_user_trip_vector ON user_trip_memories USING hnsw (summary_vector vector_cosine_ops);

-- ====================================================================
-- TABLE: agent_traces (Execution & Reasoning Audit Trail)
-- ====================================================================
CREATE TABLE agent_traces (
    id BIGSERIAL PRIMARY KEY,
    session_id VARCHAR(64) NOT NULL,
    user_query TEXT NOT NULL,
    slm_raw_output TEXT NOT NULL,
    intent_detected VARCHAR(64),
    tools_planned JSONB NOT NULL,
    tools_executed JSONB NOT NULL,
    intermediate_memory JSONB,
    execution_time_ms INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_agent_traces_session ON agent_traces(session_id);

-- ====================================================================
-- TRIGGER: update_timestamp for users
-- ====================================================================
CREATE OR REPLACE FUNCTION update_timestamp()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_users_updated_at
BEFORE UPDATE ON users
FOR EACH ROW EXECUTE FUNCTION update_timestamp();
