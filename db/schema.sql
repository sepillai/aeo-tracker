CREATE TABLE brands (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    domain VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE queries (
    id SERIAL PRIMARY KEY,
    text TEXT NOT NULL,
    category VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE brand_queries (
    id SERIAL PRIMARY KEY,
    brand_id INTEGER REFERENCES brands(id),
    query_id INTEGER REFERENCES queries(id),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE responses (
    id SERIAL PRIMARY KEY,
    query_id INTEGER REFERENCES queries(id),
    model VARCHAR(100) NOT NULL,
    raw_text TEXT NOT NULL,
    fetched_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE mentions (
    id SERIAL PRIMARY KEY,
    response_id INTEGER REFERENCES responses(id),
    brand_id INTEGER REFERENCES brands(id),
    mentioned BOOLEAN NOT NULL,
    position INTEGER,
    sentiment VARCHAR(50),
    context TEXT,
    visibility_score DECIMAL(5,2),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE competitors (
    id SERIAL PRIMARY KEY,
    brand_id INTEGER REFERENCES brands(id),
    competitor_brand_id INTEGER REFERENCES brands(id),
    created_at TIMESTAMP DEFAULT NOW()
);