# AEO Tracker

Track how AI models like Claude mention and position your brand 
compared to competitors. Built as a working implementation of the 
core concept behind Answer Engine Optimization (AEO).

## What it does

Every 24 hours the pipeline sends tracked queries to Claude, stores 
the raw responses, and analyzes each one for brand mentions. It scores 
visibility based on position in the response and sentiment, then 
surfaces that data through a REST API.

## Why this matters

Brands used to track their Google search rankings. Now they need to 
track how ChatGPT, Claude, and Perplexity talk about them. This is 
the infrastructure that makes that possible.

## API Endpoints

**GET /brands/{id}/visibility**
Returns mention rate, average visibility score, sentiment breakdown, 
and the full context of what the AI said about your brand across 
every tracked query.

**GET /brands/{id}/competitors/visibility**
Side by side comparison of your brand against competitors across the 
same queries. Shows who is winning in AI search.

**GET /brands/{id}/visibility/trend**
Visibility score over time across pipeline runs with delta and 
direction. Equivalent to the period over period KPI tile in an 
analytics dashboard.

## Visibility Score

Each mention is scored 0 to 100 based on two factors.

Position: brands mentioned earlier in a response score higher. 
Appearing first in an AI recommendation is worth significantly more 
than appearing fifth.

Sentiment: positive mentions add 20 points, negative mentions 
subtract 20 points, neutral mentions stay flat.

A brand that is not mentioned at all still generates a record with 
mentioned set to false. Absence of mention is itself a data point.

## Stack

Python, FastAPI, PostgreSQL, asyncpg, APScheduler, Anthropic Claude 
API, Docker, Docker Compose

## Running locally

```bash
cp .env.example .env
# add your ANTHROPIC_API_KEY to .env
docker compose up --build
```

API runs at http://localhost:8000
Interactive docs at http://localhost:8000/docs

## Architecture

The pipeline and API are separate services that share a database but 
never talk to each other directly. The pipeline writes. The API reads. 
This separation means you can scale them independently and the API 
stays fast regardless of how heavy the pipeline becomes.

Raw responses are stored before analysis. If the analyzer logic 
changes, old responses can be reprocessed without hitting the Claude 
API again.