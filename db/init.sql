CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE app_logs (
  id bigserial PRIMARY KEY,
  ts timestamptz NOT NULL,
  service text NOT NULL,
  error_code text,
  trace_id text NOT NULL,
  message text NOT NULL
);
CREATE INDEX ON app_logs (service, ts DESC);
CREATE INDEX ON app_logs (error_code);

CREATE TABLE runbook_chunks (
  id bigserial PRIMARY KEY,
  doc_title text NOT NULL,
  section text NOT NULL,
  content text NOT NULL,
  embedding vector(384),
  tsv tsvector GENERATED ALWAYS AS (to_tsvector('english', doc_title || ' ' || section || ' ' || content)) STORED
);
CREATE INDEX ON runbook_chunks USING gin (tsv);

-- The agent will only ever connect as this role.
CREATE ROLE log_reader LOGIN PASSWORD 'reader_local_only';
GRANT SELECT ON app_logs, runbook_chunks TO log_reader;
ALTER ROLE log_reader SET default_transaction_read_only = on;
ALTER ROLE log_reader SET statement_timeout = '5s';
